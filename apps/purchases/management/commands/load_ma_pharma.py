"""
Management command to load M.A PHARMA invoice 51459
(Invoice Date: 16/11/2026, Page 1 of 1).

Usage:
    python manage.py load_ma_pharma --email owner@example.com
    python manage.py load_ma_pharma --email owner@example.com --dry-run

Supplier   : M.A PHARMA
             House #82, Azhar Residences G.T Road Okara
Lic No     : 02-355-0028-026209D
NTN        : 3322830-2
Phone      : 044-2709724
Email      : ms_pharma99@yahoo.com
WhatsApp   : 0300-0703031
Salesman   : I. Shahzad  0301-8264107
Invoice #  : 51459  |  Summary #: 1291
Invoice Date : 16/11/2026 (Monday)
Customer   : AL SHIFA M/S, Main Bazar Mandi Ahmad, Basirpur
             Territory: Mandi Ahmad Abad
             Lic: 02-355-0029 (25-May-27)
             NTN: 3530135993555  CNIC: 35301-5659892-9
             Cust Name: ASHFAQ AHMAD (NIAZ AHMAD)

10 items / 10 batches
Net Amount : Rs 8,728.00
Gross      : 8684.38  |  Advance Tax 236H: 43.42 (0.50%)

cost_price  = Rate column
selling_price = cost_price x 1.15
"""
import datetime
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model

User = get_user_model()

PO_NUMBER = "PO-MAP-51459"
GR_NUMBER = "GR-MAP-51459"

SUPPLIER = {
    "name":           "M.A Pharma",
    "phone":          "044-2709724",
    "email":          "ms_pharma99@yahoo.com",
    "address":        "House #82, Azhar Residences G.T Road Okara",
    "city":           "Okara",
    "tax_number":     "3322830-2",
    "license_no":     "02-355-0028-026209D",
    "company_code":   "51459",
    "website":        "clicknet.biz",
    "salesman_name":  "I. Shahzad",
    "salesman_phone": "0301-8264107",
    "notes": (
        "Pharmaceutical Distributor Okara. "
        "WhatsApp: 0300-0703031. "
        "Authorized agent: Shabbir Ahmad. "
        "Prepared by: Mohsin. Printed by: Mussaddiq."
    ),
}

INVOICE_DATE = datetime.date(2026, 11, 16)
POSTED_AT    = datetime.datetime(2026, 11, 15, 0, 0, 0, tzinfo=datetime.timezone.utc)
NET_PAYABLE  = Decimal("8728.00")

# ── Products ──────────────────────────────────────────────────────────────────
# (name, manufacturer, batch_no, expiry_str, rate, qty, dosage_form, strength)
# All products appear to be from various manufacturers distributed by M.A Pharma
MEDICINES = [
    ("ALDACTONE 100MG TAB",        "Pfizer",    "JUH015", "2031-07-01", Decimal("225.12"),  3,  "TAB",  "100MG"),
    ("BYSCARD 2.5MGTAB 30S PAC",   "Bosch",     "HFH003", "2028-05-01", Decimal("459.00"),  1,  "TAB",  "2.5MG"),
    ("BYSCARD 5MGTAB 30S PACK",    "Bosch",     "KSH005", "2028-07-01", Decimal("755.66"),  2,  "TAB",  "5MG"),
    ("DECADRON 4MG/ML 5ML INJ",    "MSD",       "ACH010", "2028-10-01", Decimal("110.22"),  6,  "INJ",  "4MG/ML"),
    ("GRAVINATE 50MG TAB",         "Various",   "APH109", "2031-08-01", Decimal("297.50"),  2,  "TAB",  "50MG"),
    ("METODINE DF SUSP 90ML",      "Various",   "FLH017", "2028-06-01", Decimal("127.50"),  12, "SUSP", "90ML"),
    ("NUBEROL FORTE TAB",          "Various",   "DH0446", "2029-08-01", Decimal("170.00"),  3,  "TAB",  "FORTE"),
    ("SPIROMIDE 20MG TAB",         "Various",   "EHH020", "2029-07-01", Decimal("255.00"),  3,  "TAB",  "20MG"),
    ("SPIROMIDE 40MG TAB",         "Various",   "EGH013", "2028-06-01", Decimal("459.00"),  3,  "TAB",  "40MG"),
    ("SUSTAC 6.4MG TAB",           "Various",   "EMH035", "2029-03-01", Decimal("300.19"),  2,  "TAB",  "6.4MG"),
]


class Command(BaseCommand):
    help = "Load M.A Pharma invoice 51459 — 10 products"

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
                        f"M.A Pharma Invoice 51459 | Summary: 1291 | "
                        f"Customer: AL SHIFA M/S #62626 Mandi Ahmad Abad | "
                        f"Date: {INVOICE_DATE} | Salesman: I.Shahzad 0301-8264107 | "
                        f"Net Payable: Rs {NET_PAYABLE:,.2f} | 10 items / 10 batches."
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
                    "notes":          "Auto-imported from M.A Pharma invoice 51459",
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
                        f"M.A Pharma Invoice 51459"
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
                    reason="M.A Pharma Invoice 51459",
                    reference_type="goods_receipt",
                    reference_id=gr.id,
                    idempotency_key=f"map51459:{variant.id}",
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
                        "amount":      NET_PAYABLE,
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
                    f"\n✓ M.A Pharma invoice loaded!"
                    f"\n  Added    : {added} products"
                    f"\n  Skipped  : {skipped} duplicates"
                    f"\n  TP total : Rs {total_cost:,.2f}"
                    f"\n  Payable  : Rs {NET_PAYABLE:,.2f} (invoice net)"
                    f"\n  PO       : {PO_NUMBER}"
                    f"\n  GR       : {GR_NUMBER}"
                ))
