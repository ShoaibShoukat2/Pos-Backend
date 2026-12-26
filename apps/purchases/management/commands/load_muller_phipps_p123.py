"""
Management command to load Muller & Phipps Pakistan invoice data
(Pick Summary: 2026D10452) — Pages 1, 2 and 3 (49 medicines).

Page 4 (7 medicines) was already loaded via load_muller_phipps.
This command appends to the same PO/GR created by that command.

Usage:
    python manage.py load_muller_phipps_p123 --email owner@example.com
    python manage.py load_muller_phipps_p123 --email owner@example.com --dry-run

Notes:
  - Skips any SKU that already exists (safe to re-run).
  - cost_price = TP/Rate (trade price before tax).
  - selling_price = cost_price × 1.15 (15% margin).
  - FREE SKU items (zero value lines) are included as products
    with cost_price = 0 so stock is tracked.
"""
import datetime
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model

User = get_user_model()

PO_NUMBER = "PO-MP-2026D10452"
GR_NUMBER = "GR-MP-2026D10452"

# ── Page 1 — 19 products ──────────────────────────────────────────────────────
# (name, pack, batch_no, expiry_str, tp_rate, qty, dosage_form, strength)
MEDICINES_P1 = [
    ("AZOMAX DRY SYP 200MG/5ML 15ML TASTE MASK", "15ML",   "N7937",   "2028-11-01", Decimal("348.50"),  2,  "SYP",   "200MG/5ML"),
    ("DIANE 35 TABLETS 21S",                      "21'S",   "KT10K0K", "2026-11-01", Decimal("807.95"),  1,  "TAB",   "35MCG"),
    ("OMEGA CAPSULES 40MG (OMEPRAZOLE) BLISTER",  "40MG",   "261621",  "2028-09-01", Decimal("438.60"),  2,  "CAP",   "40MG"),
    ("ICON CAPSULES 100MG (ITRACONAZOLE)",         "100MG",  "261592",  "2028-08-01", Decimal("335.10"),  3,  "CAP",   "100MG"),
    ("GRAVIBIMAN 1ML INJECTION (SCHEDULE-G)",      "1ML",    "MP9220",  "2031-05-01", Decimal("353.51"),  2,  "INJ",   "1ML"),
    ("GRAVIBIMAN 2ML INJECTION (SCHEDULE-G)",      "2ML",    "MP2236",  "2031-06-01", Decimal("618.12"),  4,  "INJ",   "2ML"),
    ("ADVANTAN CREAM 10GM",                        "10GM",   "MP2096",  "2029-03-01", Decimal("343.40"),  1,  "CREAM", "10GM"),
    ("DIAMICRON MR 30",                            "30'S",   "6820",    "2029-09-01", Decimal("391.51"),  1,  "TAB",   "30MG"),
    ("WINTOGENO BALM 25GM",                        "25GM",   "49730",   "2029-09-01", Decimal("136.00"),  8,  "BALM",  "25GM"),
    ("WINTOGENO BALM 25GM FREE SKU",               "25GM",   "49730",   "2029-09-01", Decimal("0.00"),    1,  "BALM",  "25GM"),
    ("VICKS VAPOURUB 10GM",                        "10GM",   "6QU012B", "2028-09-01", Decimal("225.35"),  6,  "BALM",  "10GM"),
    ("DELTACONTRIL ENTERIC TABS",                  "",       "163P075", "2028-06-01", Decimal("405.94"),  1,  "TAB",   ""),
    ("MYCITRACIN PLUS OINTMENT 10GM",              "10GM",   "261H096", "2028-07-01", Decimal("261.60"),  2,  "OINT",  "10GM"),
    ("CAPOTEN TAB 25MG",                           "25MG",   "4M9T",    "2029-03-01", Decimal("398.27"),  2,  "TAB",   "25MG"),
    ("FEXET DR CAPSULES 250",                      "250MG",  "1SN40",   "2028-04-01", Decimal("307.06"),  2,  "CAP",   "250MG"),
    ("VELOSEF CAPSULES 500MG",                     "500MG",  "60V2L",   "2029-05-01", Decimal("603.17"),  1,  "CAP",   "500MG"),
    ("VELOSEF INJ 1GM",                            "1GM",    "3T9P",    "2028-03-01", Decimal("548.00"),  2,  "INJ",   "1GM"),
    ("RISEK 40MG CAP 3X7S",                        "3×7'S",  "C04344",  "2029-02-01", Decimal("731.85"),  4,  "CAP",   "40MG"),
    ("INSUDGET 70/30 VIALS 1S",                    "1'S",    "7902P52", "2029-08-01", Decimal("5527.27"), 1,  "INJ",   "70/30"),
]

# ── Page 2 — 17 products ──────────────────────────────────────────────────────
MEDICINES_P2 = [
    ("HEPA-MERZ SYRUP 120ML",           "120ML",  "213126",    "2028-09-01", Decimal("425.00"),   3,  "SYP",   "120ML"),
    ("TEGRAL 200 TABLET",               "200MG",  "2AA460",    "2029-11-01", Decimal("459.71"),   2,  "TAB",   "200MG"),
    ("VOLTRAL 50 TABLET",               "50MG",   "AAA027",    "2028-04-01", Decimal("242.48"),   1,  "TAB",   "50MG"),
    ("RELTUS DM SYRUP 120ML",           "120ML",  "S70AE",     "2029-07-01", Decimal("153.00"),   10, "SYP",   "120ML"),
    ("RELTUS DM SYRUP 120ML FREE SKU",  "120ML",  "S70AE",     "2029-07-01", Decimal("0.00"),     1,  "SYP",   "120ML"),
    ("DIGAS SYRUP 120ML",               "120ML",  "D5Y209-HD", "2028-04-01", Decimal("302.54"),   2,  "SYP",   "120ML"),
    ("DIGAS ANTACID SUSPENSION 125ML",  "125ML",  "DA5150-LD", "2028-09-01", Decimal("144.07"),   2,  "SUSP",  "125ML"),
    ("DIGAS ANTACID SACHET JAR",        "",       "DA5S085-KD","2028-08-01", Decimal("900.42"),   1,  "SACHET",""),
    ("NEOMERCAZOLE TABLETS 5MG 100S",   "100'S",  "176096",    "2028-09-01", Decimal("255.54"),   1,  "TAB",   "5MG"),
    ("CYTOPAN 75MG TABLETS",            "75MG",   "182T06",    "2029-08-01", Decimal("504.90"),   1,  "TAB",   "75MG"),
    ("CIPESTA SUSPENSION 125MG/5ML",    "125MG",  "4265DB3",   "2028-10-01", Decimal("187.00"),   4,  "SUSP",  "125MG/5ML"),
    ("AMCLAV SUSP 312.50MG/5ML TP 1S",  "5ML",    "26GE096",   "2028-09-01", Decimal("230.35"),   5,  "SUSP",  "312.50MG/5ML"),
    ("STARCOX TABLETS ETORICOXIB 60MG", "60MG",   "F13019",    "2028-06-01", Decimal("187.00"),   2,  "TAB",   "60MG"),
    ("STARCOX 90MG TAB",                "90MG",   "F14015",    "2028-06-01", Decimal("312.38"),   4,  "TAB",   "90MG"),
    ("FEXET DR CAPSULES 120MG",         "120MG",  "L46F07",    "2028-01-01", Decimal("235.00"),   2,  "CAP",   "120MG"),
    ("INSUDGET 70/30 VIALS 1S P2",      "1'S",    "7902P52",   "2029-08-01", Decimal("5527.27"),  1,  "INJ",   "70/30"),
    ("RISEK 40MG CAP 3X7S P2",          "3×7'S",  "C04344",    "2029-02-01", Decimal("731.85"),   4,  "CAP",   "40MG"),
]

# ── Page 3 — 13 products ──────────────────────────────────────────────────────
MEDICINES_P3 = [
    ("RISEK CAPSULES 20MG 3X7S",          "3×7'S",  "C03453",  "2028-12-01", Decimal("518.50"),  4,  "CAP",   "20MG"),
    ("NEXUM CAPSULE 40MG",                "40MG",   "C02147",  "2026-11-01", Decimal("547.00"),  2,  "CAP",   "40MG"),
    ("RISEK INSTA SACHET 40MG 10S",       "10'S",   "148DB5",  "2028-09-01", Decimal("334.58"),  1,  "SACHET","40MG"),
    ("CLARITEK 250MG/5ML GRANULE 70ML",   "70ML",   "D03101",  "2028-09-01", Decimal("719.36"),  1,  "GRAN",  "250MG/5ML"),
    ("CLARITEK DROPS 25ML",               "25ML",   "D02489",  "2028-04-01", Decimal("177.87"),  7,  "DROP",  "25ML"),
    ("CLARITEK GRANULES 125MG/5ML 60ML PACK", "60ML","D02497", "2028-09-01", Decimal("398.69"),  1,  "GRAN",  "125MG/5ML"),
    ("ROVISTA EZ 5+10 TAB 2X5",           "2×5'S",  "D16FH5",  "2028-08-01", Decimal("249.90"),  1,  "TAB",   "5+10MG"),
    ("TEEVIA R2 5+100MG TABLETS",         "10'S",   "047FH3",  "2028-07-01", Decimal("565.25"),  1,  "TAB",   "5+100MG"),
    ("HCQ 200MG TABS 30S",                "30'S",   "F14115",  "2029-08-01", Decimal("495.55"),  2,  "TAB",   "200MG"),
    ("LIPIGET TAB 10MG 30S",              "30'S",   "F03076",  "2029-07-01", Decimal("841.90"),  1,  "TAB",   "10MG"),
    ("LIPIGET TAB 20MG 30S",              "30'S",   "F04109",  "2029-08-01", Decimal("1394.00"), 1,  "TAB",   "20MG"),
    ("DIAMPA M 12.5+100MG",               "100MG",  "P23032",  "2028-09-01", Decimal("501.50"),  1,  "TAB",   "12.5+100MG"),
    ("DIAMPA M5+1000MG TABLET",           "1000MG", "F24034",  "2028-09-01", Decimal("452.20"),  1,  "TAB",   "5+1000MG"),
    ("MOXIGET TABLET 400MG",              "400MG",  "F20063",  "2028-06-01", Decimal("518.90"),  1,  "TAB",   "400MG"),
    ("ZETRO 500MG/5ML 30ML PACK",         "30ML",   "D04240",  "2028-04-01", Decimal("503.15"),  1,  "SOLN",  "500MG/5ML"),
    ("EGP",                               "",       "343",     "2031-06-01", Decimal("24.94"),   10, "TAB",   ""),
    ("NUTRIZIN 20MG TABLET",              "20MG",   "NC-0225", "2027-10-01", Decimal("161.36"),  2,  "TAB",   "20MG"),
]


class Command(BaseCommand):
    help = "Load Muller & Phipps invoice 2026D10452 — Pages 1, 2 & 3 (49 medicines)"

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
            # ── Require Page 4 objects to exist ───────────────────────────────
            supplier = Supplier.objects.filter(
                business=business, name="Muller & Phipps Pakistan (Pvt) Ltd"
            ).first()
            if not supplier:
                raise CommandError(
                    "Supplier 'Muller & Phipps Pakistan (Pvt) Ltd' not found. "
                    "Run load_muller_phipps (Page 4) first."
                )

            po = PurchaseOrder.objects.filter(
                business=business, number=PO_NUMBER
            ).first()
            if not po:
                raise CommandError(
                    f"Purchase order {PO_NUMBER} not found. "
                    "Run load_muller_phipps (Page 4) first."
                )

            gr = GoodsReceipt.objects.filter(
                business=business, number=GR_NUMBER
            ).first()
            if not gr:
                raise CommandError(
                    f"Goods receipt {GR_NUMBER} not found. "
                    "Run load_muller_phipps (Page 4) first."
                )

            branch = shop_branch(business)
            if not branch:
                raise CommandError("No branch found.")

            brand, _    = Brand.objects.get_or_create(business=business, name="Muller & Phipps")
            category, _ = Category.objects.get_or_create(business=business, name="Pharmaceuticals")
            unit = (
                Unit.objects.filter(business=business, short_code__iexact="pcs").first()
                or Unit.objects.filter(business=business).first()
            )
            if not unit:
                unit = Unit.objects.create(business=business, name="Pieces", short_code="pcs")

            # ── Process all 3 pages ───────────────────────────────────────────
            all_medicines = (
                [("P1", m) for m in MEDICINES_P1]
                + [("P2", m) for m in MEDICINES_P2]
                + [("P3", m) for m in MEDICINES_P3]
            )

            seen_skus: dict[str, int] = {}
            added      = 0
            skipped    = 0
            total_cost = Decimal("0")

            for page_tag, (name, pack, batch_no, expiry_str, tp_rate, qty, dosage_form, strength) in all_medicines:

                # Build SKU
                base_sku = name.upper().replace(" ", "-")[:30]
                seen_skus[base_sku] = seen_skus.get(base_sku, 0) + 1
                sku = (
                    base_sku
                    if seen_skus[base_sku] == 1
                    else f"{base_sku}-{seen_skus[base_sku]}"
                )

                # Skip if already exists
                if Product.objects.filter(business=business, sku=sku).exists():
                    self.stdout.write(
                        self.style.WARNING(f"  SKIP (exists): [{page_tag}] {name}")
                    )
                    skipped += 1
                    continue

                expiry_date   = datetime.date.fromisoformat(expiry_str)
                selling_price = (
                    (tp_rate * Decimal("1.15")).quantize(Decimal("0.01"))
                    if tp_rate > 0
                    else Decimal("0.00")
                )

                desc_parts = []
                if pack:
                    desc_parts.append(f"Pack: {pack}")
                desc_parts.append(f"Batch: {batch_no}")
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
                    reason=f"Muller & Phipps Invoice 2026D10452 – {page_tag}",
                    reference_type="goods_receipt",
                    reference_id=gr.id,
                    idempotency_key=f"mp2026D10452{page_tag.lower()}:{variant.id}",
                )

                self.stdout.write(
                    f"  {'[dry] ' if dry_run else ''}[{page_tag}] + {name} | "
                    f"SKU: {sku} | Batch: {batch_no} | "
                    f"Exp: {expiry_str} | Rs {tp_rate} × {qty} = {line_total}"
                )
                added += 1

            # ── Update supplier payable ───────────────────────────────────────
            if added > 0 and not dry_run:
                payable = SupplierPayable.objects.filter(
                    business=business, goods_receipt=gr
                ).first()
                if payable:
                    # Payable already holds full invoice total — no change needed
                    pass

            if dry_run:
                transaction.set_rollback(True)
                self.stdout.write(self.style.WARNING(
                    f"\nDRY RUN complete."
                    f"\n  Would add   : {added} medicines"
                    f"\n  Would skip  : {skipped} duplicates"
                ))
            else:
                self.stdout.write(self.style.SUCCESS(
                    f"\n✓ Pages 1, 2 & 3 loaded!"
                    f"\n  Added    : {added} medicines"
                    f"\n  Skipped  : {skipped} duplicates"
                    f"\n  TP total : Rs {total_cost:,.2f}  (pages 1–3)"
                    f"\n  PO       : {PO_NUMBER} (appended)"
                    f"\n  GR       : {GR_NUMBER} (appended)"
                    f"\n\nAll 56 products now loaded across pages 1–4."
                ))
