"""
Management command to load Life Line Distributor invoice SOB-0082291
(Sale Invoice, Date: 23/11/2026, Page 51 of 80).

Usage:
    python manage.py load_lifeline_distributor --email owner@example.com
    python manage.py load_lifeline_distributor --email owner@example.com --dry-run

Supplier   : Life Line Distributor
             House No 12 Faisal Colony 1 Faisalabad Road Okara
OFF        : 044-2717128
Invoice #  : SOB-0082291
Date       : 23/11/2026
Salesman   : Rohan  |  Cell: 03144134575
Booker     : Bilal  |  Summary #: SOB-0002178
Customer   : AL SHIFA MEDICAL STORE
             Main Bazar Mandi Ahmad Abad
             NIC: 35301-3599355-5  |  Rttn#: 35301-3599355
             Licence: 0029-09944M  Expiry: 25/05/2027

9 items total — grouped by manufacturer.
Net Amount : Rs 8,324.00  (after Cr.Note -1.00)
Gross      : 7936.49  |  Disc2: 348.60  |  A/Tax 236H: 40.00 (0.50%)

cost_price  = Rate column
selling_price = cost_price x 1.15
"""
import datetime
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model

User = get_user_model()

PO_NUMBER = "PO-LLD-SOB0082291"
GR_NUMBER = "GR-LLD-SOB0082291"

SUPPLIER = {
    "name":           "Life Line Distributor",
    "phone":          "044-2717128",
    "email":          "",
    "address":        "House No 12 Faisal Colony 1 Faisalabad Road Okara",
    "city":           "Okara",
    "tax_number":     "",
    "license_no":     "26-05-1635",
    "company_code":   "SOB-0082291",
    "website":        "",
    "salesman_name":  "Rohan",
    "salesman_phone": "03144134575",
    "notes": (
        "Pharmaceutical Distributor Okara. "
        "Booker: Bilal. Summary#: SOB-0002178. "
        "Software: AlFarooq Softinn Systems Multan 0301-7436611."
    ),
}

INVOICE_DATE = datetime.date(2026, 11, 23)
POSTED_AT    = datetime.datetime(2026, 11, 23, 3, 27, 33, tzinfo=datetime.timezone.utc)
NET_PAYABLE  = Decimal("8324.00")

# ── Products ──────────────────────────────────────────────────────────────────
# (name, manufacturer, batch_no, expiry_str, rate, qty, dosage_form, strength)
MEDICINES = [

    # ── Helix Pharma Pvt Ltd ──────────────────────────────────────────────────
    ("DANZEN DS",               "Helix Pharma",   "5495",   "2028-08-01", Decimal("408.00"),  4,  "TAB",   "DS"),
    ("OFLOCIN EYE DROPS",       "Helix Pharma",   "5409",   "2028-06-01", Decimal("120.70"),  1,  "DROP",  "5ML"),
    ("HYLO EYE DROPS",          "Helix Pharma",   "5404",   "2028-06-01", Decimal("374.00"),  2,  "DROP",  "5ML"),
    ("OFLOCIN D EYE DROPS",     "Helix Pharma",   "5220",   "2028-05-01", Decimal("148.75"),  1,  "DROP",  "5ML"),
    ("DANZ N FORTE TAB 20MG",   "Helix Pharma",   "5450",   "2030-07-01", Decimal("396.19"),  4,  "TAB",   "20MG"),

    # ── Raazee Therapeutics (Pvt) Ltd ─────────────────────────────────────────
    ("CESTONIL PLUS SYP",       "Raazee",         "061516", "2028-08-01", Decimal("257.13"),  6,  "SYP",   "120ML"),

    # ── Ethical Laboratories (Pvt) Ltd ───────────────────────────────────────
    ("PREDNISOLON 5MG TAB",     "Ethical Labs",   "PST586", "2031-09-01", Decimal("115.70"),  5,  "TAB",   "5MG"),

    # ── Schazoo Pharma Labs ───────────────────────────────────────────────────
    ("RHINOSONE-P NASAL SPRAY", "Schazoo",        "RPD486", "2028-08-01", Decimal("199.75"),  6,  "SPRAY", "15ML"),
    ("TOBRA EYE DROPS",         "Schazoo",        "TBD400", "2028-03-01", Decimal("191.25"),  2,  "DROP",  "5ML"),
]


class Command(BaseCommand):
    help = "Load Life Line Distributor invoice SOB-0082291 — 9 products"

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
                        f"Life Line Distributor Invoice SOB-0082291 | "
                        f"Summary: SOB-0002178 | "
                        f"Customer: AL SHIFA MEDICAL STORE, Mandi Ahmad Abad | "
                        f"Date: {INVOICE_DATE} | Salesman: Rohan 03144134575 | "
                        f"Booker: Bilal | Net Payable: Rs {NET_PAYABLE:,.2f} | "
                        f"Page 51 of 80."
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
                    "notes":          "Auto-imported from Life Line Distributor invoice SOB-0082291",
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
                        f"Life Line Distributor Invoice SOB-0082291"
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
                    reason="Life Line Distributor Invoice SOB-0082291",
                    reference_type="goods_receipt",
                    reference_id=gr.id,
                    idempotency_key=f"lldSOB0082291:{variant.id}",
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
                    f"\n✓ Life Line Distributor invoice loaded!"
                    f"\n  Added    : {added} products"
                    f"\n  Skipped  : {skipped} duplicates"
                    f"\n  TP total : Rs {total_cost:,.2f}"
                    f"\n  Payable  : Rs {NET_PAYABLE:,.2f} (invoice net)"
                    f"\n  PO       : {PO_NUMBER}"
                    f"\n  GR       : {GR_NUMBER}"
                ))
