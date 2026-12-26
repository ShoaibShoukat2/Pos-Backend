"""
Management command to load Khurram Traders invoice data into a pharmacy business.

Usage:
    python manage.py load_khurram_traders --email owner@example.com

This command will:
  1. Add Khurram Traders as a supplier
  2. Add SAMI Pharmaceuticals as a brand
  3. Add all 31 medicines as products with batch, expiry, cost price
  4. Create a purchase order and goods receipt for this invoice
"""
import datetime
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model

User = get_user_model()


# ── Invoice data ──────────────────────────────────────────────────────────────

SUPPLIER = {
    "name":          "Khurram Traders",
    "phone":         "044-2707600",
    "email":         "kt_ok321@yahoo.com",
    "address":       "House No. 07, Main Street, Fawad Villas, Okara",
    "city":          "Okara",
    "tax_number":    "1107276-8",
    "license_no":    "02-355-0028-011114D",
    "company_code":  "26-05-0728",
    "website":       "clicknet.biz",
    "salesman_name": "G. Rasool",
    "salesman_phone":"0308-4320043",
    "notes":         "Pharmaceutical Distributor / Supplier",
}

MEDICINES = [
    # (name, pack, batch_no, expiry_str, rate, qty, dosage_form, strength)
    ("2SUM 2GM INJ",          "1'S",   "016P101", "2028-09-01", Decimal("527.00"),  10, "INJ",  "2GM"),
    ("ACTIM 2.5MG TAB",       "30'S",  "001P008", "2028-07-01", Decimal("119.03"),   6, "TAB",  "2.5MG"),
    ("ARCEVA 40/240MG TAB",   "8'S",   "011P001", "2028-03-01", Decimal("441.66"),   2, "TAB",  "40/240MG"),
    ("ARCEVA 80/480MG TAB",   "6'S",   "012P002", "2028-08-01", Decimal("552.05"),   1, "TAB",  "80/480MG"),
    ("ARCEVA SUSP 30ML",      "30ML",  "013P011", "2028-07-01", Decimal("182.75"),   3, "SUSP", "30ML"),
    ("BISLERI-S INJ",         "5'S",   "026P019", "2028-08-01", Decimal("1785.00"), 10, "INJ",  ""),
    ("BISTAVO 20MG TAB",      "10'S",  "305P004", "2028-07-01", Decimal("267.75"),   2, "TAB",  "20MG"),
    ("BREEKY 200MCG TAB",     "10'S",  "031P023", "2028-08-01", Decimal("177.98"),  10, "TAB",  "200MCG"),
    ("CARICEF 200MG TAB",     "10'S",  "284P013", "2028-06-01", Decimal("525.28"),   5, "TAB",  "200MG"),
    ("CARICEF CAP 400MG",     "5'S",   "280P033", "2028-08-01", Decimal("493.00"),   2, "CAP",  "400MG"),
    ("CARICEF CAP 400MG",     "5'S",   "280P034", "2028-08-01", Decimal("493.00"),   6, "CAP",  "400MG"),
    ("CARICEF DS SUSP",       "30ML",  "283P052", "2028-06-01", Decimal("327.25"),   5, "SUSP", "DS"),
    ("CARICEF SUSP 30ML",     "30ML",  "281P132", "2028-07-01", Decimal("280.50"),   8, "SUSP", "30ML"),
    ("D-TRES INJECTION",      "1'S",   "032P031", "2028-07-01", Decimal("187.00"),   5, "INJ",  ""),
    ("DICLORAN 50MG TAB",     "30'S",  "036P016", "2029-06-01", Decimal("331.50"),   6, "TAB",  "50MG"),
    ("DICLORAN DISPERLET",    "20'S",  "038P021", "2028-07-01", Decimal("212.50"),  10, "TAB",  ""),
    ("DICLORAN GEL 30GM",     "30GM",  "035P092", "2028-08-01", Decimal("229.50"),   2, "GEL",  "30GM"),
    ("DICLORAN SR-100MG TAB", "10'S",  "039P009", "2029-06-01", Decimal("573.75"),   4, "TAB",  "SR-100MG"),
    ("ECASIL SUSP 100MG/5ML", "60ML",  "047P017", "2028-06-01", Decimal("446.25"),   1, "SUSP", "100MG/5ML"),
    ("EFFIFLOX 250MG TAB",    "10'S",  "050P001", "2027-12-01", Decimal("284.75"),   5, "TAB",  "250MG"),
    ("ELINJEC INJ 500MG/10ML","1'S",   "053P039", "2028-07-01", Decimal("2550.00"),  7, "INJ",  "500MG/10ML"),
    ("FUNGON 150MG CAP",      "1'S",   "067P005", "2028-08-01", Decimal("233.75"),   2, "CAP",  "150MG"),
    ("FYLOD 100MG/5ML SYP",   "60ML",  "069P010", "2028-08-01", Decimal("157.25"),  10, "SYP",  "100MG/5ML"),
    ("ITP 50MG TAB",          "10'S",  "091P006", "2028-06-01", Decimal("306.00"),   3, "TAB",  "50MG"),
    ("LACASIL SYP 120ML",     "120ML", "100P015", "2028-08-01", Decimal("310.25"),   1, "SYP",  "120ML"),
    ("LAGITA DOUBLE ACTION",  "120ML", "325P009", "2028-08-01", Decimal("187.00"),  10, "SYP",  ""),
    ("MABIL INJ",             "10'S",  "107P016", "2028-07-01", Decimal("514.25"),   6, "INJ",  ""),
    ("MABIL TAB",             "30'S",  "108P008", "2028-07-01", Decimal("348.50"),  10, "TAB",  ""),
    ("MEVULAK MR 200MG CAP",  "10'S",  "216P002", "2028-04-01", Decimal("318.75"),   1, "CAP",  "MR 200MG"),
    ("MOFEST 400MG TAB",      "5'S",   "123P012", "2028-05-01", Decimal("467.50"),   2, "TAB",  "400MG"),
    ("MONTIKA 10MG TAB",      "14'S",  "121P009", "2028-08-01", Decimal("454.75"),   5, "TAB",  "10MG"),
]


class Command(BaseCommand):
    help = "Load Khurram Traders pharmaceutical invoice data for a pharmacy business"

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

        email = options["email"]
        dry_run = options["dry_run"]

        # ── Find owner ──────────────────────────────────────────────────────
        try:
            owner = User.objects.select_related("business").get(email__iexact=email, is_owner=True)
        except User.DoesNotExist:
            raise CommandError(f"No business owner found with email: {email}")

        business = owner.business
        if not business:
            raise CommandError(f"User {email} has no business attached.")

        self.stdout.write(f"Business: {business.name}")

        if dry_run:
            self.stdout.write(self.style.WARNING("DRY RUN — nothing will be saved.\n"))

        with transaction.atomic():
            # ── Supplier ────────────────────────────────────────────────────
            supplier, created = Supplier.objects.get_or_create(
                business=business,
                name=SUPPLIER["name"],
                defaults={k: v for k, v in SUPPLIER.items() if k != "name"},
            )
            if not created:
                # Update extra fields even if supplier exists
                for field in ("phone","email","address","city","tax_number",
                              "license_no","company_code","website",
                              "salesman_name","salesman_phone","notes"):
                    setattr(supplier, field, SUPPLIER[field])
                supplier.save()
            self.stdout.write(f"{'  [dry] ' if dry_run else ''}Supplier: {supplier.name} ({'created' if created else 'updated'})")

            # ── Branch ──────────────────────────────────────────────────────
            branch = shop_branch(business)
            if not branch:
                raise CommandError("No branch found for this business. Set up a branch first.")

            # ── SAMI Brand ──────────────────────────────────────────────────
            brand, _ = Brand.objects.get_or_create(
                business=business, name="SAMI Pharmaceuticals"
            )

            # ── Category ────────────────────────────────────────────────────
            category, _ = Category.objects.get_or_create(
                business=business, name="Pharmaceuticals"
            )

            # ── Unit ────────────────────────────────────────────────────────
            unit = (
                Unit.objects.filter(business=business, short_code__iexact="pcs").first()
                or Unit.objects.filter(business=business).first()
            )
            if not unit:
                unit = Unit.objects.create(business=business, name="Pieces", short_code="pcs")

            # ── Purchase Order ───────────────────────────────────────────────
            # Invoice 117753 dated 16-Nov-2026
            from apps.core.numbering import allocate_number
            po_number = "PO-KT-117753"
            po, po_created = PurchaseOrder.objects.get_or_create(
                business=business,
                number=po_number,
                defaults={
                    "supplier": supplier,
                    "branch": branch,
                    "status": PurchaseOrder.Status.ORDERED,
                    "notes": "Invoice 117753 — Khurram Traders SAMI Pharmaceuticals Page 1",
                    "expected_date": datetime.date(2026, 11, 16),
                    "created_by": owner,
                },
            )
            if po_created:
                self.stdout.write(f"  Created Purchase Order: {po_number}")
            else:
                self.stdout.write(f"  Purchase Order already exists: {po_number}")

            total_cost = Decimal("0")
            po_lines = []
            gr_lines = []

            # ── Products + PO lines ─────────────────────────────────────────
            seen_skus: dict[str, int] = {}

            for (name, pack, batch_no, expiry_str, rate, qty, dosage_form, strength) in MEDICINES:
                # Build unique SKU
                base_sku = name.upper().replace(" ", "-")[:30]
                seen_skus[base_sku] = seen_skus.get(base_sku, 0) + 1
                sku = base_sku if seen_skus[base_sku] == 1 else f"{base_sku}-{seen_skus[base_sku]}"

                # Selling price = cost × 1.15 (15% margin) unless overridden
                selling_price = (rate * Decimal("1.15")).quantize(Decimal("0.01"))
                expiry_date = datetime.date.fromisoformat(expiry_str)

                defaults = {
                    "description": f"Pack: {pack} | Batch: {batch_no} | SAMI Pharmaceuticals",
                    "brand": brand,
                    "category": category,
                    "unit": unit,
                    "cost_price": rate,
                    "selling_price": selling_price,
                    "track_stock": True,
                    "batch_no": batch_no,
                    "expiry_date": expiry_date,
                    "strength": strength,
                    "dosage_form": dosage_form,
                    "is_active": True,
                }

                product, prod_created = Product.objects.get_or_create(
                    business=business,
                    sku=sku,
                    defaults={**defaults, "name": name},
                )

                if not prod_created:
                    # Update batch + expiry on existing product
                    product.batch_no = batch_no
                    product.expiry_date = expiry_date
                    product.cost_price = rate
                    product.save(update_fields=["batch_no", "expiry_date", "cost_price", "updated_at"])

                # Ensure default variant exists
                variant = product.variants.filter(is_default=True).first()
                if not variant:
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
                else:
                    variant.cost_price = rate
                    variant.selling_price = selling_price
                    variant.save(update_fields=["cost_price", "selling_price", "updated_at"])

                line_total = rate * qty
                total_cost += line_total

                self.stdout.write(
                    f"  {'[dry] ' if dry_run else ''}Product: {name} | "
                    f"SKU: {sku} | Batch: {batch_no} | "
                    f"Expiry: {expiry_str} | Rate: {rate} × {qty} = {line_total}"
                )

                # PO line
                po_line, _ = PurchaseOrderLine.objects.get_or_create(
                    order=po,
                    variant=variant,
                    defaults={
                        "quantity": Decimal(qty),
                        "received_qty": Decimal(qty),
                        "unit_cost": rate,
                    },
                )
                po_lines.append(po_line)
                gr_lines.append((variant, qty, rate))

            # ── Goods Receipt ────────────────────────────────────────────────
            gr_number = "GR-KT-117753"
            gr, gr_created = GoodsReceipt.objects.get_or_create(
                business=business,
                number=gr_number,
                defaults={
                    "supplier": supplier,
                    "branch": branch,
                    "purchase_order": po,
                    "status": GoodsReceipt.Status.POSTED,
                    "notes": "Auto-imported from Khurram Traders invoice 117753",
                    "posted_at": datetime.datetime(2026, 11, 16, 16, 1),
                    "created_by": owner,
                },
            )

            if gr_created:
                # Create GR lines and stock movements
                for variant, qty, rate in gr_lines:
                    GoodsReceiptLine.objects.create(
                        receipt=gr,
                        variant=variant,
                        quantity=Decimal(qty),
                        unit_cost=rate,
                    )
                    # Stock movement
                    apply_movement(
                        variant=variant,
                        branch=branch,
                        movement_type=MovementType.PURCHASE,
                        quantity=Decimal(qty),
                        user=owner,
                        reason=f"Khurram Traders Invoice 117753",
                        reference_type="goods_receipt",
                        reference_id=gr.id,
                        idempotency_key=f"kt117753:{variant.id}",
                    )

                # Supplier payable
                SupplierPayable.objects.get_or_create(
                    business=business,
                    goods_receipt=gr,
                    defaults={
                        "supplier": supplier,
                        "amount": total_cost,
                        "paid_amount": Decimal("0"),
                        "status": SupplierPayable.Status.OPEN,
                    },
                )

                # Update PO status
                po.status = PurchaseOrder.Status.RECEIVED
                po.save(update_fields=["status"])

                self.stdout.write(self.style.SUCCESS(
                    f"\n  Goods Receipt: {gr_number} — {len(gr_lines)} lines"
                ))
            else:
                self.stdout.write(f"  Goods Receipt already exists: {gr_number}")

            if dry_run:
                transaction.set_rollback(True)
                self.stdout.write(self.style.WARNING(
                    "\nDRY RUN complete — no changes saved."
                ))
            else:
                self.stdout.write(self.style.SUCCESS(
                    f"\n✓ Done! {len(MEDICINES)} medicines loaded."
                    f"\n  Supplier:        Khurram Traders"
                    f"\n  Brand:           SAMI Pharmaceuticals"
                    f"\n  Purchase Order:  {po_number}"
                    f"\n  Goods Receipt:   {gr_number}"
                    f"\n  Total value:     Rs {total_cost:,.2f}"
                    f"\n\nAll stock has been added to your pharmacy inventory."
                ))
