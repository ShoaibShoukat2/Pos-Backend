"""
Management command to load Baloch Enterprises - Okara invoice 0017126
(Sale Invoice, Date: 02/12/2026, Page 1 of 2).

Usage:
    python manage.py load_baloch_enterprises --email owner@example.com
    python manage.py load_baloch_enterprises --email owner@example.com --dry-run

Supplier   : Baloch Enterprises - Okara
             AL-HAREEM GARDEN PLOT#10198, 10199 CHAK NUMBER 55/2-L G.T ROAD OKARA
STN        : 0407999957473
NTNE       : 210308-5
Phone      : 0321 6954951
Email      : OKARA@BALOCHENTERPRISES.COM
Invoice #  : 0017126  |  Sale Order: 0011752  |  DSS ID: 0000720
Invoice Date : 02/12/2026  |  Due Date: 02/12/2026
Booking Man  : Arslan Ahmed
Delivery Man : Safdar / 0304-6051881
Customer   : DR NIAZ AHMED / 872, Mandi Ahmadabad
             AL-SHIFA MS MAIN BAZAR MANDI AHMAD ABAD
             License: 115691P  Expiry: 31/12/2029
             NTN: B572196-3  CNIC: 35301-3599355-5
User       : Sidra

Page 1 has 13 products across 4 manufacturer groups.
Page 2 products to be loaded via load_baloch_enterprises_p2 when available.

cost_price  = Rate column
selling_price = cost_price x 1.15
"""
import datetime
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model

User = get_user_model()

PO_NUMBER = "PO-BE-0017126"
GR_NUMBER = "GR-BE-0017126"

SUPPLIER = {
    "name":           "Baloch Enterprises Okara",
    "phone":          "0321-6954951",
    "email":          "okara@balochenterprises.com",
    "address":        "AL-HAREEM GARDEN PLOT#10198-10199, Chak 55/2-L G.T Road Okara",
    "city":           "Okara",
    "tax_number":     "0407999957473",
    "license_no":     "NTNE210308-5",
    "company_code":   "0017126",
    "website":        "www.4MTechnologies.com",
    "salesman_name":  "Arslan Ahmed",
    "salesman_phone": "0304-6051881",
    "notes": (
        "Pharmaceutical Distributor Okara. "
        "STN: 0407999957473. NTNE: 210308-5. "
        "Delivery Man: Safdar 0304-6051881. "
        "Software by 4M Technologies (03111148483)."
    ),
}

INVOICE_DATE = datetime.date(2026, 12, 2)
POSTED_AT    = datetime.datetime(2026, 12, 2, 9, 38, 0, tzinfo=datetime.timezone.utc)

# ── Products Page 1 ───────────────────────────────────────────────────────────
# (name, manufacturer, batch_no, expiry_str, rate, qty, dosage_form, strength)
MEDICINES = [

    # ── 001 / Hoechst Pakistan ────────────────────────────────────────────────
    ("AVIL 25 TABLET 3X10S",          "Hoechst",      "AN046",  "2029-01-01", Decimal("76.50"),   2,  "TAB",   "25MG"),
    ("COPLAVIX TAB 75+75MG 10S",      "Hoechst",      "HA0001", "2027-12-01", Decimal("455.16"),  2,  "TAB",   "75+75MG"),
    ("ENTEROGERMINA SYP 2B 20S",      "Hoechst",      "G1134",  "2028-03-01", Decimal("1665.07"), 1,  "SYP",   "2B"),
    ("LASIX 20MG TAB 2X50S",          "Hoechst",      "AN005",  "2029-06-01", Decimal("224.83"),  2,  "TAB",   "20MG"),
    ("MUSCORIL CAP 4MG 20S",          "Hoechst",      "AN011",  "2029-05-01", Decimal("1178.10"), 1,  "CAP",   "4MG"),
    ("NEODIPAR 500MG TAB 5X10S",      "Hoechst",      "AN070",  "2029-08-01", Decimal("164.97"),  1,  "TAB",   "500MG"),
    ("NO-SPA TAB 40MG 1X20S",         "Hoechst",      "AN015",  "2027-07-01", Decimal("229.50"),  1,  "TAB",   "40MG"),

    # ── 002 / Reckitt & Benkisar ──────────────────────────────────────────────
    ("DISPRIN 100 NEW 100S",          "Reckitt",      "AAJ77",  "2029-09-01", Decimal("284.01"),  3,  "TAB",   "100MG"),

    # ── 004 / Remington Pharmaceuticals ──────────────────────────────────────
    ("METHACHLOR EYE DROP 5ML",       "Remington",    "M4263",  "2028-09-01", Decimal("86.70"),   15, "DROP",  "5ML"),
    ("METHACHLOR EYE DROP 5ML BONUS", "Remington",    "M4263",  "2028-09-01", Decimal("0.00"),    3,  "DROP",  "5ML"),

    # ── 038 / Tabros Pharma ───────────────────────────────────────────────────
    ("CO-VALTEC TAB 80+12.5MG 28S",   "Tabros",       "328",    "2028-07-01", Decimal("523.60"),  1,  "TAB",   "80+12.5MG"),
    ("CUTIBET-G OINT 15GM",           "Tabros",       "053",    "2028-03-01", Decimal("117.30"),  2,  "OINT",  "15GM"),
    ("CUTIBET-G CREAM 15GM",          "Tabros",       "158",    "2028-01-01", Decimal("123.25"),  4,  "CREAM", "15GM"),
]


class Command(BaseCommand):
    help = "Load Baloch Enterprises invoice 0017126 — Page 1 (13 products)"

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
                        f"Baloch Enterprises Invoice 0017126 | "
                        f"Sale Order: 0011752 | DSS ID: 0000720 | "
                        f"Customer: DR NIAZ AHMED #872 Mandi Ahmadabad | "
                        f"Date: {INVOICE_DATE} | "
                        f"Booking Man: Arslan Ahmed | "
                        f"Delivery Man: Safdar 0304-6051881 | "
                        f"Page 1 of 2 loaded."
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
                    "notes":          "Auto-imported from Baloch Enterprises invoice 0017126 (Page 1 of 2)",
                    "posted_at":      POSTED_AT,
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

            for (name, manufacturer, batch_no, expiry_str,
                 tp_rate, qty, dosage_form, strength) in MEDICINES:

                brand, _ = Brand.objects.get_or_create(
                    business=business, name=manufacturer
                )

                base_sku = name.upper().replace(" ", "-")[:30]
                seen_skus[base_sku] = seen_skus.get(base_sku, 0) + 1
                sku = (
                    base_sku
                    if seen_skus[base_sku] == 1
                    else f"{base_sku}-{seen_skus[base_sku]}"
                )

                if Product.objects.filter(business=business, sku=sku).exists():
                    self.stdout.write(
                        self.style.WARNING(f"  SKIP (exists): {name} [{sku}]")
                    )
                    skipped += 1
                    continue

                selling_price = (
                    (tp_rate * Decimal("1.15")).quantize(Decimal("0.01"))
                    if tp_rate > 0
                    else Decimal("0.00")
                )
                expiry_date = datetime.date.fromisoformat(expiry_str)

                product = Product.objects.create(
                    business=business,
                    name=name,
                    sku=sku,
                    description=(
                        f"Batch: {batch_no} | Mfr: {manufacturer} | "
                        f"Baloch Enterprises Invoice 0017126"
                    ),
                    brand=brand,
                    category=category,
                    unit=unit,
                    cost_price=tp_rate,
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
                    cost_price=tp_rate,
                    selling_price=selling_price,
                    is_default=True,
                    pack_quantity=Decimal("0"),
                    pack_price=Decimal("0"),
                    pack_barcode="",
                )

                line_total  = tp_rate * qty
                total_cost += line_total

                PurchaseOrderLine.objects.create(
                    order=po,
                    variant=variant,
                    quantity=Decimal(qty),
                    received_qty=Decimal(qty),
                    unit_cost=tp_rate,
                )

                GoodsReceiptLine.objects.create(
                    receipt=gr,
                    variant=variant,
                    quantity=Decimal(qty),
                    unit_cost=tp_rate,
                )

                apply_movement(
                    variant=variant,
                    branch=branch,
                    movement_type=MovementType.PURCHASE,
                    quantity=Decimal(qty),
                    user=owner,
                    reason="Baloch Enterprises Invoice 0017126 – Page 1",
                    reference_type="goods_receipt",
                    reference_id=gr.id,
                    idempotency_key=f"be0017126p1:{variant.id}",
                )

                self.stdout.write(
                    f"  {'[dry] ' if dry_run else ''}+ {name} | "
                    f"[{manufacturer}] SKU: {sku} | Batch: {batch_no} | "
                    f"Exp: {expiry_str} | Rs {tp_rate} × {qty} = {line_total}"
                )
                added += 1

            # ── Payable ───────────────────────────────────────────────────────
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
                    f"\n✓ Baloch Enterprises Page 1 loaded!"
                    f"\n  Added    : {added} products"
                    f"\n  Skipped  : {skipped} duplicates"
                    f"\n  TP total : Rs {total_cost:,.2f}"
                    f"\n  PO       : {PO_NUMBER}"
                    f"\n  GR       : {GR_NUMBER}"
                    f"\n\nPage 2 can be loaded via load_baloch_enterprises_p2 when available."
                ))
