"""
Management command to load Shakeel Enterprises voucher 907514
(Voucher Date: 16/11/2026, Page 1 of 1).

Usage:
    python manage.py load_shakeel_enterprises --email owner@example.com
    python manage.py load_shakeel_enterprises --email owner@example.com --dry-run

Supplier   : Shakeel Enterprises, 37-Y Tariq Bin Ziad Colony Sahiwal
Lic No     : 02-367-0154-013707D
NTN        : 2959232-1
Phone      : 040-4404217 / 4404317
WhatsApp   : 0327-7444643
Salesman   : Azeem Khan
Voucher #  : 907514  |  Summary #: 40238
Voucher Date : 16/11/2026 (Monday)
Customer   : AL-SHIFA MEDICAL STORE, MA (Customer #4224)
             Mandi Ahmed Abad, Depalpur, Mandi Ahmadbad (DP)
             Lic: 02-355-0029-90353M (5/25/2027)
             GST#: B572196-3  NTN: B572196-3  CNIC: 35301-3599355-5

Net Amount : Rs 20,250.00
15 items / 16 batches

cost_price  = Rate column
selling_price = cost_price x 1.15
"""
import datetime
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model

User = get_user_model()

PO_NUMBER = "PO-SE-907514"
GR_NUMBER = "GR-SE-907514"

SUPPLIER = {
    "name":           "Shakeel Enterprises",
    "phone":          "040-4404217 / 4404317",
    "email":          "",
    "address":        "37-Y, Tariq Bin Ziad Colony, Sahiwal",
    "city":           "Sahiwal",
    "tax_number":     "2959232-1",
    "license_no":     "02-367-0154-013707D",
    "company_code":   "907514",
    "website":        "clicknet.biz",
    "salesman_name":  "Azeem Khan",
    "salesman_phone": "0327-7444643",
    "notes": (
        "Pharmaceutical Distributor Sahiwal. "
        "Bank AlFalah: 00771010453515. "
        "HBL: 16517913627455. "
        "Contact: 0321-6911719, 0345-7444643, 0303-4319511. "
        "Prepared by: Zoha. Printed by: Sadir."
    ),
}

INVOICE_DATE = datetime.date(2026, 11, 16)
POSTED_AT    = datetime.datetime(2026, 11, 16, 12, 0, 0, tzinfo=datetime.timezone.utc)
NET_PAYABLE  = Decimal("20250.00")

# ── Products ──────────────────────────────────────────────────────────────────
# (name, manufacturer, batch_no, expiry_str, rate, qty, dosage_form, strength)
# expiry_str: first day of expiry month (Mon-YY from invoice)
# Disc 1 / Disc 2 noted in description where applicable
MEDICINES = [
    # Augmentin / GSK
    ("AUGMENTIN SUSP 156.25MG/1 90ML",   "GSK",         "9V5X",  "2028-06-01", Decimal("322.69"),  2,  "SUSP",  "156.25MG"),
    ("CHEWCAL TABLET CHEWABLE 30S",       "GSK",         "5V2L",  "2026-04-01", Decimal("267.49"),  4,  "TAB",   "500MG"),

    # Betnovate / GSK
    ("BETNOVATE LOTION 60ML",             "GSK",         "AR6G",  "2028-07-01", Decimal("305.92"),  4,  "LOTION","0.1%"),
    ("BETNOVATE-N CREAM 20GM",            "GSK",         "9J5N",  "2028-06-01", Decimal("153.53"),  12, "CREAM", ""),
    ("BETNOVATE-N CREAM 20GM 2",          "GSK",         "9R6X",  "2028-06-01", Decimal("153.53"),  12, "CREAM", ""),
    ("BETNOVATE-N LOTION 60ML",           "GSK",         "C37Y",  "2028-08-01", Decimal("374.20"),  4,  "LOTION",""),

    # Calpol / GSK
    ("CALPOL 6 PLUS SUSPENSION 90ML",     "GSK",         "9N2D",  "2029-06-01", Decimal("101.48"),  10, "SUSP",  "6+"),
    ("CALPOL PAED SUSPENSION 1 100ML",    "GSK",         "9C3T",  "2028-06-01", Decimal("93.77"),   22, "SUSP",  "120MG/5ML"),
    ("CALPOL TABLETS 200S",               "GSK",         "5D5G",  "2031-03-01", Decimal("617.96"),  2,  "TAB",   "500MG"),

    # Clobevate / GSK
    ("CLOBEVATE CREAM 20GM",              "GSK",         "CA7A",  "2028-08-01", Decimal("185.05"),  12, "CREAM", "0.05%"),
    ("CLOBEVATE OINTMENT 20GM",           "GSK",         "8R7X",  "2028-06-01", Decimal("179.72"),  12, "OINT",  "0.05%"),

    # Dermovate / GSK
    ("DERMOVATE CREAM 20GM",              "GSK",         "7P2V",  "2028-05-01", Decimal("169.20"),  12, "CREAM", "0.05%"),
    ("DERMOVATE OINTMENT 20GM",           "GSK",         "857G",  "2028-05-01", Decimal("104.50"),  6,  "OINT",  "0.05%"),
    ("DERMOVATE-NN OINTMENT 20GM",        "GSK",         "4P5V",  "2026-03-01", Decimal("150.99"),  10, "OINT",  ""),

    # Ventolin / GSK
    ("VENTOLIN EVOHALER 100MCG 1S",       "GSK",         "Y55R",  "2027-12-01", Decimal("334.58"),  1,  "INH",   "100MCG"),
    ("VENTOLIN RESP SOLUTION 2C 20ML",    "GSK",         "C37V",  "2028-08-01", Decimal("61.45"),   10, "SOLN",  "2%"),
]


class Command(BaseCommand):
    help = "Load Shakeel Enterprises voucher 907514 — 16 products (all GSK)"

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
                        f"Shakeel Enterprises Voucher 907514 | Summary: 40238 | "
                        f"Customer: AL-SHIFA MEDICAL STORE #4224 | "
                        f"Mandi Ahmed Abad, Depalpur | "
                        f"Date: {INVOICE_DATE} | Salesman: Azeem Khan | "
                        f"Net Payable: Rs {NET_PAYABLE:,.2f} | 15 items / 16 batches"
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
                    "notes":          "Auto-imported from Shakeel Enterprises voucher 907514",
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
                        f"Shakeel Enterprises Voucher 907514"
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
                    reason="Shakeel Enterprises Voucher 907514",
                    reference_type="goods_receipt",
                    reference_id=gr.id,
                    idempotency_key=f"se907514:{variant.id}",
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
                    f"\n✓ Shakeel Enterprises voucher loaded!"
                    f"\n  Added    : {added} products"
                    f"\n  Skipped  : {skipped} duplicates"
                    f"\n  TP total : Rs {total_cost:,.2f}"
                    f"\n  Payable  : Rs {NET_PAYABLE:,.2f} (invoice net)"
                    f"\n  PO       : {PO_NUMBER}"
                    f"\n  GR       : {GR_NUMBER}"
                ))
