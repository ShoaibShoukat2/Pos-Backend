"""
Management command to load Muller & Phipps Pakistan invoice data
(Pick Summary: 2026D10452, Page 4 of 4 — 7 visible medicines).

Usage:
    python manage.py load_muller_phipps --email owner@example.com
    python manage.py load_muller_phipps --email owner@example.com --dry-run

Notes:
  - This invoice has 56 total products across 4 pages.
  - Only 7 medicines from Page 4 are loaded here.
  - Run separate commands for Pages 1–3 when that data is available.
  - Net payable stored is the full invoice total (Rs 48,476.00).
  - Advance Tax and Sales Tax amounts from the invoice are recorded
    in the notes; cost_price stored is the TP/Rate (pre-tax price).
  - Customer: DR NIAZ AHMED — 2 PUL BAZAR MANDI AHMADABAD-BASIRPUR
    CNIC: 35301-3599355-5 (Filer)
"""
import datetime
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model

User = get_user_model()


# ── Supplier details ──────────────────────────────────────────────────────────
SUPPLIER = {
    "name":           "Muller & Phipps Pakistan (Pvt) Ltd",
    "phone":          "",                              # not visible in invoice
    "email":          "",
    "address":        "Partially obscured in invoice",
    "city":           "",
    "tax_number":     "",
    "license_no":     "02-355-0028-064605D",           # Depot DSL No.
    "company_code":   "000048-004-001-068",            # Customer code on invoice
    "website":        "",
    "salesman_name":  "Muhammad Asif",                 # Delivered By
    "salesman_phone": "",
    "notes": (
        "Pharmaceutical Distributor. "
        "DSL issued by CDC Punjab. DSL valid up to 26/12/2027. "
        "Booked by multiple order bookers."
    ),
}

# ── Invoice reference numbers ─────────────────────────────────────────────────
PO_NUMBER  = "PO-MP-2026D10452"
GR_NUMBER  = "GR-MP-2026D10452"

# Invoice dates
CASHMEMO_DATE  = datetime.date(2026, 11, 21)
DELIVERY_DATE  = datetime.date(2026, 11, 22)
POSTED_AT      = datetime.datetime(2026, 11, 21, 16, 16, 53)

# Full invoice net payable (all 56 products across 4 pages)
FULL_INVOICE_NET_PAYABLE = Decimal("48476.00")

# ── Page 4 medicines ──────────────────────────────────────────────────────────
# Columns: (name, pack, batch_no, expiry_str, tp_rate, qty, dosage_form, strength, adv_tax, value_incl_tax)
# expiry_str: derived from invoice "MMM-YY" → first day of that month
# adv_tax and value_incl_tax are stored in product description for record-keeping.
# cost_price = tp_rate (trade price / rate before tax).
MEDICINES_P4 = [
    # name                        pack     batch       expiry         tp_rate           qty  form      strength   adv_tax  val_incl
    ("MOTILIUM SUSP 120ML",       "120ML", "BC0856",   "2029-08-01",  Decimal("169.15"), 1,  "SUSP",   "120ML",   Decimal("0.85"),   Decimal("170.00")),
    ("MOTILIUM TAB 10MG 60S",     "60'S",  "BA0303",   "2031-07-01",  Decimal("509.15"), 1,  "TAB",    "10MG",    Decimal("2.55"),   Decimal("511.70")),
    ("OSNATE D TABLET",           "",      "N7666",    "2028-07-01",  Decimal("550.80"), 2,  "TAB",    "",        Decimal("5.51"),   Decimal("1107.11")),
    ("OSNATE-D 120ML SUSPENSION", "120ML", "N7634",    "2028-07-01",  Decimal("552.50"), 1,  "SUSP",   "120ML",   Decimal("2.76"),   Decimal("555.26")),
    ("RIGIX ORAL SOLUTION 120ML", "120ML", "OBSCURED", "2029-09-01",  Decimal("170.00"), 1,  "SOLN",   "120ML",   Decimal("0.85"),   Decimal("170.85")),
    ("RIGIX ORAL DROPS",          "",      "N8080",    "2028-09-01",  Decimal("114.75"), 7,  "DROP",   "",        Decimal("4.02"),   Decimal("807.27")),
    ("SPASLER P SYRUP",           "",      "N7670",    "2029-08-01",  Decimal("276.25"), 2,  "SYP",    "",        Decimal("2.76"),   Decimal("555.26")),
]


class Command(BaseCommand):
    help = "Load Muller & Phipps Pakistan invoice 2026D10452 — Page 4 (7 medicines)"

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

        # ── Find owner ────────────────────────────────────────────────────────
        try:
            owner = User.objects.select_related("business").get(
                email__iexact=email, is_owner=True
            )
        except User.DoesNotExist:
            raise CommandError(f"No business owner found with email: {email}")

        business = owner.business
        if not business:
            raise CommandError(f"User {email} has no business attached.")

        self.stdout.write(f"Business : {business.name}")
        if dry_run:
            self.stdout.write(self.style.WARNING("DRY RUN — nothing will be saved.\n"))

        with transaction.atomic():
            # ── Branch ────────────────────────────────────────────────────────
            branch = shop_branch(business)
            if not branch:
                raise CommandError("No branch found for this business. Set up a branch first.")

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
                f"  Supplier: {supplier.name} ({'created' if created else 'updated'})"
            )

            # ── Catalog setup ─────────────────────────────────────────────────
            # Brand: Muller & Phipps is the distributor; manufacturer varies per product.
            # Using distributor as brand since per-product manufacturer is not in this invoice.
            brand, _ = Brand.objects.get_or_create(
                business=business, name="Muller & Phipps"
            )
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
                        f"Muller & Phipps Pick Summary 2026D10452 | "
                        f"Customer: DR NIAZ AHMED | "
                        f"CNIC: 35301-3599355-5 (Filer) | "
                        f"Cashmemo: {CASHMEMO_DATE} | Delivery: {DELIVERY_DATE} | "
                        f"Full invoice: 56 products, Rs {FULL_INVOICE_NET_PAYABLE:,.2f} net payable. "
                        f"Page 4 of 4 loaded here."
                    ),
                    "expected_date": DELIVERY_DATE,
                    "created_by":    owner,
                },
            )
            self.stdout.write(
                f"  PO: {PO_NUMBER} ({'created' if po_created else 'already exists'})"
            )

            # ── Products ──────────────────────────────────────────────────────
            seen_skus: dict[str, int] = {}
            added    = 0
            skipped  = 0
            gr_lines: list[tuple] = []
            total_tp = Decimal("0")

            for (name, pack, batch_no, expiry_str, tp_rate, qty,
                 dosage_form, strength, adv_tax, val_incl) in MEDICINES_P4:

                # Build SKU
                base_sku = name.upper().replace(" ", "-")[:30]
                seen_skus[base_sku] = seen_skus.get(base_sku, 0) + 1
                sku = (
                    base_sku
                    if seen_skus[base_sku] == 1
                    else f"{base_sku}-{seen_skus[base_sku]}"
                )

                # Skip if product already exists (idempotent re-run)
                if Product.objects.filter(business=business, sku=sku).exists():
                    self.stdout.write(
                        self.style.WARNING(f"  SKIP (exists): {name} [{sku}]")
                    )
                    skipped += 1
                    continue

                expiry_date   = datetime.date.fromisoformat(expiry_str)
                selling_price = (tp_rate * Decimal("1.15")).quantize(Decimal("0.01"))

                desc_parts = []
                if pack:
                    desc_parts.append(f"Pack: {pack}")
                desc_parts.append(f"Batch: {batch_no}")
                desc_parts.append(f"Adv Tax: Rs {adv_tax}")
                desc_parts.append(f"Val incl tax: Rs {val_incl}")
                desc_parts.append("Muller & Phipps Pakistan")
                description = " | ".join(desc_parts)

                product = Product.objects.create(
                    business=business,
                    name=name,
                    sku=sku,
                    description=description,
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
                total_tp   += line_total

                # PO line
                PurchaseOrderLine.objects.create(
                    order=po,
                    variant=variant,
                    quantity=Decimal(qty),
                    received_qty=Decimal(qty),
                    unit_cost=tp_rate,
                )

                gr_lines.append((variant, qty, tp_rate))

                self.stdout.write(
                    f"  {'[dry] ' if dry_run else ''}+ {name} | "
                    f"SKU: {sku} | Batch: {batch_no} | "
                    f"Exp: {expiry_str} | Rs {tp_rate} × {qty} = {line_total}"
                )
                added += 1

            # ── Goods Receipt ─────────────────────────────────────────────────
            if added > 0:
                gr, gr_created = GoodsReceipt.objects.get_or_create(
                    business=business,
                    number=GR_NUMBER,
                    defaults={
                        "supplier":        supplier,
                        "branch":          branch,
                        "purchase_order":  po,
                        "status":          GoodsReceipt.Status.POSTED,
                        "notes": (
                            f"Auto-imported from Muller & Phipps invoice 2026D10452 "
                            f"(Page 4 of 4). Delivered by: Muhammad Asif."
                        ),
                        "posted_at":       POSTED_AT,
                        "created_by":      owner,
                    },
                )

                if gr_created:
                    for variant, qty, rate in gr_lines:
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
                            reason="Muller & Phipps Invoice 2026D10452 – Page 4",
                            reference_type="goods_receipt",
                            reference_id=gr.id,
                            idempotency_key=f"mp2026D10452p4:{variant.id}",
                        )

                    # Supplier payable — store FULL invoice net payable
                    # (all 56 products). Pages 1–3 will append to this when loaded.
                    SupplierPayable.objects.get_or_create(
                        business=business,
                        goods_receipt=gr,
                        defaults={
                            "supplier":    supplier,
                            "amount":      FULL_INVOICE_NET_PAYABLE,
                            "paid_amount": Decimal("0"),
                            "status":      SupplierPayable.Status.OPEN,
                        },
                    )

                    po.status = PurchaseOrder.Status.RECEIVED
                    po.save(update_fields=["status"])

                    self.stdout.write(
                        f"  GR: {GR_NUMBER} created with {len(gr_lines)} lines"
                    )
                else:
                    self.stdout.write(
                        f"  GR: {GR_NUMBER} already exists"
                    )

            if dry_run:
                transaction.set_rollback(True)
                self.stdout.write(self.style.WARNING(
                    f"\nDRY RUN complete."
                    f"\n  Would add   : {added} medicines"
                    f"\n  Would skip  : {skipped} duplicates"
                ))
            else:
                self.stdout.write(self.style.SUCCESS(
                    f"\n✓ Muller & Phipps Page 4 loaded!"
                    f"\n  Added     : {added} medicines"
                    f"\n  Skipped   : {skipped} duplicates"
                    f"\n  TP total  : Rs {total_tp:,.2f}  (this page)"
                    f"\n  Payable   : Rs {FULL_INVOICE_NET_PAYABLE:,.2f} (full 56-product invoice)"
                    f"\n  PO        : {PO_NUMBER}"
                    f"\n  GR        : {GR_NUMBER}"
                    f"\n\nPages 1–3 not yet loaded. Run load_muller_phipps_p1/p2/p3 when data is available."
                ))
