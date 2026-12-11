"""Starter BBQ menu for a restaurant business.

Prices follow a typical Pakistani charcoal-BBQ rate card: quarter / half / full
for boti and kabab, half / full for karahi and sajji, and single rates for
sides and drinks. Food is made to order, so stock is not tracked.
"""

from pathlib import Path

from django.core.files.base import File

SEED_IMAGES = Path(__file__).resolve().parent.parent / "catalog" / "seed_images" / "restaurant"

RESTAURANT_CATEGORIES = (
    "BBQ",
    "Karahi",
    "Specials",
    "Sides",
    "Drinks",
)

RESTAURANT_EXPENSE_CATEGORIES = (
    "Meat",
    "Charcoal and gas",
    "Bread and salad",
    "Cold drinks",
)


def _rs(amount: int) -> str:
    return f"{int(amount)}.00"


def _cost(sell: int, ratio: float = 0.40) -> str:
    return _rs(int(round(sell * ratio)))


def _portion(label: str, code: str, sell: int):
    return (label, code, _cost(sell), _rs(sell))


RESTAURANT_PORTIONS = (
    {
        "name": "Malai Boti",
        "category": "BBQ",
        "sku": "BBQ-MALAI",
        "image": "malai-boti.jpg",
        "description": "Creamy malai chicken boti. Quarter, half or full.",
        "default": "H",
        "portions": (
            _portion("Quarter", "Q", 350),
            _portion("Half", "H", 700),
            _portion("Full", "F", 1400),
        ),
    },
    {
        "name": "Bari Bihari Boti",
        "category": "BBQ",
        "sku": "BBQ-BIHARI",
        "image": "bihari-boti.jpg",
        "description": "Spicy bihari boti. Quarter, half or full.",
        "default": "H",
        "portions": (
            _portion("Quarter", "Q", 450),
            _portion("Half", "H", 900),
            _portion("Full", "F", 1800),
        ),
    },
    {
        "name": "Sheesh Tawook",
        "category": "BBQ",
        "sku": "BBQ-TAWOOK",
        "image": "sheesh-tawook.jpg",
        "description": "Sheesh tawook skewers. Quarter, half or full.",
        "default": "H",
        "portions": (
            _portion("Quarter", "Q", 450),
            _portion("Half", "H", 900),
            _portion("Full", "F", 1800),
        ),
    },
    {
        "name": "Special Neplit",
        "category": "BBQ",
        "sku": "BBQ-NEPLIT",
        "image": "special-neplit.jpg",
        "description": "Special mixed grill plate. Quarter, half or full.",
        "default": "H",
        "portions": (
            _portion("Quarter", "Q", 450),
            _portion("Half", "H", 900),
            _portion("Full", "F", 1800),
        ),
    },
    {
        "name": "Chicken Kabab",
        "category": "BBQ",
        "sku": "BBQ-CHKAB",
        "image": "chicken-kabab.jpg",
        "description": "Chicken seekh kabab. Quarter, half or full.",
        "default": "H",
        "portions": (
            _portion("Quarter", "Q", 175),
            _portion("Half", "H", 700),
            _portion("Full", "F", 1400),
        ),
    },
    {
        "name": "Beef Kabab",
        "category": "BBQ",
        "sku": "BBQ-BFKAB",
        "image": "beef-kabab.jpg",
        "description": "Beef seekh kabab. Quarter, half or full.",
        "default": "H",
        "portions": (
            _portion("Quarter", "Q", 250),
            _portion("Half", "H", 1000),
            _portion("Full", "F", 2000),
        ),
    },
    {
        "name": "Reshmi Kabab",
        "category": "BBQ",
        "sku": "BBQ-RESHMI",
        "image": "reshmi-kabab.jpg",
        "description": "Reshmi kabab. Quarter, half or full.",
        "default": "H",
        "portions": (
            _portion("Quarter", "Q", 200),
            _portion("Half", "H", 800),
            _portion("Full", "F", 1600),
        ),
    },
    {
        "name": "Cheese Kabab",
        "category": "BBQ",
        "sku": "BBQ-CHEESE",
        "image": "cheese-kabab.jpg",
        "description": "Cheese kabab. Quarter, half or full.",
        "default": "H",
        "portions": (
            _portion("Quarter", "Q", 250),
            _portion("Half", "H", 1000),
            _portion("Full", "F", 2000),
        ),
    },
    {
        "name": "Chicken Karahi",
        "category": "Karahi",
        "sku": "KRH-CHKN",
        "image": "chicken-karahi.jpg",
        "description": "Chicken karahi. Half or full.",
        "default": "H",
        "portions": (
            _portion("Half", "H", 1000),
            _portion("Full", "F", 1800),
        ),
    },
    {
        "name": "Mutton Karahi",
        "category": "Karahi",
        "sku": "KRH-MUTN",
        "image": "mutton-karahi.jpg",
        "description": "Mutton karahi. Half or full.",
        "default": "H",
        "portions": (
            _portion("Half", "H", 2400),
            _portion("Full", "F", 4800),
        ),
    },
    {
        "name": "Desi Murgh Karahi",
        "category": "Karahi",
        "sku": "KRH-DESI",
        "image": "desi-murgh.jpg",
        "description": "Desi murgh karahi. Half or full.",
        "default": "H",
        "portions": (
            _portion("Half", "H", 2400),
            _portion("Full", "F", 4800),
        ),
    },
    {
        "name": "Mutton Qeema",
        "category": "Karahi",
        "sku": "KRH-QEEMA",
        "image": "mutton-qeema.jpg",
        "description": "Mutton qeema. Half or full.",
        "default": "H",
        "portions": (
            _portion("Half", "H", 2500),
            _portion("Full", "F", 5000),
        ),
    },
    {
        "name": "Beef Kabab Masala",
        "category": "Karahi",
        "sku": "KRH-BFMAS",
        "image": "beef-kabab-masala.jpg",
        "description": "Beef kabab masala. Half or full.",
        "default": "H",
        "portions": (
            _portion("Half", "H", 1200),
            _portion("Full", "F", 2400),
        ),
    },
    {
        "name": "Mutton Chops Roast",
        "category": "Karahi",
        "sku": "KRH-CHOPS",
        "image": "mutton-chops.jpg",
        "description": "Mutton chops roast. Half or full.",
        "default": "H",
        "portions": (
            _portion("Half", "H", 2500),
            _portion("Full", "F", 5000),
        ),
    },
    {
        "name": "Chicken White Karahi",
        "category": "Karahi",
        "sku": "KRH-WHITE",
        "image": "white-karahi.jpg",
        "description": "Chicken white karahi. Half or full.",
        "default": "H",
        "portions": (
            _portion("Half", "H", 1200),
            _portion("Full", "F", 2000),
        ),
    },
    {
        "name": "Kabab Masala",
        "category": "Karahi",
        "sku": "KRH-KBMAS",
        "image": "kabab-masala.jpg",
        "description": "Kabab masala. Half or full.",
        "default": "H",
        "portions": (
            _portion("Half", "H", 1000),
            _portion("Full", "F", 1800),
        ),
    },
    {
        "name": "Sajji",
        "category": "Specials",
        "sku": "SPC-SAJJI",
        "image": "sajji.jpg",
        "description": "Charcoal sajji. Half or full.",
        "default": "H",
        "portions": (
            _portion("Half", "H", 1300),
            _portion("Full", "F", 2400),
        ),
    },
)

RESTAURANT_SINGLES = (
    {"name": "Leg Piece", "category": "BBQ", "sku": "BBQ-LEG", "image": "leg-piece.jpg", "price": 400, "description": "BBQ chicken leg piece."},
    {"name": "Chest Piece", "category": "BBQ", "sku": "BBQ-CHEST", "image": "chest-piece.jpg", "price": 450, "description": "BBQ chicken chest piece."},
    {"name": "Tawa Piece", "category": "Karahi", "sku": "KRH-TAWA", "image": "tawa-piece.jpg", "price": 800, "description": "Tawa chicken piece."},
    {"name": "Methi", "category": "Specials", "sku": "SPC-METHI", "image": "methi.jpg", "price": 1700, "description": "Methi special, one portion."},
    {"name": "Quarter Leg", "category": "Specials", "sku": "SPC-QLEG", "image": "leg-piece.jpg", "price": 650, "description": "Quarter chicken leg."},
    {"name": "Quarter Chest", "category": "Specials", "sku": "SPC-QCHEST", "image": "chest-piece.jpg", "price": 750, "description": "Quarter chicken chest."},
    {"name": "Raita", "category": "Sides", "sku": "SIDE-RAITA", "image": "raita.jpg", "price": 50, "description": "Raita."},
    {"name": "Salad", "category": "Sides", "sku": "SIDE-SALAD", "image": "salad.jpg", "price": 100, "description": "Salad."},
    {"name": "Plain Naan", "category": "Sides", "sku": "SIDE-NAAN", "image": "plain-naan.jpg", "price": 30, "description": "Plain naan."},
    {"name": "Roghni Naan", "category": "Sides", "sku": "SIDE-ROGHNI", "image": "roghni-naan.jpg", "price": 70, "description": "Roghni naan."},
    {"name": "Water Bottle", "category": "Drinks", "sku": "DRK-WATER", "image": "water-bottle.jpg", "price": 60, "description": "Small water bottle.", "cost_ratio": 0.55},
    {"name": "Chai", "category": "Drinks", "sku": "DRK-CHAI", "image": "chai.jpg", "price": 60, "description": "Tea.", "cost_ratio": 0.35},
    {"name": "Cold Drink Bottle", "category": "Drinks", "sku": "DRK-COLD", "image": "cola-bottle.jpg", "price": 120, "description": "Cold drink bottle.", "cost_ratio": 0.55},
    {"name": "Regular", "category": "Drinks", "sku": "DRK-REG", "image": "regular-drink.jpg", "price": 80, "description": "Regular cold drink.", "cost_ratio": 0.55},
    {"name": "Next Cola 1 ltr", "category": "Drinks", "sku": "DRK-NEXT1", "image": "cola-bottle.jpg", "price": 150, "description": "Next Cola 1 litre.", "cost_ratio": 0.55},
    {"name": "Next Cola 1.5 ltr", "category": "Drinks", "sku": "DRK-NEXT15", "image": "cola-large.jpg", "price": 200, "description": "Next Cola 1.5 litre.", "cost_ratio": 0.55},
    {"name": "Coke 1 ltr", "category": "Drinks", "sku": "DRK-COKE1", "image": "cola-bottle.jpg", "price": 170, "description": "Coke 1 litre.", "cost_ratio": 0.55},
    {"name": "Coke 1.5 ltr", "category": "Drinks", "sku": "DRK-COKE15", "image": "cola-large.jpg", "price": 220, "description": "Coke 1.5 litre.", "cost_ratio": 0.55},
)


def _sample_qty(name: str, label: str, category: str) -> int:
    if label == "Quarter":
        return 20
    if label == "Half":
        return 12
    if label == "Full":
        return 6
    if category == "Drinks":
        return 24
    if "Naan" in name:
        return 30
    if name in {"Raita", "Salad"}:
        return 20
    return 10


def _give_sample(variant, qty: int):
    from decimal import Decimal

    from apps.accounts.models import User
    from apps.core.branch import shop_branch
    from apps.inventory.engine import apply_movement
    from apps.inventory.models import MovementType

    product = variant.product
    if not product.track_stock:
        product.track_stock = True
        product.save(update_fields=["track_stock", "updated_at"])
    branch = shop_branch(product.business)
    if not branch or qty <= 0:
        return
    user = User.objects.filter(business=product.business, is_owner=True).first()
    apply_movement(
        variant=variant,
        branch=branch,
        movement_type=MovementType.STOCK_IN,
        quantity=Decimal(qty),
        user=user,
        reason="Sample opening stock",
        reference_type="opening_stock",
        reference_id=variant.id,
        idempotency_key=f"rs:{variant.id}:{branch.id}",
    )


def _attach_image(product, filename: str):
    if not filename or product.image:
        return
    path = SEED_IMAGES / filename
    if not path.is_file():
        return
    with path.open("rb") as handle:
        product.image.save(filename, File(handle), save=True)


def seed_restaurant_catalog(business) -> int:
    from apps.businesses.models import TaxRate
    from apps.catalog.models import Category, Product, ProductVariant, Unit
    from apps.finance.models import ExpenseCategory

    from apps.core.services import seed_units

    seed_units(business)
    unit = Unit.objects.filter(business=business, short_code="pcs").first() or Unit.objects.filter(business=business).first()
    if not unit:
        return 0
    tax = TaxRate.objects.filter(business=business, is_default=True).first()
    for name in RESTAURANT_CATEGORIES:
        Category.objects.get_or_create(
            business=business,
            name=name,
            defaults={"kind": Category.Kind.PRODUCT},
        )
    for name in RESTAURANT_EXPENSE_CATEGORIES:
        ExpenseCategory.objects.get_or_create(
            business=business,
            name=name,
            defaults={"is_system": True},
        )

    created = 0
    for row in RESTAURANT_PORTIONS:
        existing = Product.objects.filter(business=business, sku=row["sku"]).first()
        if existing:
            _attach_image(existing, row["image"])
            for label, code, _cost_price, _price in row["portions"]:
                variant = existing.variants.filter(sku=f"{row['sku']}-{code}").first()
                if variant:
                    _give_sample(variant, _sample_qty(row["name"], label, row["category"]))
            continue
        default_code = row["default"]
        default_portion = next(portion for portion in row["portions"] if portion[1] == default_code)
        category = Category.objects.filter(business=business, name=row["category"]).first()
        product = Product.objects.create(
            business=business,
            name=row["name"],
            description=row["description"],
            category=category,
            unit=unit,
            tax_rate=tax,
            sku=row["sku"],
            cost_price=default_portion[2],
            selling_price=default_portion[3],
            item_kind=Product.ItemKind.PRODUCT,
            track_stock=True,
            has_variants=True,
        )
        _attach_image(product, row["image"])
        for label, code, cost, price in row["portions"]:
            variant = ProductVariant.objects.create(
                business=business,
                product=product,
                name=label,
                sku=f"{row['sku']}-{code}",
                attributes={"portion": label},
                cost_price=cost,
                selling_price=price,
                is_default=code == default_code,
            )
            _give_sample(variant, _sample_qty(row["name"], label, row["category"]))
        created += 1

    for row in RESTAURANT_SINGLES:
        existing = Product.objects.filter(business=business, sku=row["sku"]).first()
        if existing:
            _attach_image(existing, row["image"])
            variant = existing.variants.filter(sku=row["sku"]).first() or existing.variants.first()
            if variant:
                _give_sample(variant, _sample_qty(row["name"], "", row["category"]))
            continue
        category = Category.objects.filter(business=business, name=row["category"]).first()
        price = row["price"]
        cost = _cost(price, row.get("cost_ratio", 0.40))
        product = Product.objects.create(
            business=business,
            name=row["name"],
            description=row.get("description", ""),
            category=category,
            unit=unit,
            tax_rate=tax,
            sku=row["sku"],
            cost_price=cost,
            selling_price=_rs(price),
            item_kind=Product.ItemKind.PRODUCT,
            track_stock=True,
            has_variants=False,
        )
        _attach_image(product, row["image"])
        variant = ProductVariant.objects.create(
            business=business,
            product=product,
            name=product.name,
            sku=product.sku,
            cost_price=product.cost_price,
            selling_price=product.selling_price,
            is_default=True,
        )
        _give_sample(variant, _sample_qty(row["name"], "", row["category"]))
        created += 1
    return created
