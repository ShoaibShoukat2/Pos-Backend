"""Paid packages. Keep frontend/src/lib/plan.ts in step with these codes."""

from rest_framework.exceptions import PermissionDenied, ValidationError

BASIC = "basic"
BUSINESS = "business"
ENTERPRISE = "enterprise"

PLAN_META = {
    BASIC: {"code": BASIC, "name": "Basic", "price": 1000},
    BUSINESS: {"code": BUSINESS, "name": "Business", "price": 3000},
    ENTERPRISE: {"code": ENTERPRISE, "name": "Enterprise", "price": 5000},
}

_BASIC_FEATURES = {
    "pos",
    "products",
    "customers",
    "invoices",
    "dashboard",
    "cash",
}
_BUSINESS_FEATURES = _BASIC_FEATURES | {
    "returns",
    "reports",
    "promotions",
    "purchases",
    "expenses",
    "price_check",
    "shelves",
    "customer_credit",
    "tax",
    "invoice_designs",
}
_ENTERPRISE_FEATURES = _BUSINESS_FEATURES | {
    "services",
    "roles",
    "currencies",
}

FEATURES = {
    BASIC: _BASIC_FEATURES,
    BUSINESS: _BUSINESS_FEATURES,
    ENTERPRISE: _ENTERPRISE_FEATURES,
}

LIMITS = {
    BASIC: {"products": 100, "staff": 1, "branches": 1, "customers": 100},
    BUSINESS: {"products": 1000, "staff": 5, "branches": 3, "customers": 1000},
    ENTERPRISE: {"products": None, "staff": None, "branches": None, "customers": None},
}

FEATURE_LABELS = {
    "returns": "Returns",
    "reports": "Reports",
    "promotions": "Promotions",
    "purchases": "Purchases and suppliers",
    "expenses": "Expenses",
    "price_check": "Public price checker",
    "shelves": "Pharmacy shelves",
    "customer_credit": "Customer credit",
    "tax": "Tax rates",
    "invoice_designs": "Extra invoice designs",
    "services": "Services",
    "roles": "Roles and extra users",
    "currencies": "Extra currencies",
}

ALIASES = {
    "1000": BASIC,
    "basic": BASIC,
    "starter": BASIC,
    "3000": BUSINESS,
    "business": BUSINESS,
    "growth": BUSINESS,
    "plus": BUSINESS,
    "5000": ENTERPRISE,
    "enterprise": ENTERPRISE,
}

# None means the path is allowed. More specific prefixes come first.
PATH_FEATURES = (
    ("/api/reports/owner/", None),
    ("/api/reports/dashboard/", None),
    ("/api/reports/", "reports"),
    ("/api/promotions/", "promotions"),
    ("/api/suppliers/", "purchases"),
    ("/api/purchase-orders/", "purchases"),
    ("/api/goods-receipts/", "purchases"),
    ("/api/payables/", "purchases"),
    ("/api/supplier-payments/", "purchases"),
    ("/api/expense-categories/", "expenses"),
    ("/api/expenses/", "expenses"),
    ("/api/pos/returns/", "returns"),
    ("/api/roles/", "roles"),
    ("/api/users/", "roles"),
    ("/api/permissions/", "roles"),
    ("/api/currencies/", "currencies"),
    ("/api/tax-rates/", "tax"),
    ("/api/customer-sales/", "customer_credit"),
    ("/api/customer-payments/", "customer_credit"),
)

_GUARD_INSTALLED = False


def normalize_plan(code, default=ENTERPRISE) -> str:
    key = str(code or "").strip().lower()
    return ALIASES.get(key, default)


def plan_meta(code) -> dict:
    return PLAN_META[normalize_plan(code)]


def has_feature(plan, feature: str) -> bool:
    return feature in FEATURES[normalize_plan(plan)]


def cheapest_plan(feature: str) -> str:
    for code in (BASIC, BUSINESS, ENTERPRISE):
        if feature in FEATURES[code]:
            return code
    return ENTERPRISE


def locked_message(plan, feature: str) -> str:
    current = plan_meta(plan)
    needed = plan_meta(cheapest_plan(feature))
    label = FEATURE_LABELS.get(feature, "This feature")
    return (
        f"{label} is not included in the {current['name']} package "
        f"(Rs {current['price']:,}/month). "
        f"It is included from {needed['name']} (Rs {needed['price']:,}/month)."
    )


def feature_for_path(path: str, method: str = "GET"):
    path = (path or "").split("?", 1)[0]
    if not path.endswith("/"):
        path += "/"
    feature = None
    matched = False
    for prefix, code in PATH_FEATURES:
        if path.startswith(prefix):
            feature = code
            matched = True
            break
    if not matched or not feature:
        return None
    if feature == "customer_credit" and method.upper() in {"GET", "HEAD", "OPTIONS"}:
        return None
    return feature


def deny_locked_feature(request):
    user = getattr(request, "user", None)
    if not user or not getattr(user, "is_authenticated", False):
        return
    if getattr(user, "is_platform_admin", False):
        return
    business = getattr(user, "business", None)
    if business is None:
        return
    feature = feature_for_path(getattr(request, "path", ""), getattr(request, "method", "GET"))
    if feature and not has_feature(business.plan, feature):
        raise PermissionDenied(locked_message(business.plan, feature))


def install_plan_guard():
    global _GUARD_INSTALLED
    if _GUARD_INSTALLED:
        return
    from rest_framework.views import APIView

    original = APIView.initial

    def initial(self, request, *args, **kwargs):
        original(self, request, *args, **kwargs)
        deny_locked_feature(request)

    APIView.initial = initial
    _GUARD_INSTALLED = True


def set_plan(business, code):
    plan = ALIASES.get(str(code or "").strip().lower())
    if not plan:
        raise ValidationError({"plan": "Choose basic (1000), business (3000), or enterprise (5000)."})
    business.plan = plan
    business.save(update_fields=["plan", "updated_at"])
    return plan


def limit_for(plan, key: str):
    return LIMITS[normalize_plan(plan)][key]


def limit_noun(business, key: str) -> str:
    kind = getattr(business, "business_type", "") or ""
    if key == "products":
        if kind == "hostel":
            return "rooms"
        if kind in {"car_showroom", "rent_a_car"}:
            return "cars"
        return "products"
    if key == "staff":
        return "staff logins"
    if key == "branches":
        return "branches"
    return "customers"


def usage_count(business, key: str) -> int:
    kind = business.business_type
    if key == "products":
        if kind == "car_showroom":
            from apps.showroom.models import Car

            return Car.objects.filter(business=business).count()
        if kind == "rent_a_car":
            from apps.rental.models import RentalCar

            return RentalCar.objects.filter(business=business).count()
        if kind == "hostel":
            from apps.hostel.models import HostelRoom

            return HostelRoom.objects.filter(business=business, is_deleted=False).count()
        from apps.catalog.models import Product

        return Product.objects.filter(business=business, item_kind=Product.ItemKind.PRODUCT).count()
    if key == "staff":
        from apps.accounts.models import User

        return User.objects.filter(business=business, is_owner=False).count()
    if key == "branches":
        if kind == "hostel":
            from apps.hostel.models import HostelBranch

            return HostelBranch.objects.filter(business=business, is_deleted=False).count()
        from apps.businesses.models import Branch

        return Branch.objects.filter(business=business).count()
    if key == "customers":
        if kind == "hostel":
            from apps.hostel.models import HostelCustomer

            return HostelCustomer.objects.filter(business=business, is_deleted=False).count()
        if kind == "car_showroom":
            from apps.showroom.models import ShowroomCustomer

            return ShowroomCustomer.objects.filter(business=business).count()
        if kind == "rent_a_car":
            from apps.rental.models import RentalCustomer

            return RentalCustomer.objects.filter(business=business).count()
        from apps.customers.models import Customer

        return Customer.objects.filter(business=business).count()
    return 0


def assert_feature(business, feature: str):
    if business is None or has_feature(business.plan, feature):
        return
    raise ValidationError({"detail": locked_message(business.plan, feature)})


def assert_limit(business, key: str):
    if business is None:
        return
    cap = limit_for(business.plan, key)
    if cap is None:
        return
    used = usage_count(business, key)
    if used >= cap:
        meta = plan_meta(business.plan)
        noun = limit_noun(business, key)
        raise ValidationError({
            "detail": (
                f"The {meta['name']} package (Rs {meta['price']:,}/month) includes {cap} {noun}. "
                "Upgrade the package to add more."
            )
        })


def package_payload(business) -> dict:
    meta = plan_meta(business.plan)
    code = meta["code"]
    limits = LIMITS[code]
    return {
        "code": code,
        "name": meta["name"],
        "price": meta["price"],
        "features": sorted(FEATURES[code]),
        "limits": limits,
        "limit_labels": {key: limit_noun(business, key) for key in limits},
        "usage": {key: usage_count(business, key) for key in limits},
    }
