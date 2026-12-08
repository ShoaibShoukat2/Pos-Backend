from collections import defaultdict
from datetime import datetime, time, timedelta
from decimal import Decimal

from django.db.models import Count, DecimalField, ExpressionWrapper, F, Max, Q, Sum
from django.db.models.functions import Coalesce, TruncDate
from django.utils import timezone
from django.utils.dateparse import parse_date

from apps.accounts.models import User
from apps.businesses.models import Branch, Business
from apps.businesses.plans import plan_meta
from apps.businesses.subscription import subscription_expired
from apps.catalog.models import Product
from apps.customers.models import Customer
from apps.finance.models import Expense
from apps.hostel.models import HostelCustomer, HostelExpense, HostelPayment
from apps.pos.models import OPEN_SALE_STATUSES, Sale, SaleLine
from apps.rental.models import CarRental, RentalCustomer
from apps.showroom.models import CarSale, ShowroomCustomer, ShowroomExpense

MONEY = DecimalField(max_digits=18, decimal_places=2)
ZERO = Decimal("0")
CAR_NET = ExpressionWrapper(F("selling_price") - F("discount"), output_field=MONEY)


def money(value) -> str:
    if value is None:
        return "0.00"
    return f"{Decimal(value):.2f}"


def period_window(period: str, date_from=None, date_to=None):
    """Inclusive local dates plus aware datetimes for created_at filters."""
    tz = timezone.get_current_timezone()
    today = timezone.localdate()
    period = (period or "month").lower()
    if period == "custom":
        start_date = parse_date(date_from or "") or today
        end_date = parse_date(date_to or "") or start_date
        if end_date < start_date:
            start_date, end_date = end_date, start_date
    elif period == "today":
        start_date = end_date = today
    elif period == "week":
        start_date = today - timedelta(days=6)
        end_date = today
    else:
        period = "month"
        start_date = today.replace(day=1)
        end_date = today
    start = timezone.make_aware(datetime.combine(start_date, time.min), tz)
    end = timezone.make_aware(datetime.combine(end_date, time.max), tz)
    return period, start, end, start_date, end_date


def _stamp(value):
    if value is None:
        return None
    if isinstance(value, datetime):
        if timezone.is_naive(value):
            return timezone.make_aware(value, timezone.get_current_timezone())
        return value
    return timezone.make_aware(datetime.combine(value, time.min), timezone.get_current_timezone())


def _later(current, value):
    stamp = _stamp(value)
    if stamp is None:
        return current
    if current is None or stamp > current:
        return stamp
    return current


def _grouped(qs, amount):
    return qs.values("business_id").annotate(
        orders=Count("id"),
        revenue=Coalesce(Sum(amount), ZERO, output_field=MONEY),
    )


def _dated(qs, field, start, end):
    if start is None or end is None:
        return qs
    return qs.filter(**{f"{field}__gte": start, f"{field}__lte": end})


def _money_sources(start, end, start_date, end_date, business_id=None):
    def scoped(qs):
        return qs.filter(business_id=business_id) if business_id else qs

    pos = scoped(Sale.objects.filter(status__in=OPEN_SALE_STATUSES))
    cars = scoped(CarSale.objects.all())
    hostel = scoped(HostelPayment.objects.filter(is_void=False))
    rentals = scoped(CarRental.objects.all())
    shop_expenses = scoped(Expense.objects.all())
    showroom_expenses = scoped(ShowroomExpense.objects.all())
    hostel_expenses = scoped(HostelExpense.objects.exclude(approval="rejected"))
    return {
        "pos": _dated(pos, "created_at", start, end),
        "cars": _dated(cars, "sale_date", start_date, end_date),
        "hostel": _dated(hostel, "payment_date", start_date, end_date),
        "rentals": _dated(rentals, "start_date", start_date, end_date),
        "shop_expenses": _dated(shop_expenses, "created_at", start, end),
        "showroom_expenses": _dated(showroom_expenses, "expense_date", start_date, end_date),
        "hostel_expenses": _dated(hostel_expenses, "expense_date", start_date, end_date),
    }


def _totals_by_business(start, end, start_date, end_date, business_id=None):
    sources = _money_sources(start, end, start_date, end_date, business_id)
    sales = defaultdict(lambda: {"orders": 0, "revenue": ZERO})
    for rows in (
        _grouped(sources["pos"], "net_total"),
        _grouped(sources["cars"], CAR_NET),
        _grouped(sources["hostel"], "amount"),
        _grouped(sources["rentals"], "total_amount"),
    ):
        for row in rows:
            slot = sales[row["business_id"]]
            slot["orders"] += row["orders"] or 0
            slot["revenue"] += row["revenue"] or ZERO
    expenses = defaultdict(lambda: ZERO)
    for rows in (
        sources["shop_expenses"].values("business_id").annotate(total=Coalesce(Sum("amount"), ZERO, output_field=MONEY)),
        sources["showroom_expenses"].values("business_id").annotate(total=Coalesce(Sum("amount"), ZERO, output_field=MONEY)),
        sources["hostel_expenses"].values("business_id").annotate(total=Coalesce(Sum("amount"), ZERO, output_field=MONEY)),
    ):
        for row in rows:
            expenses[row["business_id"]] += row["total"] or ZERO
    return sales, expenses


def _count_map(model):
    return {
        row["business_id"]: row["n"]
        for row in model.objects.values("business_id").annotate(n=Count("id"))
    }


def _daily_trend(start, end, start_date, end_date, business_id=None):
    buckets = defaultdict(lambda: {"orders": 0, "revenue": ZERO})

    def add(day, orders, revenue):
        if not day:
            return
        key = day.date() if isinstance(day, datetime) else day
        buckets[key]["orders"] += orders or 0
        buckets[key]["revenue"] += revenue or ZERO

    sources = _money_sources(start, end, start_date, end_date, business_id)
    tz = timezone.get_current_timezone()
    for row in (
        sources["pos"]
        .annotate(day=TruncDate("created_at", tzinfo=tz))
        .values("day")
        .annotate(orders=Count("id"), revenue=Coalesce(Sum("net_total"), ZERO, output_field=MONEY))
    ):
        add(row["day"], row["orders"], row["revenue"])
    for qs, field, amount in (
        (sources["cars"], "sale_date", CAR_NET),
        (sources["hostel"], "payment_date", "amount"),
        (sources["rentals"], "start_date", "total_amount"),
    ):
        for row in qs.values(field).annotate(orders=Count("id"), revenue=Coalesce(Sum(amount), ZERO, output_field=MONEY)):
            add(row[field], row["orders"], row["revenue"])
    return [
        {"date": day.isoformat(), "orders": buckets[day]["orders"], "revenue": money(buckets[day]["revenue"])}
        for day in sorted(buckets)
    ]


def _person(user):
    if not user:
        return "—"
    return user.full_name or user.email or "—"


def _activity_row(kind, row_id, number, business, total, customer, cashier, method, at):
    return {
        "id": str(row_id),
        "number": number or "—",
        "kind": kind,
        "business_id": str(business.id) if business else "",
        "business_name": business.name if business else "—",
        "total": money(total),
        "customer_name": customer or "Walk-in",
        "cashier_name": cashier or "—",
        "payment_method": method or "",
        "created_at": _stamp(at).isoformat() if at else "",
        "_sort": _stamp(at) or timezone.make_aware(datetime.min, timezone.get_current_timezone()),
    }


def recent_activity(start, end, start_date, end_date, business_id=None, limit=12):
    sources = _money_sources(start, end, start_date, end_date, business_id)
    rows = []
    pos = sources["pos"].select_related("business", "created_by", "customer").order_by("-created_at")[:limit]
    for sale in pos:
        rows.append(
            _activity_row(
                "pos",
                sale.id,
                sale.number,
                sale.business,
                sale.net_total,
                sale.customer.name if sale.customer_id else "Walk-in",
                _person(sale.created_by),
                sale.payment_method,
                sale.created_at,
            )
        )
    cars = sources["cars"].select_related("business", "customer", "created_by").order_by("-sale_date", "-created_at")[:limit]
    for sale in cars:
        rows.append(
            _activity_row(
                "car",
                sale.id,
                sale.invoice_number,
                sale.business,
                sale.selling_price - sale.discount,
                sale.customer.name if sale.customer_id else "—",
                _person(sale.created_by),
                sale.payment_method,
                sale.sale_date,
            )
        )
    hostel = sources["hostel"].select_related("business", "customer", "received_by").order_by("-payment_date", "-created_at")[:limit]
    for payment in hostel:
        rows.append(
            _activity_row(
                "hostel",
                payment.id,
                payment.receipt_no,
                payment.business,
                payment.amount,
                payment.customer.full_name if payment.customer_id else "—",
                _person(payment.received_by),
                payment.method,
                payment.payment_date,
            )
        )
    rentals = sources["rentals"].select_related("business", "customer", "created_by").order_by("-start_date", "-created_at")[:limit]
    for rental in rentals:
        rows.append(
            _activity_row(
                "rental",
                rental.id,
                rental.invoice_number,
                rental.business,
                rental.total_amount,
                rental.customer.name if rental.customer_id else "—",
                _person(rental.created_by),
                rental.payment_method,
                rental.start_date,
            )
        )
    rows.sort(key=lambda row: row["_sort"], reverse=True)
    cleaned = []
    for row in rows[:limit]:
        row.pop("_sort", None)
        cleaned.append(row)
    return cleaned


def _payment_mix(start, end, start_date, end_date, business_id=None):
    sources = _money_sources(start, end, start_date, end_date, business_id)
    mix = defaultdict(lambda: {"orders": 0, "revenue": ZERO})
    pairs = (
        (sources["pos"], "payment_method", "net_total"),
        (sources["cars"], "payment_method", CAR_NET),
        (sources["hostel"], "method", "amount"),
        (sources["rentals"], "payment_method", "total_amount"),
    )
    for qs, field, amount in pairs:
        for row in qs.values(field).annotate(orders=Count("id"), revenue=Coalesce(Sum(amount), ZERO, output_field=MONEY)):
            key = row[field] or "other"
            mix[key]["orders"] += row["orders"] or 0
            mix[key]["revenue"] += row["revenue"] or ZERO
    return [
        {"method": method, "orders": mix[method]["orders"], "revenue": money(mix[method]["revenue"])}
        for method in sorted(mix, key=lambda name: mix[name]["revenue"], reverse=True)
    ]


def platform_overview(period: str = "month", date_from=None, date_to=None):
    period, start, end, start_date, end_date = period_window(period, date_from, date_to)
    trend_start_date = timezone.localdate() - timedelta(days=13)
    trend_start = timezone.make_aware(datetime.combine(trend_start_date, time.min), timezone.get_current_timezone())
    trend_end = timezone.make_aware(datetime.combine(timezone.localdate(), time.max), timezone.get_current_timezone())
    businesses = Business.objects.all()
    today = timezone.localdate()
    live = Q(is_active=True) & (Q(subscription_ends_on__isnull=True) | Q(subscription_ends_on__gte=today))
    users = User.objects.filter(is_platform_admin=False)
    period_sales, period_expenses = _totals_by_business(start, end, start_date, end_date)
    all_sales, _all_expenses = _totals_by_business(None, None, None, None)
    period_revenue = sum((row["revenue"] for row in period_sales.values()), ZERO)
    period_orders = sum((row["orders"] for row in period_sales.values()), 0)
    all_revenue = sum((row["revenue"] for row in all_sales.values()), ZERO)
    all_orders = sum((row["orders"] for row in all_sales.values()), 0)

    recent = businesses.order_by("-created_at")[:8]
    soon = today + timedelta(days=14)
    ending_qs = businesses.filter(
        live,
        subscription_ends_on__isnull=False,
        subscription_ends_on__gte=today,
        subscription_ends_on__lte=soon,
    )
    by_type = (
        businesses.values("business_type")
        .annotate(total=Count("id"), active=Count("id", filter=live))
        .order_by("-total", "business_type")
    )
    user_counts = {
        row["business_id"]: row
        for row in User.objects.filter(is_platform_admin=False, business_id__isnull=False)
        .values("business_id")
        .annotate(
            users=Count("id"),
            owners=Count("id", filter=Q(is_owner=True)),
            active_users=Count("id", filter=Q(is_active=True)),
        )
    }
    branch_counts = _count_map(Branch)
    product_counts = _count_map(Product)
    customer_counts = defaultdict(int)
    for source in (
        _count_map(Customer),
        _count_map(ShowroomCustomer),
        _count_map(HostelCustomer),
        _count_map(RentalCustomer),
    ):
        for key, value in source.items():
            customer_counts[key] += value
    owner_email = {}
    for business_id, email in (
        User.objects.filter(is_owner=True, business_id__isnull=False).order_by("date_joined").values_list("business_id", "email")
    ):
        owner_email.setdefault(business_id, email)
    last_seen = {}
    for row in Sale.objects.filter(status__in=OPEN_SALE_STATUSES).values("business_id").annotate(last=Max("created_at")):
        last_seen[row["business_id"]] = _later(last_seen.get(row["business_id"]), row["last"])
    for qs, field in (
        (CarSale.objects.all(), "sale_date"),
        (HostelPayment.objects.filter(is_void=False), "payment_date"),
        (CarRental.objects.all(), "start_date"),
    ):
        for row in qs.values("business_id").annotate(last=Max(field)):
            last_seen[row["business_id"]] = _later(last_seen.get(row["business_id"]), row["last"])

    business_rows = []
    for shop in businesses.order_by("name"):
        taken = period_sales.get(shop.id, {"orders": 0, "revenue": ZERO})
        people = user_counts.get(shop.id, {})
        seen = last_seen.get(shop.id)
        business_rows.append(
            {
                "id": str(shop.id),
                "name": shop.name,
                "business_type": shop.business_type,
                "city": shop.city,
                "phone": shop.phone,
                "email": shop.email,
                "owner_email": owner_email.get(shop.id),
                "is_active": bool(shop.is_active and not subscription_expired(shop)),
                "subscription_ends_on": shop.subscription_ends_on.isoformat() if shop.subscription_ends_on else None,
                "days_left": (shop.subscription_ends_on - today).days if shop.subscription_ends_on else None,
                "users": people.get("users", 0),
                "owners": people.get("owners", 0),
                "active_users": people.get("active_users", 0),
                "branches": branch_counts.get(shop.id, 0),
                "products": product_counts.get(shop.id, 0),
                "customers": customer_counts.get(shop.id, 0),
                "orders": taken["orders"],
                "revenue": money(taken["revenue"]),
                "expenses": money(period_expenses.get(shop.id, ZERO)),
                "last_activity": seen.isoformat() if seen else None,
            }
        )
    business_rows.sort(key=lambda row: (-Decimal(row["revenue"]), -row["orders"], row["name"].lower()))
    recent_users = [
        {
            "id": str(row.id),
            "name": row.full_name or row.email,
            "email": row.email,
            "is_owner": row.is_owner,
            "is_active": row.is_active,
            "role_name": row.role.name if row.role_id else None,
            "business_id": str(row.business_id) if row.business_id else None,
            "business_name": row.business.name if row.business_id else None,
            "last_login": row.last_login.isoformat() if row.last_login else None,
            "date_joined": row.date_joined.isoformat(),
        }
        for row in users.select_related("business", "role").order_by("-date_joined")[:8]
    ]
    return {
        "period": period,
        "from": start_date.isoformat(),
        "to": end_date.isoformat(),
        "businesses": {
            "total": businesses.count(),
            "active": businesses.filter(live).count(),
            "inactive": businesses.exclude(live).count(),
            "new": businesses.filter(created_at__gte=start).count(),
        },
        "users": {
            "total": users.count(),
            "owners": users.filter(is_owner=True).count(),
            "staff": users.filter(is_owner=False).count(),
            "active": users.filter(is_active=True).count(),
            "new": users.filter(date_joined__gte=start).count(),
        },
        "branches": {"total": Branch.objects.count()},
        "products": {"total": Product.objects.count()},
        "customers": {"total": sum(customer_counts.values())},
        "expiring_soon": ending_qs.count(),
        "by_type": [
            {"business_type": row["business_type"], "total": row["total"], "active": row["active"]}
            for row in by_type
        ],
        "ending_soon": [
            {
                "id": str(row.id),
                "name": row.name,
                "business_type": row.business_type,
                "city": row.city,
                "subscription_ends_on": row.subscription_ends_on.isoformat(),
                "days_left": (row.subscription_ends_on - today).days,
            }
            for row in ending_qs.order_by("subscription_ends_on")[:6]
        ],
        "sales": {
            "count": all_orders,
            "revenue": money(all_revenue),
            "period_count": period_orders,
            "period_revenue": money(period_revenue),
        },
        "sales_trend": _daily_trend(trend_start, trend_end, trend_start_date, timezone.localdate()),
        "businesses_analytics": business_rows,
        "payments": _payment_mix(start, end, start_date, end_date),
        "recent_sales": recent_activity(start, end, start_date, end_date, limit=12),
        "recent_users": recent_users,
        "recent_businesses": [
            {
                "id": str(row.id),
                "name": row.name,
                "business_type": row.business_type,
                "city": row.city,
                "is_active": row.is_active and (row.subscription_ends_on is None or row.subscription_ends_on >= timezone.localdate()),
                "subscription_ends_on": row.subscription_ends_on.isoformat() if row.subscription_ends_on else None,
                "created_at": row.created_at.isoformat(),
            }
            for row in recent
        ],
    }


def business_analytics(business, period: str = "month", date_from=None, date_to=None):
    period, start, end, start_date, end_date = period_window(period, date_from, date_to)
    sales, expenses = _totals_by_business(start, end, start_date, end_date, business.id)
    taken = sales.get(business.id, {"orders": 0, "revenue": ZERO})
    revenue = taken["revenue"]
    orders = taken["orders"]
    people = list(
        User.objects.filter(business=business, is_platform_admin=False)
        .select_related("role")
        .order_by("-is_owner", "first_name", "email")
    )
    owner = next((row for row in people if row.is_owner), None)
    product_rows = (
        SaleLine.objects.filter(
            sale__business=business,
            sale__status__in=OPEN_SALE_STATUSES,
            sale__created_at__gte=start,
            sale__created_at__lte=end,
        )
        .values("variant__product__name")
        .annotate(
            qty=Coalesce(Sum(F("quantity") - F("returned_qty")), ZERO, output_field=DecimalField(max_digits=18, decimal_places=3)),
            revenue=Coalesce(Sum(F("line_total") - F("returned_amount")), ZERO, output_field=MONEY),
        )
        .order_by("-revenue")[:10]
    )
    today = timezone.localdate()
    return {
        "period": period,
        "from": start_date.isoformat(),
        "to": end_date.isoformat(),
        "business": {
            "id": str(business.id),
            "name": business.name,
            "legal_name": business.legal_name,
            "business_type": business.business_type,
            "city": business.city,
            "phone": business.phone,
            "email": business.email,
            "address": business.address,
            "owner_email": owner.email if owner else None,
            "is_active": bool(business.is_active and not subscription_expired(business)),
            "plan": plan_meta(business.plan)["code"],
            "plan_name": plan_meta(business.plan)["name"],
            "plan_price": plan_meta(business.plan)["price"],
            "subscription_ends_on": business.subscription_ends_on.isoformat() if business.subscription_ends_on else None,
            "days_left": (business.subscription_ends_on - today).days if business.subscription_ends_on else None,
            "created_at": business.created_at.isoformat(),
        },
        "totals": {
            "revenue": money(revenue),
            "orders": orders,
            "average": money((revenue / orders) if orders else ZERO),
            "expenses": money(expenses.get(business.id, ZERO)),
        },
        "counts": {
            "users": len(people),
            "owners": sum(1 for row in people if row.is_owner),
            "active_users": sum(1 for row in people if row.is_active),
            "branches": business.branches.count(),
            "products": business.products.count(),
            "customers": (
                business.customers.count()
                + business.showroom_customers.count()
                + business.hostel_customers.count()
                + business.rental_customers.count()
            ),
        },
        "trend": _daily_trend(start, end, start_date, end_date, business.id),
        "payments": _payment_mix(start, end, start_date, end_date, business.id),
        "top_products": [
            {
                "product": row["variant__product__name"] or "Product",
                "qty": f"{(row['qty'] or ZERO):.3f}",
                "revenue": money(row["revenue"]),
            }
            for row in product_rows
            if (row["qty"] or ZERO) > 0
        ],
        "recent_sales": recent_activity(start, end, start_date, end_date, business.id, limit=20),
        "users": [
            {
                "id": str(row.id),
                "name": row.full_name or row.email,
                "email": row.email,
                "phone": row.phone,
                "is_owner": row.is_owner,
                "is_active": row.is_active,
                "role_name": row.role.name if row.role_id else None,
                "last_login": row.last_login.isoformat() if row.last_login else None,
                "date_joined": row.date_joined.isoformat(),
            }
            for row in people
        ],
    }


def annotated_businesses():
    return Business.objects.annotate(
        user_count=Count("users", distinct=True),
        branch_count=Count("branches", distinct=True),
        product_count=Count("products", distinct=True),
        customer_count=Count("customers", distinct=True),
        sale_count=Count(
            "pos_sales",
            filter=Q(pos_sales__status__in=OPEN_SALE_STATUSES),
            distinct=True,
        ),
        owner_email=MaxOwnerEmail(),
    ).order_by("-created_at")


def MaxOwnerEmail():
    from django.db.models import CharField, OuterRef, Subquery

    owner = User.objects.filter(business_id=OuterRef("pk"), is_owner=True).order_by("date_joined")
    return Subquery(owner.values("email")[:1], output_field=CharField())
