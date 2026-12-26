"""
Management command to load Estimated Bill invoice 28952-SL
(Date: 23/11/2026, 12 items, Total: Rs 6,730).

Usage:
    python manage.py load_estimated_bill_28952 --email owner@example.com
    python manage.py load_estimated_bill_28952 --email owner@example.com --dry-run

Supplier   : Unknown (Estimated Bill — no supplier name on invoice)
Invoice #  : 28952-SL
Date       : 23/11/2026
Customer   : AL-SHIFA MEDICAL STORE, Mandi Ahmed Abad
Total      : Rs 6,730.00  (12 items, Disc: 0)

Manufacturer names taken from product descriptions in brackets.
cost_price  = Rate column
selling_price = cost_price x 1.15
"""
import datetime
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model

User = get_user_model()

PO_NUMBER = "PO-EB-28952SL"
GR_NUMBER = "GR-EB-28952SL"

SUPPLIER = {
    "name":           "Unknown Supplier (Est Bill 28952-SL)",
    "phone":          "",
    "email":          "",
    "address":        "Mandi Ahmed Abad",
    "city":           "Mandi Ahmed Abad",
    "tax_number":     "",
    "license_no":     "",
    "company_code":   "28952-SL",
    "website":        "",
    "salesman_name":  "",
    "salesman_phone": "",
    "notes":          "Estimated Bill only — no formal invoice details available.",
}

INVOICE_DATE = datetime.date(2026, 11, 23)
POSTED_AT    = datetime.datetime(2026, 11, 23, 12, 0, 0, tzinfo=datetime.timezone.utc)
NET_PAYABLE  = Decimal("6730.00")

# (name, manufacturer, batch_no, expiry_str, rate, qty, dosage_form, strength)
MEDICINES = [
    ("SIPRIT A 100ML",              "Various",  "", "2028-01-01", Decimal("60.00"),  20, "SOLN",   "100ML"),
    ("KAOLIN POLESTA POULTICE 50GM","NBS",      "", "2028-01-01", Decimal("60.00"),  8,  "POULTICE","50GM"),
    ("PYIDINE CORTEX 7.5GM 50ML",   "Cortex",   "", "2028-01-01", Decimal("80.00"),  10, "SOLN",   "7.5GM"),
    ("VIKKAS BALM HERBAL",          "Vikkas",   "", "2028-01-01", Decimal("60.00"),  12, "BALM",   "1PCS"),
    ("VESELINE 50GM",               "Various",  "", "2028-01-01", Decimal("50.00"),  12, "GEL",    "50GM"),
    ("VESELINE 100GM",              "Various",  "", "2028-01-01", Decimal("75.00"),  12, "GEL",    "100GM"),
    ("FAMSURE FAMOTADINE TAB 40MG", "Sunshine", "", "2028-01-01", Decimal("22.00"),  20, "TAB",    "40MG"),
    ("RUBALAMIN MECOBALAMIN INJ",   "Rukha",    "", "2028-01-01", Decimal("85.00"),  5,  "INJ",    ""),
    ("KK BLISTER",                  "ISIS",     "", "2028-01-01", Decimal("125.00"), 2,  "BLISTER",""),
    ("INSTAZIN CETIRIZINE TAB 10MG","Friends",  "", "2028-01-01", Decimal("95.00"),  2,  "TAB",    "10MG"),
    ("DIARROBAN POWDER 12GM",       "Various",  "", "2028-01-01", Decimal("95.00"),  5,  "POWDER", "12GM"),
    ("INN-D PLUS D3 CAP",           "Dolphin",  "", "2028-01-01", Decimal("50.00"),  5,  "CAP",    "D3"),
]


class Command(BaseCommand):
    help = "Load Estimated Bill 28952-SL (23/11/2026) — 12 products"

    def add_arguments(self, parser):
        parser.add_argument("--email", required=True, help="Email of the pharmacy business owner")
        parser.add_argument("--dry-run", action="store_true", help="Preview without saving")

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
                for field in ("phone","email","address","city","tax_number",
                              "license_no","company_code","website",
                              "salesman_name","salesman_phone","notes"):
                    setattr(supplier, field, SUPPLIER[field])
                supplier.save()
            self.stdout.write(f"  Supplier : {supplier.name} ({'created' if created else 'updated'})")

            # ── Catalog ───────────────────────────────────────────────────────
            category, _ = Category.objects.get_or_create(
                business=business, name="Pharmaceuticals"
            )
            unit = (
                Unit.objects.filter(business=business, short_code__iexact="pcs").first()
                or Unit.objects.filter(business=business).first()
            )
            if not unit:
                unit = Unit.objects.create(business=business, name="Pieces", short_code="pcs")

            # ── Purchase Order ────────────────────────────────────────────────
            po, po_created = PurchaseOrder.objects.get_or_create(
                business=business,
                number=PO_NUMBER,
                defaults={
                    "supplier":      supplier,
                    "branch":        branch,
                    "status":        PurchaseOrder.Status.ORDERED,
                    "notes": (
                        f"Estimated Bill 28952-SL | "
                        f"Customer: AL-SHIFA MEDICAL STORE Mandi Ahmed Abad | "
                        f"Date: {INVOICE_DATE} | Total: Rs {NET_PAYABLE:,.2f} | 12 items"
                    ),
                    "expected_date": INVOICE_DATE,
                    "created_by":    owner,
                },
            )
            self.stdout.write(f"  PO       : {PO_NUMBER} ({'created' if po_created else 'already exists'})")

            # ── Goods Receipt ─────────────────────────────────────────────────
            gr, gr_created = GoodsReceipt.objects.get_or_create(
                business=business,
                number=GR_NUMBER,
                defaults={
                    "supplier":       supplier,
                    "branch":         branch,
                    "purchase_order": po,
                    "status":         GoodsReceipt.Status.POSTED,
                    "notes":          "Auto-imported from Estimated Bill 28952-SL",
                    "posted_at":      POSTED_AT,
                    "created_by":     owner,
                },
            )
            self.stdout.write(f"  GR       : {GR_NUMBER} ({'created' if gr_created else 'already exists'})")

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
                    self.stdout.write(self.style.WARNING(f"  SKIP (exists): {name} [{sku}]"))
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
                    description=f"Mfr: {manufacturer} | Estimated Bill 28952-SL",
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
                    order=po, variant=variant,
                    quantity=Decimal(qty), received_qty=Decimal(qty), unit_cost=tp_rate,
                )
                GoodsReceiptLine.objects.create(
                    receipt=gr, variant=variant,
                    quantity=Decimal(qty), unit_cost=tp_rate,
                )
                apply_movement(
                    variant=variant, branch=branch,
                    movement_type=MovementType.PURCHASE,
                    quantity=Decimal(qty), user=owner,
                    reason="Estimated Bill 28952-SL",
                    reference_type="goods_receipt", reference_id=gr.id,
                    idempotency_key=f"eb28952sl:{variant.id}",
                )

                self.stdout.write(
                    f"  {'[dry] ' if dry_run else ''}+ {name} | "
                    f"[{manufacturer}] SKU: {sku} | "
                    f"Rs {tp_rate} x {qty} = {line_total}"
                )
                added += 1

            # ── Payable ───────────────────────────────────────────────────────
            if added > 0 and not dry_run and gr_created:
                SupplierPayable.objects.get_or_create(
                    business=business, goods_receipt=gr,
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
                    f"\n  Estimated Bill 28952-SL loaded!"
                    f"\n  Added    : {added} products"
                    f"\n  Skipped  : {skipped} duplicates"
                    f"\n  TP total : Rs {total_cost:,.2f}"
                    f"\n  Payable  : Rs {NET_PAYABLE:,.2f}"
                    f"\n  PO       : {PO_NUMBER}"
                    f"\n  GR       : {GR_NUMBER}"
                ))
