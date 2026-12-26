"""
Management command to load ASIF Trading Corporation invoice 0480064
(Sale Tax Invoice, Date: 24/11/2026, Page 1 of 2).

Usage:
    python manage.py load_asif_trading --email owner@example.com
    python manage.py load_asif_trading --email owner@example.com --dry-run

Supplier  : ASIF Trading Corporation, 15-W Government Colony Okara
DSL No    : 02-355-0028-020000
NTN       : 1108706-4
Phone     : 0442-703080, 703278, 0316-409-0000
Booking   : Abdullah 03039750652
Delivery  : Naeem Ahmad 0306-7654598
Customer  : Dr Niaz Ahmad Pharmacy (Mandi) #1114
Invoice # : 0480064  |  Sale Order: 0337051  |  DSS ID: 0013031
Invoice Date : 24/11/2026  |  Due Date: 24/11/2026

Products are grouped by manufacturer in the invoice but stored flat here.
cost_price  = Rate column (before tax)
selling_price = cost_price × 1.15 (15% margin)
"""
import datetime
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model

User = get_user_model()

PO_NUMBER = "PO-ATC-0480064"
GR_NUMBER = "GR-ATC-0480064"

SUPPLIER = {
    "name":           "ASIF Trading Corporation",
    "phone":          "0442-703080 / 703278 / 0316-409-0000",
    "email":          "info@quirkysoft.com",
    "address":        "15-W, Government Colony Okara",
    "city":           "Okara",
    "tax_number":     "1108706-4",
    "license_no":     "02-355-0028-020000",
    "company_code":   "0480064",
    "website":        "",
    "salesman_name":  "Abdullah",
    "salesman_phone": "03039750652",
    "notes": (
        "Pharmaceutical Distributor. Delivery Man: Naeem Ahmad 0306-7654598. "
        "Powered by Quirky Tech (info@quirkysofttech.com / 0333-8380611, 0307-8835908)."
    ),
}

INVOICE_DATE  = datetime.date(2026, 11, 24)
POSTED_AT     = datetime.datetime(2026, 11, 24, 15, 26, 0)  # Printed On 24-Nov-2026 15:26

# ── Products ──────────────────────────────────────────────────────────────────
# (name, manufacturer, batch_no, expiry_str, rate, qty, dosage_form, strength)
# expiry_str: first day of expiry month from invoice
# Rate = per-unit trade price from invoice Rate column
# Grouped products (subtotal rows) are excluded — only individual lines included.
# Stock-bonus quantities (free units) are included as separate zero-rate lines
# so they enter stock correctly.

MEDICINES = [
    # ── 124 / NabiQasim Pharmaceuticals ──────────────────────────────────────
    ("KLEEM FREMA 120ML",              "NabiQasim",     "KE1144",    "2029-01-01", Decimal("212.50"),  6,  "SOLN",  "120ML"),

    # ── 140 / MartinDow Pharmaceuticals ──────────────────────────────────────
    ("LIBRAX DAGREETS 50S",            "MartinDow",     "2RE201",    "2029-10-01", Decimal("454.75"),  5,  "TAB",   "50'S"),

    # ── 137 / CCL Pharmaceuticals ────────────────────────────────────────────
    ("LINUS TABLET 5MG 10S",           "CCL",           "9Y116",     "2028-11-01", Decimal("381.65"),  4,  "TAB",   "5MG"),
    ("ORINASE TAB 2MG 20S",            "CCL",           "FP361",     "2029-01-01", Decimal("347.35"),  8,  "TAB",   "2MG"),

    # ── 140 / MartinDow Pvt Ltd (second block) ───────────────────────────────
    ("PROKIEN TAB 250MG 30S",          "MartinDow",     "002621",    "2029-01-01", Decimal("348.50"),  3,  "TAB",   "250MG"),

    # ── 120 / Genetics Pharma ─────────────────────────────────────────────────
    ("CALGAC SACHET",                  "Genetics",      "26CL004",   "2026-01-01", Decimal("356.57"),  5,  "SACHET",""),
    ("MONBERTA 5MG CHEWABLE TAB 14S",  "Genetics",      "26MY001",   "2026-09-01", Decimal("196.35"),  5,  "TAB",   "5MG"),
    ("MYOLAX TAB 20S",                 "Genetics",      "26MY020",   "2026-09-01", Decimal("845.75"),  2,  "TAB",   ""),
    ("ROMEGA SYP 1S",                  "Genetics",      "26RO5220",  "2026-07-01", Decimal("1044.49"), 1,  "SYP",   ""),
    ("SENGO TAB 30S",                  "Genetics",      "26MY021",   "2026-09-01", Decimal("0.00"),    5,  "TAB",   ""),

    # ── 18 / Pharmedic Pvt Ltd ────────────────────────────────────────────────
    ("ONSET TAB 8MG 10S",              "Pharmedic",     "615",       "2023-08-01", Decimal("420.75"),  3,  "TAB",   "8MG"),

    # ── 66 / Bosch Pharma ────────────────────────────────────────────────────
    ("AMKAY INJ 100MG 1S",             "Bosch",         "M72006",    "2026-01-01", Decimal("1170.45"), 1,  "INJ",   "100MG"),
    ("BISTEE TAB 10MG 20S",            "Bosch",         "7611",      "2028-01-01", Decimal("310.00"),  2,  "TAB",   "10MG"),
    ("BISTEE TAB 20MG 20S",            "Bosch",         "PX27015",   "2026-08-01", Decimal("448.71"),  5,  "TAB",   "20MG"),
    ("CALMAX TAB 625MG 6S",            "Bosch",         "C270160",   "2029-01-01", Decimal("197.93"),  10, "TAB",   "625MG"),
    ("CALMAX TAB 500MG 12S",           "Bosch",         "C270850",   "2029-01-01", Decimal("238.00"),  3,  "TAB",   "500MG"),
    ("CEFRINEX CAPS 500MG 12S",        "Bosch",         "R260097",   "2026-01-01", Decimal("442.00"),  5,  "CAP",   "500MG"),
    ("CEFRINEX SYRUP 250MG 90ML 1S",   "Bosch",         "R260109",   "2026-01-01", Decimal("340.00"),  1,  "SYP",   "250MG/90ML"),
    ("CHLOR 100MG/5ML INJECTION 5S",   "Bosch",         "R260109",   "2026-07-01", Decimal("5355.00"), 1,  "INJ",   "100MG/5ML"),
    ("ZECOT SYP 200MG 15ML 1S",        "Bosch",         "2S27003H",  "2028-01-01", Decimal("254.76"),  1,  "SYP",   "200MG/15ML"),
    ("ZECOT SYP 200MG 30ML 1S",        "Bosch",         "D260066",   "2026-11-01", Decimal("363.17"),  10, "SYP",   "200MG/30ML"),
]


class Command(BaseCommand):
    help = "Load ASIF Trading Corporation invoice 0480064 — Page 1 (21 products)"

    def add_arguments(self, parser):
        parser.add_argument(
            "--email",
            required=True,
            help="Email of the pharmacy business owner",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview what will be created without saving anything",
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

        email   = options["email"]
        dry_run = options["dry_run"]

        # ── Owner ─────────────────────────────────────────────────────────────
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
            # ── Branch ────────────────────────────────────────────────────────
            branch = shop_branch(business)
            if not branch:
                raise CommandError("No branch found for this business.")

            # ── Supplier ──────────────────────────────────────────────────────
            supplier, created = Supplier.objects.get_or_create(
                business=business,
                name=SUPPLIER["name"],
                defaults={k: v for k, v in SUPPLIER.items() if k != "name"},
            )
            if not created:
                for field in (
                    "phone", "email", "address", "city", "tax_number",
                    "license_no", "company_code", "website",
                    "salesman_name", "salesman_phone", "notes",
                ):
                    setattr(supplier, field, SUPPLIER[field])
                supplier.save()
            self.stdout.write(
                f"  Supplier : {supplier.name} ({'created' if created else 'updated'})"
            )

            # ── Catalog ───────────────────────────────────────────────────────
            category, _ = Category.objects.get_or_create(
                business=business, name="Pharmaceuticals"
            )
            unit = (
                Unit.objects.filter(business=business, short_code__iexact="pcs").first()
                or Unit.objects.filter(business=business).first()
            )
            if not unit:
                unit = Unit.objects.create(
                    business=business, name="Pieces", short_code="pcs"
                )

            # ── Purchase Order ────────────────────────────────────────────────
            po, po_created = PurchaseOrder.objects.get_or_create(
                business=business,
                number=PO_NUMBER,
                defaults={
                    "supplier":      supplier,
                    "branch":        branch,
                    "status":        PurchaseOrder.Status.ORDERED,
                    "notes": (
                        f"ASIF Trading Corporation Invoice 0480064 | "
                        f"Sale Order: 0337051 | DSS ID: 0013031 | "
                        f"Customer: Dr Niaz Ahmad Pharmacy (Mandi) #1114 | "
                        f"Date: {INVOICE_DATE} | Booking Man: Abdullah 03039750652 | "
                        f"Delivery Man: Naeem Ahmad 0306-7654598"
                    ),
                    "expected_date": INVOICE_DATE,
                    "created_by":    owner,
                },
            )
            self.stdout.write(
                f"  PO       : {PO_NUMBER} ({'created' if po_created else 'already exists'})"
            )

            # ── Goods Receipt ─────────────────────────────────────────────────
            gr, gr_created = GoodsReceipt.objects.get_or_create(
                business=business,
                number=GR_NUMBER,
                defaults={
                    "supplier":       supplier,
                    "branch":         branch,
                    "purchase_order": po,
                    "status":         GoodsReceipt.Status.POSTED,
                    "notes":          "Auto-imported from ASIF Trading Corp invoice 0480064",
                    "posted_at":      datetime.datetime(2026, 11, 24, 15, 26, 0,
                                                        tzinfo=datetime.timezone.utc),
                    "created_by":     owner,
                },
            )
            self.stdout.write(
                f"  GR       : {GR_NUMBER} ({'created' if gr_created else 'already exists'})"
            )

            # ── Products ──────────────────────────────────────────────────────
            seen_skus:  dict[str, int] = {}
            added      = 0
            skipped    = 0
            total_cost = Decimal("0")

            for (name, manufacturer, batch_no, expiry_str, tp_rate,
                 qty, dosage_form, strength) in MEDICINES:

                # Per-manufacturer brand
                brand, _ = Brand.objects.get_or_create(
                    business=business, name=manufacturer
                )

                # Build SKU
                base_sku = name.upper().replace(" ", "-")[:30]
                seen_skus[base_sku] = seen_skus.get(base_sku, 0) + 1
                sku = (
                    base_sku
                    if seen_skus[base_sku] == 1
                    else f"{base_sku}-{seen_skus[base_sku]}"
                )

                # Skip if already in inventory
                if Product.objects.filter(business=business, sku=sku).exists():
                    self.stdout.write(
                        self.style.WARNING(f"  SKIP (exists): {name} [{sku}]")
                    )
                    skipped += 1
                    continue

                # Handle missing/zero rate (stock-bonus free items)
                rate = tp_rate if tp_rate else Decimal("0.00")
                selling_price = (
                    (rate * Decimal("1.15")).quantize(Decimal("0.01"))
                    if rate > 0
                    else Decimal("0.00")
                )
                expiry_date = datetime.date.fromisoformat(expiry_str)

                product = Product.objects.create(
                    business=business,
                    name=name,
                    sku=sku,
                    description=(
                        f"Batch: {batch_no} | Mfr: {manufacturer} | "
                        f"ASIF Trading Corp Invoice 0480064"
                    ),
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

                PurchaseOrderLine.objects.create(
                    order=po,
                    variant=variant,
                    quantity=Decimal(qty),
                    received_qty=Decimal(qty),
                    unit_cost=rate,
                )

                GoodsReceiptLine.objects.create(
                    receipt=gr,
                    variant=variant,
                    quantity=Decimal(qty),
                    unit_cost=rate,
                )

                apply_movement(
                    variant=variant,
                    branch=branch,
                    movement_type=MovementType.PURCHASE,
                    quantity=Decimal(qty),
                    user=owner,
                    reason="ASIF Trading Corp Invoice 0480064",
                    reference_type="goods_receipt",
                    reference_id=gr.id,
                    idempotency_key=f"atc0480064:{variant.id}",
                )

                self.stdout.write(
                    f"  {'[dry] ' if dry_run else ''}+ {name} | "
                    f"[{manufacturer}] SKU: {sku} | Batch: {batch_no} | "
                    f"Exp: {expiry_str} | Rs {rate} × {qty} = {line_total}"
                )
                added += 1

            # ── Supplier payable ──────────────────────────────────────────────
            if added > 0 and not dry_run and gr_created:
                SupplierPayable.objects.get_or_create(
                    business=business,
                    goods_receipt=gr,
                    defaults={
                        "supplier":    supplier,
                        "amount":      total_cost,
                        "paid_amount": Decimal("0"),
                        "status":      SupplierPayable.Status.OPEN,
                    },
                )
                po.status = PurchaseOrder.Status.RECEIVED
                po.save(update_fields=["status"])

            if dry_run:
                transaction.set_rollback(True)
                self.stdout.write(self.style.WARNING(
                    f"\nDRY RUN complete."
                    f"\n  Would add  : {added} products"
                    f"\n  Would skip : {skipped} duplicates"
                ))
            else:
                self.stdout.write(self.style.SUCCESS(
                    f"\n✓ ASIF Trading Corp invoice loaded!"
                    f"\n  Added    : {added} products"
                    f"\n  Skipped  : {skipped} duplicates"
                    f"\n  TP total : Rs {total_cost:,.2f}"
                    f"\n  PO       : {PO_NUMBER}"
                    f"\n  GR       : {GR_NUMBER}"
                    f"\n\nPage 2 products can be added via load_asif_trading_p2 when available."
                ))
