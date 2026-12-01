from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework.exceptions import ValidationError

from apps.catalog.models import ProductVariant
from apps.businesses.models import Branch
from apps.core.branch import shop_branch
from apps.core.numbering import allocate_number
from apps.customers.ledger import apply_customer_ledger
from apps.customers.models import Customer, CustomerLedgerType, CustomerSale
from apps.finance.cash import apply_cash, require_open_session
from apps.finance.models import CashKind, PaymentMethod
from apps.inventory.engine import record_sale
from apps.pos.models import Sale, SaleLine, SalePayment, SaleStatus
from apps.promotions.engine import ZERO, money, price_lines

TWOPLACES = Decimal("0.01")


def _parse_when(value):
    if not value:
        return timezone.now()
    parsed = parse_datetime(value) if isinstance(value, str) else value
    if parsed is None:
        return timezone.now()
    if timezone.is_naive(parsed):
        return timezone.make_aware(parsed, timezone.get_current_timezone())
    return parsed


@transaction.atomic
def checkout_sale(*, business, user, payload: dict) -> Sale:
    client_uuid = payload.get("client_uuid")
    if not client_uuid:
        raise ValidationError({"client_uuid": "Required for offline sync."})
    existing = Sale.objects.filter(business=business, client_uuid=client_uuid).first()
    if existing:
        return existing

    branch_id = payload.get("branch")
    branch = Branch.objects.filter(business=business, pk=branch_id).first() if branch_id else None
    if not branch:
        branch = shop_branch(business)
    if not branch:
        raise ValidationError({"branch": "Shop is not set up."})

    raw_lines = payload.get("lines") or []
    if not raw_lines:
        raise ValidationError({"lines": "Add at least one item."})

    variants = {
        str(v.id): v
        for v in ProductVariant.objects.filter(
            business=business,
            id__in=[row.get("variant") for row in raw_lines],
            is_active=True,
        ).select_related("product__category")
    }
    items = []
    for row in raw_lines:
        variant = variants.get(str(row.get("variant")))
        if not variant:
            raise ValidationError({"lines": "An item is missing or inactive."})
        items.append(
            {
                "variant": variant,
                "quantity": row.get("quantity"),
                "sale_unit": row.get("sale_unit") or "piece",
            }
        )

    when = _parse_when(payload.get("sold_at"))

    # Price lines — promotions are applied here automatically
    priced = price_lines(business, items, when)
    subtotal = sum((row["line_total"] for row in priced), ZERO)

    # Manual discount (percent or fixed amount)
    manual_kind = (payload.get("manual_discount_kind") or "").strip()
    manual_value = money(payload.get("manual_discount_value") or 0)
    if manual_kind and not user.has_module_permission("sale.discount"):
        raise ValidationError({"manual_discount_kind": "You cannot apply a manual discount."})
    if manual_kind == "percent":
        disc_manual = money(subtotal * manual_value / Decimal("100"))
    elif manual_kind == "fixed":
        disc_manual = min(manual_value, subtotal)
    else:
        disc_manual = ZERO
        manual_kind = ""

    discount_total = disc_manual
    total = money(max(ZERO, subtotal - discount_total))

    cap = ZERO
    for row in priced:
        sell = Decimal(row["line_total"] or 0)
        cost = Decimal(row["variant"].cost_price or 0) * Decimal(row["quantity"] or 0)
        room = sell - cost
        if room > ZERO:
            cap += room
    cap = money(cap)
    if disc_manual > cap:
        raise ValidationError({"manual_discount_value": f"The most you can take off is Rs {cap}."})

    # Customer
    customer = None
    if payload.get("customer"):
        customer = Customer.objects.filter(business=business, pk=payload["customer"], is_active=True).first()
        if not customer:
            raise ValidationError({"customer": "Customer not found."})

    # Payment
    payments = payload.get("payments") or []
    tendered = money(sum((Decimal(p.get("amount") or 0) for p in payments), ZERO))
    if tendered < ZERO:
        raise ValidationError({"payments": "Payment cannot be negative."})
    paid = money(min(tendered, total))
    due = money(total - paid)

    # Credit validation
    if due > ZERO and not customer:
        raise ValidationError({"customer": "A customer is required for credit."})
    if due > ZERO and customer:
        # credit_limit = 0 means NO credit allowed
        if customer.credit_limit == ZERO:
            raise ValidationError({"customer": "This customer does not have a credit limit set."})
        if customer.receivable_balance + due > customer.credit_limit:
            raise ValidationError(
                f"Credit limit Rs {customer.credit_limit} would be exceeded. "
                f"Current balance Rs {customer.receivable_balance}."
            )

    methods = [p.get("method") or PaymentMethod.CASH for p in payments if Decimal(p.get("amount") or 0) > ZERO]
    primary_method = methods[0] if methods else PaymentMethod.CASH

    sale = Sale.objects.create(
        business=business,
        branch=branch,
        number=allocate_number(business, "POS", "POS"),
        client_uuid=client_uuid,
        customer=customer,
        status=SaleStatus.COMPLETED,
        subtotal=subtotal,
        discount_total=discount_total,
        total=total,
        paid_amount=paid,
        due_amount=due,
        net_total=total,
        coupon=None,
        coupon_code="",
        manual_discount_kind=manual_kind,
        manual_discount_value=manual_value,
        loyalty_earned=ZERO,
        loyalty_redeemed=ZERO,
        payment_method=primary_method,
        notes=payload.get("notes") or "",
        sold_at=when,
        created_by=user,
    )

    for row in priced:
        SaleLine.objects.create(
            business=business,
            sale=sale,
            variant=row["variant"],
            quantity=row["quantity"],
            free_qty=row["free_qty"],
            unit_price=row["unit_price"],
            promo_price=row["promo_price"],
            line_total=row["line_total"],
            promo_name=row["promo_name"],
            sale_unit=row.get("sale_unit") or "piece",
        )
        if row["variant"].product.track_stock:
            unit = (row.get("sale_unit") or "piece").lower()
            pieces = row["quantity"]
            if unit == "pack":
                stock_note = f"box, {pieces} pieces"
            elif unit == "carton":
                stock_note = f"carton, {pieces} pieces"
            else:
                stock_note = "1 piece" if pieces == 1 else f"{pieces} pieces"
            record_sale(
                variant=row["variant"],
                branch=branch,
                quantity=pieces,
                user=user,
                reference_id=sale.id,
                reason=f"POS {sale.number} · {stock_note}",
            )

    # Record payments
    cash_paid = ZERO
    remaining = paid
    for pay in payments:
        amount = money(pay.get("amount") or 0)
        if amount <= ZERO or remaining <= ZERO:
            continue
        applied = min(amount, remaining)
        method = pay.get("method") or PaymentMethod.CASH
        SalePayment.objects.create(business=business, sale=sale, method=method, amount=applied)
        remaining = money(remaining - applied)
        if method == PaymentMethod.CASH:
            cash_paid = money(cash_paid + applied)

    # Update cash session for cash payments
    if cash_paid > ZERO:
        session = require_open_session(branch)
        apply_cash(
            session=session,
            kind=CashKind.SALE,
            amount=cash_paid,
            user=user,
            reason=f"POS {sale.number}",
            reference_type="pos_sale",
            reference_id=sale.id,
        )

    # Update customer record and ledger
    if customer:
        customer.total_purchases += total
        customer.save(update_fields=["total_purchases", "updated_at"])
        if due > ZERO:
            apply_customer_ledger(
                customer=customer,
                entry_type=CustomerLedgerType.SALE,
                amount=due,
                user=user,
                reason=f"POS credit {sale.number}",
                reference_type="pos_sale",
                reference_id=sale.id,
            )
        CustomerSale.objects.create(
            business=business,
            number=sale.number,
            customer=customer,
            branch=branch,
            total=total,
            paid_amount=paid,
            due_amount=due,
            payment_method=primary_method,
            loyalty_points=ZERO,
            notes=f"POS {sale.number}",
            created_by=user,
            pos_sale=sale,
        )
    return sale
