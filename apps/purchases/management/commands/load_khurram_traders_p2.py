"""
Management command to load Khurram Traders invoice 117753 – Page 2 data.

Usage:
    python manage.py load_khurram_traders_p2 --email owner@example.com
    python manage.py load_khurram_traders_p2 --email owner@example.com --dry-run

This command appends Page 2 medicines to the existing PO/GR created by
load_khurram_traders (Page 1). It skips any medicine whose SKU already exists.
"""
import datetime
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model

User = get_user_model()

# ── Page 2 medicine data ──────────────────────────────────────────────────────
# (name, pack, batch_no, expiry_str, rate, qty, dosage_form, strength)
MEDICINES_P2 = [
    ("MOVAX 4MG TAB (NEW)",      "20'S",  "116P014", "2029-07-01", Decimal("620.50"),  1,  "TAB",  "4MG"),
    ("NADEE CREAM",               "10GM",  "335P012", "2028-06-01", Decimal("382.50"),  1,  "CREAM","10GM"),
    ("NEO-ANTIAL 5MG TAB",        "10'S",  "129P002", "2028-07-01", Decimal("246.50"),  3,  "TAB",  "5MG"),
    ("NEO-SEDIL ORAL SOLUTION",   "90ML",  "132P005", "2028-05-01", Decimal("127.50"),  5,  "SOLN", "90ML"),
    ("NIMS 100MG TAB",            "30'S",  "133P126", "2028-07-01", Decimal("335.75"), 10,  "TAB",  "100MG"),
    ("NOVIDAT 125MG ORAL SUSP",   "50ML",  "346P272", "2028-08-01", Decimal("189.01"),  5,  "SUSP", "125MG"),
    ("NOVIDAT 250MG TAB",         "10'S",  "138P034", "2029-07-01", Decimal("246.50"),  5,  "TAB",  "250MG"),
    ("NOVIDAT 500MG TAB",         "10'S",  "139P126", "2029-06-01", Decimal("378.25"),  8,  "TAB",  "500MG"),
    ("ORGLU 80MG/80MG TAB",       "30'S",  "156P021", "2028-07-01", Decimal("344.25"),  6,  "TAB",  "80MG/80MG"),
    ("ORNO RAPID 8MG TAB",        "20'S",  "159P003", "2028-06-01", Decimal("442.00"),  1,  "TAB",  "8MG"),
    ("OXIDIL 1GM (IV) INJ",       "VIAL",  "296P074", "2028-08-01", Decimal("408.00"),  5,  "INJ",  "1GM IV"),
    ("OXIDIL 250MG IM INJ",       "VIAL",  "292P021", "2028-06-01", Decimal("191.25"),  5,  "INJ",  "250MG IM"),
    ("OXIDIL 250MG IV INJ",       "VIAL",  "293P024", "2028-07-01", Decimal("195.50"),  5,  "INJ",  "250MG IV"),
    ("OXIDIL 500MG (IM) INJ",     "VIAL",  "294P017", "2028-04-01", Decimal("276.25"),  5,  "INJ",  "500MG IM"),
    ("OXIDIL 500MG (IV) INJ",     "VIAL",  "295P029", "2028-07-01", Decimal("284.75"),  5,  "INJ",  "500MG IV"),
    ("OZIRIS ORAL SOLUTION",      "150ML", "160P006", "2028-06-01", Decimal("131.75"),  5,  "SOLN", "150ML"),
    ("PROVAS-N FORTE",            "20'S",  "175P111", "2028-07-01", Decimal("204.00"),  2,  "TAB",  "FORTE"),
    ("RECADA CHILDREN SACHET",    "10'S",  "179P006", "2028-06-01", Decimal("395.25"),  1,  "SACHET","CHILDREN"),
    ("RECADA SACHET 10MG",        "16'S",  "178P006", "2028-05-01", Decimal("522.75"),  1,  "SACHET","10MG"),
    ("RITHMO DROP",               "25ML",  "191P006", "2028-03-01", Decimal("177.98"),  8,  "DROP", "25ML"),
    ("SAMI-CLAV DS 625MG TAB",    "—",     "26FB014", "2028-07-01", Decimal("197.93"), 10,  "TAB",  "DS 625MG"),
    ("TEPH 20 CAPS",              "14'S",  "306P003", "2028-06-01", Decimal("309.40"),  5,  "CAP",  "20MG"),
    ("TEPH 40 CAPS",              "14'S",  "307P004", "2028-07-01", Decimal("418.23"),  5,  "CAP",  "40MG"),
    ("TONOFLEX-P TAB",            "20'S",  "248P105", "2028-08-01", Decimal("408.00"), 15,  "TAB",  "FORTE"),
    ("TRIMETABOL SYP",            "150ML", "244P125", "2027-10-01", Decimal("212.50"),  5,  "SYP",  "150ML"),
    ("URIGO 40MG TAB",            "20'S",  "254P005", "2028-06-01", Decimal("403.75"),  5,  "TAB",  "40MG"),
    ("VONOLIA 10MG TAB",          "14'S",  "211P002", "2028-08-01", Decimal("297.50"),  2,  "TAB",  "10MG"),
    ("VONOLIA 20MG TAB",          "14'S",  "212P003", "2028-06-01", Decimal("442.00"),  2,  "TAB",  "20MG"),
    ("XYQUIL DR 10MG TAB",        "30'S",  "262P004", "2028-04-01", Decimal("272.00"),  3,  "TAB",  "DR 10MG"),
]


class Command(BaseCommand):
    help = "Load Khurram Traders invoice 117753 – Page 2 medicines"

    def add_arguments(self, parser):
        parser.add_argument(
            "--email",
            required=True,
            help="Email of the pharmacy business owner",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview what will be created without saving",
        )

    def handle(self, *args, **options):
        from django.db import transaction
        from apps.businesses.models import Business
        from apps.catalog.models import Brand, Category, Product, ProductVariant, Unit
        from apps.core.branch import shop_branch
        from apps.inventory.engine import apply_movement
        from apps.inventory.models import MovementType
        from apps.purchases.models import (
            GoodsReceipt, GoodsReceiptLine,
            PurchaseOrder, PurchaseOrderLine,
            Supplier, SupplierPayable,
        )

        email    = options["email"]
        dry_run  = options["dry_run"]

        # ── Owner ────────────────────────────────────────────────────────────
        try:
            owner = User.objects.select_related("business").get(
                email__iexact=email, is_owner=True
            )
        except User.DoesNotExist:
            raise CommandError(f"No business owner found: {email}")

        business = owner.business
        if not business:
            raise CommandError("User has no business attached.")

        self.stdout.write(f"Business : {business.name}")
        if dry_run:
            self.stdout.write(self.style.WARNING("DRY RUN — nothing will be saved.\n"))

        with transaction.atomic():
            # ── Require Page 1 objects to exist ──────────────────────────────
            supplier = Supplier.objects.filter(
                business=business, name="Khurram Traders"
            ).first()
            if not supplier:
                raise CommandError(
                    "Khurram Traders supplier not found. "
                    "Run load_khurram_traders (Page 1) first."
                )

            po = PurchaseOrder.objects.filter(
                business=business, number="PO-KT-117753"
            ).first()
            if not po:
                raise CommandError(
                    "Purchase order PO-KT-117753 not found. "
                    "Run load_khurram_traders (Page 1) first."
                )

            gr = GoodsReceipt.objects.filter(
                business=business, number="GR-KT-117753"
            ).first()
            if not gr:
                raise CommandError(
                    "Goods receipt GR-KT-117753 not found. "
                    "Run load_khurram_traders (Page 1) first."
                )

            branch = shop_branch(business)
            if not branch:
                raise CommandError("No branch found.")

            brand, _    = Brand.objects.get_or_create(business=business, name="SAMI Pharmaceuticals")
            category, _ = Category.objects.get_or_create(business=business, name="Pharmaceuticals")
            unit = (
                Unit.objects.filter(business=business, short_code__iexact="pcs").first()
                or Unit.objects.filter(business=business).first()
            )
            if not unit:
                unit = Unit.objects.create(business=business, name="Pieces", short_code="pcs")

            # Track SKUs used in THIS run to handle same-name products
            seen_skus: dict[str, int] = {}
            added = 0
            skipped = 0
            total_cost = Decimal("0")

            for (name, pack, batch_no, expiry_str, rate, qty, dosage_form, strength) in MEDICINES_P2:

                # Build SKU
                base_sku = name.upper().replace(" ", "-")[:30]
                seen_skus[base_sku] = seen_skus.get(base_sku, 0) + 1
                sku = base_sku if seen_skus[base_sku] == 1 else f"{base_sku}-{seen_skus[base_sku]}"

                # ── Duplicate check — skip if SKU already exists ─────────────
                if Product.objects.filter(business=business, sku=sku).exists():
                    self.stdout.write(
                        self.style.WARNING(f"  SKIP (exists): {name} [{sku}]")
                    )
                    skipped += 1
                    continue

                selling_price = (rate * Decimal("1.15")).quantize(Decimal("0.01"))
                expiry_date   = datetime.date.fromisoformat(expiry_str)

                # ── Create product ───────────────────────────────────────────
                product = Product.objects.create(
                    business=business,
                    name=name,
                    sku=sku,
                    description=f"Pack: {pack} | Batch: {batch_no} | SAMI Pharmaceuticals",
                    brand=brand,
                    category=category,
                    unit=unit,
                    cost_price=rate,
                    selling_price=selling_price,
                    track_stock=True,
                    batch_no=batch_no,
                    expiry_date=expiry_date,
                    strength=strength,
                    dosage_form=dosage_form,
                    is_active=True,
                )

                variant = ProductVariant.objects.create(
                    business=business,
                    product=product,
                    name=name,
                    sku=sku,
                    cost_price=rate,
                    selling_price=selling_price,
                    is_default=True,
                    pack_quantity=Decimal("0"),
                    pack_price=Decimal("0"),
                    pack_barcode="",
                )

                line_total  = rate * qty
                total_cost += line_total

                # ── Append to existing PO ────────────────────────────────────
                PurchaseOrderLine.objects.create(
                    order=po,
                    variant=variant,
                    quantity=Decimal(qty),
                    received_qty=Decimal(qty),
                    unit_cost=rate,
                )

                # ── Append to existing GR ────────────────────────────────────
                GoodsReceiptLine.objects.create(
                    receipt=gr,
                    variant=variant,
                    quantity=Decimal(qty),
                    unit_cost=rate,
                )

                # ── Stock movement ───────────────────────────────────────────
                apply_movement(
                    variant=variant,
                    branch=branch,
                    movement_type=MovementType.PURCHASE,
                    quantity=Decimal(qty),
                    user=owner,
                    reason="Khurram Traders Invoice 117753 – Page 2",
                    reference_type="goods_receipt",
                    reference_id=gr.id,
                    idempotency_key=f"kt117753p2:{variant.id}",
                )

                self.stdout.write(
                    f"  {'[dry] ' if dry_run else ''}+ {name} | "
                    f"SKU: {sku} | Batch: {batch_no} | "
                    f"Exp: {expiry_str} | Rs {rate} × {qty} = {line_total}"
                )
                added += 1

            # ── Update supplier payable total ────────────────────────────────
            if added > 0 and not dry_run:
                payable = SupplierPayable.objects.filter(
                    business=business, goods_receipt=gr
                ).first()
                if payable:
                    payable.amount += total_cost
                    payable.save(update_fields=["amount", "updated_at"])

            if dry_run:
                transaction.set_rollback(True)
                self.stdout.write(self.style.WARNING(
                    f"\nDRY RUN complete. Would add {added} medicines, skip {skipped} duplicates."
                ))
            else:
                self.stdout.write(self.style.SUCCESS(
                    f"\n✓ Page 2 loaded!"
                    f"\n  Added   : {added} medicines"
                    f"\n  Skipped : {skipped} duplicates"
                    f"\n  Value   : Rs {total_cost:,.2f}"
                    f"\n  PO      : PO-KT-117753 (appended)"
                    f"\n  GR      : GR-KT-117753 (appended)"
                ))
