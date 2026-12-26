"""
Management command to load ALI HAJVERY PHARMA invoice 0043232
(Sale Tax Invoice, Date: 04/11/2026, Page 1 of 4).

Usage:
    python manage.py load_ali_hajvery --email owner@example.com
    python manage.py load_ali_hajvery --email owner@example.com --dry-run

Supplier  : ALI HAJVERY PHARMA, 75 Shalimar Town Okara
DSL No    : 02-355-0028-078480
Phone     : 044-2700662, 2700762, MOB# 0321-6950162
Email     : aliokara2002@gmail.com
Invoice # : 0043232  |  Sale Order: 0028634  |  DSS ID: 0001539
Invoice Date : 04/11/2026
Booking Man  : Sherzaman 03137733514
Delivery Man : Ahsan Ali Khan
Customer     : DR NIAZ AHMED / 2628, Mandi Ahmad Abad
               PHUL BAZAR MANDI AHMEDABAD
               NIC: 35301-3599355-5

Products grouped by manufacturer in invoice — stored flat here.
cost_price  = Rate column (trade price)
selling_price = cost_price x 1.15 (15% margin)
Zero-rate items (stock bonus) stored with cost_price=0.
"""
import datetime
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model

User = get_user_model()

PO_NUMBER = "PO-AHP-0043232"
GR_NUMBER = "GR-AHP-0043232"

SUPPLIER = {
    "name":           "Ali Hajvery Pharma",
    "phone":          "044-2700662 / 2700762 / 0321-6950162",
    "email":          "aliokara2002@gmail.com",
    "address":        "75 Shalimar Town Okara",
    "city":           "Okara",
    "tax_number":     "B572196-3",
    "license_no":     "02-355-0028-078480",
    "company_code":   "0043232",
    "website":        "",
    "salesman_name":  "Sherzaman",
    "salesman_phone": "03137733514",
    "notes": (
        "Pharmaceutical Distributor. Delivery Man: Ahsan Ali Khan. "
        "NTN No: B572196-3. Owner: Niaz Ahmed. "
        "Powered by Quirky Tech 0333-8380611."
    ),
}

INVOICE_DATE = datetime.date(2026, 11, 4)
POSTED_AT    = datetime.datetime(2026, 11, 4, 8, 5, 0, tzinfo=datetime.timezone.utc)

# ── Products ──────────────────────────────────────────────────────────────────
# (name, manufacturer, batch_no, expiry_str, rate, qty, dosage_form, strength)
MEDICINES = [

    # ── Abbott Lab (Pak) Ltd ──────────────────────────────────────────────────
    ("BRUFEN DS SUSP 90ML",              "Abbott",        "922711Q",   "2028-07-01", Decimal("105.32"),  10, "SUSP",  "90ML"),
    ("BRUFEN SUSPENSION 120ML",          "Abbott",        "912588Q",   "2029-06-01", Decimal("189.75"),  5,  "SUSP",  "120ML"),
    ("DIEX MP MIX FRT SUSP 120ML",       "Abbott",        "892373Q",   "2029-03-01", Decimal("161.90"),  2,  "SUSP",  "120ML"),
    ("DUPHALAC 120ML SYRUP",             "Abbott",        "262SR2",    "2029-02-01", Decimal("268.78"),  4,  "SYP",   "120ML"),
    ("DUPHASTON TAB 10MG 20S",           "Abbott",        "361970",    "2028-06-01", Decimal("1062.50"), 1,  "TAB",   "10MG"),
    ("FLEBRIN 500MG TAB 2X10S",          "Abbott",        "892137V",   "2029-06-01", Decimal("476.00"),  2,  "TAB",   "500MG"),
    ("FROBEEN 100MG TAB 3X10S",          "Abbott",        "912760V",   "2027-07-01", Decimal("382.50"),  3,  "TAB",   "100MG"),
    ("IBERET FOLIC 500 GRADUMET 30S",    "Abbott",        "912660V",   "2026-11-01", Decimal("323.00"),  3,  "TAB",   "500MG"),
    ("MUCOLATOR SACHET 30X3G",           "Abbott",        "904730V",   "2028-05-01", Decimal("892.50"),  1,  "SACHET","3G"),
    ("SIME IMG TAB 3X10S",               "Abbott",        "262404",    "2028-07-01", Decimal("478.00"),  1,  "TAB",   ""),
    ("SILLIVER 200MG TAB 30S",           "Abbott",        "922033V",   "2028-05-01", Decimal("442.00"),  1,  "TAB",   "200MG"),
    ("SOMOGEL 20GM",                     "Abbott",        "902462XV",  "2028-11-01", Decimal("165.75"),  2,  "GEL",   "20GM"),
    ("SUBRIX Z SMALL 30Q TAB 30S",       "Abbott",        "922540V",   "2028-07-01", Decimal("433.50"),  3,  "TAB",   ""),
    ("VIDAYLIN T TAB 30S",               "Abbott",        "912860V",   "2027-07-01", Decimal("238.00"),  1,  "TAB",   ""),

    # ── Biforce / MartinDow ───────────────────────────────────────────────────
    ("BIFORCE 5/80MG TABLET 30S",        "MartinDow",     "262112",    "2028-10-01", Decimal("510.00"),  3,  "TAB",   "5/80MG"),
    ("BIFORCE 5/80MG TABLET 30S 30S",    "MartinDow",     "262113",    "2028-10-01", Decimal("510.00"),  2,  "TAB",   "5/80MG"),
    ("BLOGIUM 0IU TABLET 50MG 30S",      "MartinDow",     "262865",    "2026-09-01", Decimal("274.35"),  5,  "TAB",   "50MG"),
    ("COMBIVAIR 400MCG ROTACAPS 40S",    "MartinDow",     "261657",    "2028-05-01", Decimal("619.82"),  1,  "CAP",   "400MCG"),

    # ── High Noon Lab ─────────────────────────────────────────────────────────
    ("HERBSSER 30MG TABLET 30S",         "High Noon",     "262342",    "2025-03-01", Decimal("362.50"),  2,  "TAB",   "30MG"),
    ("HISTINE 10MG TAB 20S",             "High Noon",     "262411",    "2028-08-01", Decimal("361.00"),  3,  "TAB",   "10MG"),
    ("LOREIN TABLET 75MG 30S",           "High Noon",     "262",       "2028-01-01", Decimal("89.65"),   6,  "TAB",   "75MG"),
    ("MISAR 49MG TABLET 20S",            "High Noon",     "162738",    "2028-08-01", Decimal("344.00"),  2,  "TAB",   "49MG"),
    ("RIVMO 10MG TABLET 10S",            "High Noon",     "266684",    "2029-05-01", Decimal("357.00"),  1,  "TAB",   "10MG"),

    # ── Atco Lab (K) Ltd ─────────────────────────────────────────────────────
    ("ASCARD PLUS TAB N-D 10S",          "Atco",          "A7013M",    "2028-08-01", Decimal("253.95"),  2,  "TAB",   ""),
    ("BETAF CREAM 15GM",                 "Atco",          "F9E0M",     "2028-04-01", Decimal("260.75"),  19, "CREAM", "15GM"),
    ("BETADERM 0.1% LOTION 60ML",        "Atco",          "3V11M",     "2028-11-01", Decimal("135.97"),  8,  "LOTION","0.1%"),
    ("CARDIET 2.6MG TAB N-D 30S",        "Atco",          "CA032M",    "2025-07-01", Decimal("249.15"),  1,  "TAB",   "2.6MG"),
    ("DOXIN 100MG CAP 50S",              "Atco",          "LF009M",    "2030-06-01", Decimal("485.40"),  1,  "CAP",   "100MG"),
    ("DOXIN 100MG CAP 50S 2",            "Atco",          "LF009M",    "2030-06-01", Decimal("485.40"),  1,  "CAP",   "100MG"),
    ("HYDROAQUIN 2% CREAM 15GM",         "Atco",          "M8079M",    "2028-05-01", Decimal("149.82"),  5,  "CREAM", "2%"),
    ("IPRES INHALATION SOLN 0.1 20ML",   "Atco",          "M8879M",    "2028-05-01", Decimal("157.25"),  5,  "SOLN",  "0.1%"),
    ("MEROL 20MG TAB N-D 30S",           "Atco",          "M6014M",    "2028-10-01", Decimal("56.90"),   10, "TAB",   "20MG"),
    ("MEROL 50MG",                       "Atco",          "MW023M",    "2028-05-01", Decimal("170.09"),  2,  "TAB",   "50MG"),
    ("SKIN-A CREAM 15GM",                "Atco",          "G4504M",    "2028-07-01", Decimal("157.25"),  2,  "CREAM", "15GM"),
    ("VIRACURE 250MG TAB N-D 10S",       "Atco",          "U0090M",    "2028-05-01", Decimal("860.50"),  2,  "TAB",   "250MG"),
    ("ZINCATE-OD DRY SUSP 60ML",         "Atco",          "P4001M",    "2029-04-01", Decimal("110.00"),  10, "SUSP",  "60ML"),

    # ── Barrett Hodgson (K) Ltd ───────────────────────────────────────────────
    ("BRITAMYL SYP 60ML",                "Barrett",       "F6922",     "2028-08-01", Decimal("85.00"),   1,  "SYP",   "60ML"),
    ("DIABOL 1MG TAB 2X10S",             "Barrett",       "F7021",     "2028-07-01", Decimal("141.00"),  1,  "TAB",   "1MG"),
    ("DOMEL SUSP 60ML",                  "Barrett",       "F8252",     "2029-10-01", Decimal("85.00"),   10, "SUSP",  "60ML"),
    ("FEBROL 120ML SUSP 60ML",           "Barrett",       "F6948",     "2028-06-01", Decimal("56.10"),   10, "SUSP",  "120ML"),
    ("FEBROL DS SUSP 60ML",              "Barrett",       "F8275",     "2028-07-01", Decimal("110.00"),  10, "SUSP",  "60ML"),
    ("GIDEX 10R TAB 10S",                "Barrett",       "F9016",     "2029-01-01", Decimal("97.75"),   11, "TAB",   "10R"),
    ("GIDEX SOLUTION 60ML",              "Barrett",       "F8116",     "2028-08-01", Decimal("97.75"),   6,  "SOLN",  "60ML"),
    ("MUCOPRAL EXPECTORANT SYRUP 60ML",  "Barrett",       "F6660",     "2029-12-01", Decimal("85.00"),   4,  "SYP",   "60ML"),
    ("SEBT SOM TAB 10S",                 "Barrett",       "F8013",     "2028-08-01", Decimal("382.50"),  3,  "TAB",   ""),

    # ── Barrett Hodgson second block ──────────────────────────────────────────
    ("CYCIN 500MG TAB 10S",              "Barrett",       "SCY327",    "2029-07-01", Decimal("391.00"),  3,  "TAB",   "500MG"),
    ("EBAK 10MG TAB 10S",                "Barrett",       "SE8291",    "2029-04-01", Decimal("143.28"),  2,  "TAB",   "10MG"),
]


class Command(BaseCommand):
    help = "Load Ali Hajvery Pharma invoice 0043232 — Page 1 (49 products)"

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
                        f"Ali Hajvery Pharma Invoice 0043232 | "
                        f"Sale Order: 0028634 | DSS ID: 0001539 | "
                        f"Customer: DR NIAZ AHMED / 2628 Mandi Ahmad Abad | "
                        f"Date: {INVOICE_DATE} | "
                        f"Booking Man: Sherzaman 03137733514 | "
                        f"Delivery Man: Ahsan Ali Khan"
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
                    "notes":          "Auto-imported from Ali Hajvery Pharma invoice 0043232",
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
                        f"Ali Hajvery Pharma Invoice 0043232"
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
                    reason="Ali Hajvery Pharma Invoice 0043232",
                    reference_type="goods_receipt",
                    reference_id=gr.id,
                    idempotency_key=f"ahp0043232:{variant.id}",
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
                    f"\n✓ Ali Hajvery Pharma invoice loaded!"
                    f"\n  Added    : {added} products"
                    f"\n  Skipped  : {skipped} duplicates"
                    f"\n  TP total : Rs {total_cost:,.2f}"
                    f"\n  PO       : {PO_NUMBER}"
                    f"\n  GR       : {GR_NUMBER}"
                    f"\n\nPages 2-4 can be loaded via load_ali_hajvery_p2 when available."
                ))
