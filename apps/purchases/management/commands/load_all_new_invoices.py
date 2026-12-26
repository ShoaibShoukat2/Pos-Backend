"""
Management command to load 8 supplier invoices in one atomic transaction.

Usage:
    python manage.py load_all_new_invoices --email owner@example.com
    python manage.py load_all_new_invoices --email owner@example.com --dry-run

Invoices loaded
---------------
1.  Al-Madina Surgical Traders  #24418      23/11/2026  Rs 14,720.00
2.  Rasheed Pharmacy            #172233     21/11/2026  Rs 62,742.00
3.  Ali Gohar & Company         #00768754   23/12/2026  Rs  4,855.56
4.  UDL Distribution            #772756     10/12/2026  Rs  2,531.00
5.  Prime Medicine Company      #112977     22/11/2026  Rs 17,038.00
6.  Premier Sales (Pvt) Ltd     #25595      05/12/2026  (Page 2 of 3)
7.  NR Pharma                   #10218      23/11/2026  Rs 15,014.53
8.  NTM Distributor             #118289SLS  20/11/2026  Rs 11,569.00
"""
import datetime
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model

User = get_user_model()

# ── Invoice 1: Al-Madina Surgical Traders ─────────────────────────────────────
PO_AMST  = "PO-AMST-24418"
GR_AMST  = "GR-AMST-24418"

SUPPLIER_AMST = {
    "name":           "Al-Madina Surgical Traders",
    "phone":          "0301-2672710 / 0337-7111097",
    "address":        "Opposite THQ Hospital, Kasur Road, Depalpur",
    "tax_number":     "3330297391527",
    "license_no":     "02-355-0029-119340D",
    "notes":          "Surgical supplier. DSL: 02-355-0029-119340D. Customer: AL SHIFA P/M, Mandi-Ahmadabad, Code: 0410, Area 1.",
}

INVOICE_DATE_AMST = datetime.date(2026, 11, 23)
POSTED_AT_AMST    = datetime.datetime(2026, 11, 23, 0, 0, 0, tzinfo=datetime.timezone.utc)
NET_PAYABLE_AMST  = Decimal("14720.00")

MEDICINES_AMST = [
    # (name, manufacturer, batch_no, expiry_str, rate, qty, dosage_form, strength)
    ("BP 407 METER DIG CERTEZA",    "Various", "",  "2028-01-01", Decimal("4500.00"),  1,  "DEVICE",     ""),
    ("BREAST PUMP MEDX",            "Various", "",  "2028-01-01", Decimal("115.00"),   12, "DEVICE",     ""),
    ("CORD CLAMP VICE CARE",        "Various", "",  "2028-01-01", Decimal("10.00"),    50, "SURGICAL",   ""),
    ("EXAMI GLOVES BLUE",           "Various", "",  "2028-01-01", Decimal("1250.00"),  1,  "GLOVES",     "1x100"),
    ("EXAMINATION GLOVES SENIOR L", "Various", "",  "2028-01-01", Decimal("1100.00"),  1,  "GLOVES",     "1x100"),
    ("ECG ROLL SAFETY 80MM",        "Various", "",  "2028-01-01", Decimal("180.00"),   5,  "CONSUMABLE", "80MM"),
    ("EUSOL SLOUTION",              "Various", "",  "2028-01-01", Decimal("230.00"),   4,  "SOLN",       ""),
    ("EXAM GLOVES BLACK",           "Various", "",  "2028-01-01", Decimal("130.00"),   2,  "GLOVES",     ""),
    ("SCISSORS",                    "Various", "",  "2028-01-01", Decimal("180.00"),   12, "SURGICAL",   ""),
    ("BABY SUCTION BULB MAXMED",    "Various", "",  "2028-01-01", Decimal("450.00"),   1,  "DEVICE",     ""),
    ("SANITIZER 500ML GELL",        "Various", "",  "2028-01-01", Decimal("450.00"),   1,  "SOLN",       "500ML"),
]

# ── Invoice 2: Rasheed Pharmacy ───────────────────────────────────────────────
PO_RP  = "PO-RP-172233"
GR_RP  = "GR-RP-172233"

SUPPLIER_RP = {
    "name":           "Rasheed Pharmacy",
    "phone":          "040-4550561",
    "email":          "rasheedpharmacy0@gmail.com",
    "address":        "30/W, Scheme#2, Farid Town, Sahiwal",
    "tax_number":     "3553299-8",
    "license_no":     "02-367-0154-02782D",
    "notes":          "WhatsApp: 0326-7066786. Salesman: INAAM. Customer: DR NIAZ (OKARA), Code 036.",
}

INVOICE_DATE_RP = datetime.date(2026, 11, 21)
POSTED_AT_RP    = datetime.datetime(2026, 11, 21, 15, 15, 0, tzinfo=datetime.timezone.utc)
NET_PAYABLE_RP  = Decimal("62742.00")

MEDICINES_RP = [
    ("AZITHADVAN CAP 250MG",  "Advanced Pharma", "753C",    "2028-08-01", Decimal("431.80"),  15, "CAP",  "250MG"),
    ("REXICAM TAB 20MG",      "Advanced Pharma", "748T",    "2028-07-01", Decimal("335.75"),  15, "TAB",  "20MG"),
    ("CEFIXMA CAP 400MG",     "Advanced Pharma", "746C",    "2028-07-01", Decimal("464.95"),  10, "CAP",  "400MG"),
    ("CEFIXMA SUSP",          "Advanced Pharma", "528DS",   "2028-08-01", Decimal("254.15"),  3,  "SUSP", "30ML"),
    ("CITALEX TAB 10MG",      "Advanced Pharma", "734T",    "2028-07-01", Decimal("913.75"),  15, "TAB",  "10MG"),
    ("CITRA K",               "Advanced Pharma", "CK-002",  "2028-09-01", Decimal("250.75"),  20, "TAB",  ""),
    ("COSLAX SYP",            "Advanced Pharma", "2610-01", "2028-09-01", Decimal("250.75"),  20, "SYP",  "120ML"),
    ("COSMO D CAP",           "Advanced Pharma", "CDS-015", "2028-09-01", Decimal("505.75"),  10, "CAP",  ""),
    ("GIBIL CAP",             "Advanced Pharma", "022",     "2028-09-01", Decimal("382.50"),  10, "CAP",  ""),
    ("GINCOS SYP",            "Advanced Pharma", "2605-01", "2027-11-01", Decimal("314.50"),  3,  "SYP",  "120ML"),
    ("PROTAK TAB 50MG",       "Advanced Pharma", "747T",    "2028-06-01", Decimal("246.50"),  10, "TAB",  "50MG"),
    ("SILBERG SYP",           "Advanced Pharma", "2608-01", "2028-07-01", Decimal("412.25"),  10, "SYP",  "120ML"),
    ("SULBACADVAN 1GM",       "Advanced Pharma", "754DI",   "2028-07-01", Decimal("263.50"),  10, "INJ",  "1GM"),
    ("WELRUS TAB 10MG",       "Advanced Pharma", "638",     "2028-09-01", Decimal("0.00"),    10, "TAB",  "10MG"),
]

# ── Invoice 3: Ali Gohar & Company ────────────────────────────────────────────
PO_AGC  = "PO-AGC-00768754"
GR_AGC  = "GR-AGC-00768754"

SUPPLIER_AGC = {
    "name":           "Ali Gohar & Company (Pvt) Ltd",
    "phone":          "040-4501001",
    "address":        "House No 192, Al-Haseeb Town, Arif Wala Road, Sahiwal",
    "tax_number":     "0709567-8",
    "license_no":     "02-367-0154-101271D",
    "notes": (
        "Sales Tax Reg: 12-00-3300-091-55. License Validity: 04-01-2028. "
        "Customer: DR NIAZ AHMAD, Pull Bazaar Mandi Ahmadabad. Order: 89496704. "
        "Salesman: Mr Muhammad Amin (0021). Delivery: Adnan Sarfraz (0076)."
    ),
}

INVOICE_DATE_AGC = datetime.date(2026, 12, 23)
POSTED_AT_AGC    = datetime.datetime(2026, 12, 23, 0, 0, 0, tzinfo=datetime.timezone.utc)
NET_PAYABLE_AGC  = Decimal("4855.56")

MEDICINES_AGC = [
    ("HUMULIN 70/30 MIX INJ 10ML 100IU", "Eli Lilly/Novo", "A0070148", "2029-07-01", Decimal("1413.55"), 2, "INJ", "70/30 100IU"),
    ("BREXIN TABS 20MG 30S",             "Pfizer",         "CH8G",     "2028-08-01", Decimal("1002.15"), 2, "TAB", "20MG"),
]

# ── Invoice 4: UDL Distribution ───────────────────────────────────────────────
PO_UDL  = "PO-UDL-772756"
GR_UDL  = "GR-UDL-772756"

SUPPLIER_UDL = {
    "name":       "UDL Distribution (Pvt) Ltd",
    "phone":      "(040) 2035602",
    "address":    "133-C, Small Industrial Estate, Sahiwal",
    "tax_number": "1330170-5",
    "notes": (
        "STN: 12-00-3000-497-82. DC No: 30182. "
        "Rep: Umar Hassan (4725/10654). Booker: Husnain Ali (4549/10455). "
        "Belt: Okara 2 - Mandi Ahmed Abad."
    ),
}

INVOICE_DATE_UDL = datetime.date(2026, 12, 10)
POSTED_AT_UDL    = datetime.datetime(2026, 12, 10, 0, 0, 0, tzinfo=datetime.timezone.utc)
NET_PAYABLE_UDL  = Decimal("2531.00")

MEDICINES_UDL = [
    ("INDERAL TAB 10MG 50S",          "LCI Pakistan", "D504",   "2028-01-01", Decimal("147.74"),  1, "TAB",  "10MG"),
    ("INDERAL TAB 10MG 50S B2",       "LCI Pakistan", "F4504",  "2028-01-01", Decimal("147.74"),  1, "TAB",  "10MG"),
    ("INDERAL TAB 40MG 50S",          "LCI Pakistan", "F8F134", "2028-01-01", Decimal("268.60"),  1, "TAB",  "40MG"),
    ("OPTOPRED SUSP 5ML",             "Sant Pharma",  "F924",   "2028-01-01", Decimal("106.21"),  3, "SUSP", "5ML"),
    ("DEXOFLOKON OPHTHALMIC SUSP 5ML","Sant Pharma",  "B221",   "2028-01-01", Decimal("265.63"),  3, "SUSP", "5ML"),
    ("DERAFOR EAR DROPS 5ML",         "Sant Pharma",  "B214",   "2028-01-01", Decimal("204.37"),  3, "DROP", "5ML"),
    ("CLINACIN GEL 10GM",             "Sant Pharma",  "C7133",  "2028-01-01", Decimal("225.25"),  1, "GEL",  "10GM"),
]

# ── Invoice 5: Prime Medicine Company ─────────────────────────────────────────
PO_PMC  = "PO-PMC-112977"
GR_PMC  = "GR-PMC-112977"

SUPPLIER_PMC = {
    "name":       "Prime Medicine Company",
    "phone":      "0313-4040000",
    "email":      "primeokara@gmail.com",
    "address":    "144-Rehmat Ullah Town, Street No 03, Faisalabad Road, Near The Knowledge School System Okara",
    "tax_number": "9449068-4",
    "license_no": "02-355-0028-97613D",
    "notes": (
        "WhatsApp: 0313-4040000. Salesman: TALHA. Summary #: 2974. "
        "Customer: DR NIAZ AHMED MANDI #622833, Baserpur-Hujra-Mandi Ahmadabad."
    ),
}

INVOICE_DATE_PMC = datetime.date(2026, 11, 22)
POSTED_AT_PMC    = datetime.datetime(2026, 11, 22, 14, 0, 0, tzinfo=datetime.timezone.utc)
NET_PAYABLE_PMC  = Decimal("17038.00")

MEDICINES_PMC = [
    ("MEIJI FM-T S",          "Global Brands",    "9360000001", "2028-01-01", Decimal("1981.17"), 3,   "POWDER", "400GM"),
    ("MEIJI PRE",             "Global Brands",    "9360000034", "2028-01-01", Decimal("1663.55"), 2,   "POWDER", "400GM"),
    ("CLIMED V VAGINAL CREAM","Medera Pharma",    "035",        "2028-06-01", Decimal("246.00"),  3,   "CREAM",  "40G"),
    ("ARNIL 75MG TAB",        "Metier",           "057G24",     "2027-07-01", Decimal("72.00"),   10,  "TAB",    "75MG"),
    ("ARNIL-P TAB",           "Metier",           "015G26",     "2028-07-01", Decimal("50.00"),   10,  "TAB",    ""),
    ("PHLOGIN 20MG GEL",      "Metier",           "13F26",      "2029-06-01", Decimal("74.00"),   6,   "GEL",    "20MG"),
    ("HEALTHCARE 20ML SET",   "Sayyad Healthcare","IVS0087",    "2031-06-01", Decimal("35.00"),   100, "SET",    "20ML"),
]

# ── Invoice 6: Premier Sales (Pvt) Ltd ────────────────────────────────────────
PO_PSL  = "PO-PSL-25595"
GR_PSL  = "GR-PSL-25595"

SUPPLIER_PSL = {
    "name":       "Premier Sales (Pvt) Ltd",
    "phone":      "0333-9920996",
    "address":    "Ground Floor, Plot No. 923/372, 56/2L, Safder Gahfoor, Karmanwala Town, Near Grand Season Marriage Hall, GT Road Okara",
    "tax_number": "6925517-8",
    "notes": (
        "STRN: 32-77-8761-961-85. S.Rep: 12 Muhammad Nadeem. S.Man: 11 Zafar Iqbal. "
        "Supply Id: 1338-20595-1. Customer: DR NIAZ AHMED, Pull Bazar Mandi Ahmad Abad. "
        "Invoice 25595, Page 2 of 3."
    ),
}

INVOICE_DATE_PSL = datetime.date(2026, 12, 5)
POSTED_AT_PSL    = datetime.datetime(2026, 12, 5, 17, 30, 0, tzinfo=datetime.timezone.utc)
NET_PAYABLE_PSL  = Decimal("0.00")  # Page 2 of 3 — total not fully available

MEDICINES_PSL = [
    ("ANSAID 100MG TABLETS 30S",      "LCI Pakistan",  "261P081", "2029-07-01", Decimal("459.00"),  4, "TAB",  "100MG"),
    ("PONSTAN FORTE 500MG TAB 200S",  "LCI Pakistan",  "265P322", "2031-08-01", Decimal("1241.00"), 1, "TAB",  "500MG"),
    ("ATENDM 10MG TABLET 20S",        "Ferozsons",     "261482",  "2031-09-01", Decimal("259.37"),  3, "TAB",  "10MG"),
    ("ATENDM 50MG TABLETS 14S",       "Ferozsons",     "261182",  "2031-06-01", Decimal("118.96"),  7, "TAB",  "50MG"),
    ("ATENDM 100MG TABLETS 10S",      "Ferozsons",     "261779",  "2029-09-01", Decimal("238.00"),  1, "TAB",  "100MG"),
    ("ATENVIR 75MG NEBULISER SOL 10S","Creesi Pharma", "1281604", "2028-05-01", Decimal("1369.35"), 1, "SOLN", "75MG"),
    ("AIRTAL 100MG TABLETS 15S",      "Curexa Health", "262691",  "2030-03-01", Decimal("339.41"),  4, "TAB",  "100MG"),
    ("TEES OREC FORTE",               "Curexa Health", "261544",  "2028-05-01", Decimal("255.00"),  1, "TAB",  "FORTE"),
]

# ── Invoice 7: NR Pharma ──────────────────────────────────────────────────────
PO_NRP  = "PO-NRP-10218"
GR_NRP  = "GR-NRP-10218"

SUPPLIER_NRP = {
    "name":       "NR Pharma",
    "phone":      "03089199149",
    "address":    "Ratta Khana Road Depalpur",
    "license_no": "02-355-0029-11955ID",
    "notes": (
        "Salesman: Muhammad Nasir. "
        "Customer: AL SHIFA MEDICAL STORE #408, Mandi Ahmad Abad. "
        "Licence: 02-355-0029-90353M. G.Total: 15,014.53."
    ),
}

INVOICE_DATE_NRP = datetime.date(2026, 11, 23)
POSTED_AT_NRP    = datetime.datetime(2026, 11, 23, 0, 0, 0, tzinfo=datetime.timezone.utc)
NET_PAYABLE_NRP  = Decimal("15014.53")

MEDICINES_NRP = [
    ("LAKTUS CARE",      "NR Pharma", "SLL-26425", "2027-12-22", Decimal("920.00"),  5,  "POWDER", "200GM"),
    ("PEDROL SYRUP",     "NR Pharma", "S-473",     "2029-01-01", Decimal("53.51"),   15, "SYP",    ""),
    ("FURAMID SYRUP",    "NR Pharma", "S-465",     "2028-09-01", Decimal("85.00"),   10, "SYP",    ""),
    ("VEFLOX D EYE DROPS","NR Pharma","615806",    "2028-06-01", Decimal("187.00"),  2,  "DROP",   ""),
    ("VEFLOX EYE DROPS", "NR Pharma", "605403",    "2028-06-01", Decimal("119.00"),  2,  "DROP",   ""),
    ("SPASFON INJ",      "NR Pharma", "H14694",    "2030-07-08", Decimal("1477.30"), 1,  "INJ",    "1x6"),
    ("OCUMOX EYE DROPS", "NR Pharma", "CD0089",    "2027-06-01", Decimal("323.00"),  1,  "DROP",   ""),
    ("LIGNOCIP EAR DROPS","NR Pharma","ET0174",    "2028-06-01", Decimal("212.50"),  1,  "DROP",   ""),
    ("LAKTUS 1 MILK",    "NR Pharma", "S1-26572",  "2028-03-30", Decimal("893.00"),  10, "POWDER", "200GM"),
]

# ── Invoice 8: NTM Distributor ────────────────────────────────────────────────
PO_NTM  = "PO-NTM-118289SLS"
GR_NTM  = "GR-NTM-118289SLS"

SUPPLIER_NTM = {
    "name":    "NTM Distributor",
    "phone":   "0321-6968153",
    "address": "Mandi Ahmad Abad",
    "notes": (
        "Contact: Rao Nabeel Azeemi. Bill #: 10550. Invoice #: 118289SLS. "
        "Software: Click and Get Solution. Customer: AL SHIFA M/S, Mandi Ahmad Abad."
    ),
}

INVOICE_DATE_NTM = datetime.date(2026, 11, 20)
POSTED_AT_NTM    = datetime.datetime(2026, 11, 20, 0, 0, 0, tzinfo=datetime.timezone.utc)
NET_PAYABLE_NTM  = Decimal("11569.00")

MEDICINES_NTM = [
    ("10CC SKY",              "NTM",     "00",    "2028-01-01", Decimal("9.70"),   200, "CONSUMABLE", "10CC"),
    ("CERELAC RICE 175GM",    "Nestle",  "***",   "2028-01-01", Decimal("454.00"), 3,   "POWDER",     "175GM"),
    ("CERELAC 3F 175GM",      "Nestle",  "000",   "2028-01-01", Decimal("454.00"), 3,   "POWDER",     "175GM"),
    ("CERELAC RED FRUIT 175MG","Nestle", "**",    "2028-01-01", Decimal("542.00"), 3,   "POWDER",     "175GM"),
    ("CERELAC STRAW 200GM",   "Nestle",  "000",   "2028-01-01", Decimal("542.00"), 3,   "POWDER",     "200GM"),
    ("CERELAC WHEAT 175GM",   "Nestle",  "***",   "2028-01-01", Decimal("455.00"), 3,   "POWDER",     "175GM"),
    ("CERIDAL 100S 10MG TAB", "Various", "24",    "2028-01-01", Decimal("165.00"), 2,   "TAB",        "10MG"),
    ("EPLOPOT 50MG TAB",      "Various", "BL031", "2028-01-01", Decimal("35.00"),  10,  "TAB",        "50MG"),
    ("EPLOPOT 75MG TAB",      "Various", "PE110", "2028-01-01", Decimal("37.00"),  10,  "TAB",        "75MG"),
    ("GENBET 15GM CREAM",     "Various", "19M03", "2028-01-01", Decimal("65.00"),  5,   "CREAM",      "15GM"),
    ("OMEGA 20MG CAP",        "Various", "9D147", "2028-01-01", Decimal("331.50"), 2,   "CAP",        "20MG"),
    ("TOMADOL-P TAB",         "Various", "9K143", "2028-01-01", Decimal("70.00"),  5,   "TAB",        ""),
]


# ── Helpers ───────────────────────────────────────────────────────────────────

def _make_sku(name: str) -> str:
    """Convert a product name to a normalised SKU fragment (max 30 chars)."""
    return name.upper().replace(" ", "-")[:30]


def _selling_price(cost: Decimal) -> Decimal:
    if cost <= Decimal("0"):
        return Decimal("0.00")
    return (cost * Decimal("1.15")).quantize(Decimal("0.01"))


class Command(BaseCommand):
    help = "Load 8 supplier invoices into the system in a single atomic transaction"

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

    def handle(self, *args, **options):  # noqa: C901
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

        grand_added   = 0
        grand_skipped = 0

        with transaction.atomic():

            branch = shop_branch(business)
            if not branch:
                raise CommandError("No branch found for this business.")

            # ── Shared categories & unit ──────────────────────────────────────
            cat_pharma, _   = Category.objects.get_or_create(
                business=business, name="Pharmaceuticals"
            )
            cat_surgical, _ = Category.objects.get_or_create(
                business=business, name="Surgical Supplies"
            )

            unit = (
                Unit.objects.filter(business=business, short_code__iexact="pcs").first()
                or Unit.objects.filter(business=business).first()
            )
            if not unit:
                unit = Unit.objects.create(
                    business=business, name="Pieces", short_code="pcs"
                )

            # ── Inner helper ──────────────────────────────────────────────────
            def load_invoice(
                label, supplier_data, po_number, gr_number,
                invoice_date, posted_at, net_payable,
                medicines, category, invoice_ref,
            ):
                """
                Process one invoice: create/update supplier, PO, GR, products.
                Returns (added, skipped) counts.
                """
                self.stdout.write(f"\n{'─' * 60}")
                self.stdout.write(f"  Invoice : {label}")

                # Supplier
                sup_name = supplier_data["name"]
                sup_defaults = {k: v for k, v in supplier_data.items() if k != "name"}
                supplier, sup_created = Supplier.objects.get_or_create(
                    business=business,
                    name=sup_name,
                    defaults=sup_defaults,
                )
                if not sup_created:
                    for field, value in sup_defaults.items():
                        setattr(supplier, field, value)
                    supplier.save()
                self.stdout.write(
                    f"  Supplier : {sup_name} "
                    f"({'created' if sup_created else 'updated'})"
                )

                # Purchase Order
                po, po_created = PurchaseOrder.objects.get_or_create(
                    business=business,
                    number=po_number,
                    defaults={
                        "supplier":      supplier,
                        "branch":        branch,
                        "status":        PurchaseOrder.Status.ORDERED,
                        "notes":         f"Auto-imported from {label}",
                        "expected_date": invoice_date,
                        "created_by":    owner,
                    },
                )
                self.stdout.write(
                    f"  PO       : {po_number} "
                    f"({'created' if po_created else 'already exists'})"
                )

                # Goods Receipt
                gr, gr_created = GoodsReceipt.objects.get_or_create(
                    business=business,
                    number=gr_number,
                    defaults={
                        "supplier":       supplier,
                        "branch":         branch,
                        "purchase_order": po,
                        "status":         GoodsReceipt.Status.POSTED,
                        "notes":          f"Auto-imported from {label}",
                        "posted_at":      posted_at,
                        "created_by":     owner,
                    },
                )
                self.stdout.write(
                    f"  GR       : {gr_number} "
                    f"({'created' if gr_created else 'already exists'})"
                )

                seen_skus: dict[str, int] = {}
                added      = 0
                skipped    = 0
                total_cost = Decimal("0")

                for (name, manufacturer, batch_no, expiry_str,
                     tp_rate, qty, dosage_form, strength) in medicines:

                    brand, _ = Brand.objects.get_or_create(
                        business=business, name=manufacturer
                    )

                    base_sku = _make_sku(name)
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

                    sp = _selling_price(tp_rate)
                    expiry_date = datetime.date.fromisoformat(expiry_str)

                    product = Product.objects.create(
                        business=business,
                        name=name,
                        sku=sku,
                        description=(
                            f"Batch: {batch_no} | Mfr: {manufacturer} | {label}"
                        ),
                        brand=brand,
                        category=category,
                        unit=unit,
                        cost_price=tp_rate,
                        selling_price=sp,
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
                        selling_price=sp,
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
                        reason=f"{label}",
                        reference_type="goods_receipt",
                        reference_id=gr.id,
                        idempotency_key=f"{invoice_ref}:{variant.id}",
                    )

                    self.stdout.write(
                        f"  {'[dry] ' if dry_run else ''}+ {name} | "
                        f"[{manufacturer}] SKU: {sku} | Batch: {batch_no} | "
                        f"Exp: {expiry_str} | Rs {tp_rate} × {qty} = {line_total}"
                    )
                    added += 1

                # Payable
                if added > 0 and not dry_run and gr_created and net_payable > 0:
                    SupplierPayable.objects.get_or_create(
                        business=business,
                        goods_receipt=gr,
                        defaults={
                            "supplier":    supplier,
                            "amount":      net_payable,
                            "paid_amount": Decimal("0"),
                            "status":      SupplierPayable.Status.OPEN,
                        },
                    )
                    po.status = PurchaseOrder.Status.RECEIVED
                    po.save(update_fields=["status"])

                self.stdout.write(
                    f"  Result   : added={added}, skipped={skipped}, "
                    f"TP total=Rs {total_cost:,.2f}, payable=Rs {net_payable:,.2f}"
                )
                return added, skipped

            # ══════════════════════════════════════════════════════════════════
            # Process each invoice
            # ══════════════════════════════════════════════════════════════════

            # 1 — Al-Madina Surgical Traders
            a, s = load_invoice(
                label        = "Al-Madina Surgical Traders Invoice 24418",
                supplier_data= SUPPLIER_AMST,
                po_number    = PO_AMST,
                gr_number    = GR_AMST,
                invoice_date = INVOICE_DATE_AMST,
                posted_at    = POSTED_AT_AMST,
                net_payable  = NET_PAYABLE_AMST,
                medicines    = MEDICINES_AMST,
                category     = cat_surgical,
                invoice_ref  = "amst24418",
            )
            grand_added += a; grand_skipped += s

            # 2 — Rasheed Pharmacy
            a, s = load_invoice(
                label        = "Rasheed Pharmacy Invoice 172233",
                supplier_data= SUPPLIER_RP,
                po_number    = PO_RP,
                gr_number    = GR_RP,
                invoice_date = INVOICE_DATE_RP,
                posted_at    = POSTED_AT_RP,
                net_payable  = NET_PAYABLE_RP,
                medicines    = MEDICINES_RP,
                category     = cat_pharma,
                invoice_ref  = "rp172233",
            )
            grand_added += a; grand_skipped += s

            # 3 — Ali Gohar & Company
            a, s = load_invoice(
                label        = "Ali Gohar & Company Invoice 00768754",
                supplier_data= SUPPLIER_AGC,
                po_number    = PO_AGC,
                gr_number    = GR_AGC,
                invoice_date = INVOICE_DATE_AGC,
                posted_at    = POSTED_AT_AGC,
                net_payable  = NET_PAYABLE_AGC,
                medicines    = MEDICINES_AGC,
                category     = cat_pharma,
                invoice_ref  = "agc768754",
            )
            grand_added += a; grand_skipped += s

            # 4 — UDL Distribution
            a, s = load_invoice(
                label        = "UDL Distribution Invoice 772756",
                supplier_data= SUPPLIER_UDL,
                po_number    = PO_UDL,
                gr_number    = GR_UDL,
                invoice_date = INVOICE_DATE_UDL,
                posted_at    = POSTED_AT_UDL,
                net_payable  = NET_PAYABLE_UDL,
                medicines    = MEDICINES_UDL,
                category     = cat_pharma,
                invoice_ref  = "udl772756",
            )
            grand_added += a; grand_skipped += s

            # 5 — Prime Medicine Company
            a, s = load_invoice(
                label        = "Prime Medicine Company Invoice 112977",
                supplier_data= SUPPLIER_PMC,
                po_number    = PO_PMC,
                gr_number    = GR_PMC,
                invoice_date = INVOICE_DATE_PMC,
                posted_at    = POSTED_AT_PMC,
                net_payable  = NET_PAYABLE_PMC,
                medicines    = MEDICINES_PMC,
                category     = cat_pharma,
                invoice_ref  = "pmc112977",
            )
            grand_added += a; grand_skipped += s

            # 6 — Premier Sales (Pvt) Ltd
            a, s = load_invoice(
                label        = "Premier Sales (Pvt) Ltd Invoice 25595 (Page 2)",
                supplier_data= SUPPLIER_PSL,
                po_number    = PO_PSL,
                gr_number    = GR_PSL,
                invoice_date = INVOICE_DATE_PSL,
                posted_at    = POSTED_AT_PSL,
                net_payable  = NET_PAYABLE_PSL,
                medicines    = MEDICINES_PSL,
                category     = cat_pharma,
                invoice_ref  = "psl25595",
            )
            grand_added += a; grand_skipped += s

            # 7 — NR Pharma
            a, s = load_invoice(
                label        = "NR Pharma Invoice 10218",
                supplier_data= SUPPLIER_NRP,
                po_number    = PO_NRP,
                gr_number    = GR_NRP,
                invoice_date = INVOICE_DATE_NRP,
                posted_at    = POSTED_AT_NRP,
                net_payable  = NET_PAYABLE_NRP,
                medicines    = MEDICINES_NRP,
                category     = cat_pharma,
                invoice_ref  = "nrp10218",
            )
            grand_added += a; grand_skipped += s

            # 8 — NTM Distributor
            a, s = load_invoice(
                label        = "NTM Distributor Invoice 118289SLS",
                supplier_data= SUPPLIER_NTM,
                po_number    = PO_NTM,
                gr_number    = GR_NTM,
                invoice_date = INVOICE_DATE_NTM,
                posted_at    = POSTED_AT_NTM,
                net_payable  = NET_PAYABLE_NTM,
                medicines    = MEDICINES_NTM,
                category     = cat_pharma,
                invoice_ref  = "ntm118289sls",
            )
            grand_added += a; grand_skipped += s

            # ── Rollback on dry-run ───────────────────────────────────────────
            if dry_run:
                transaction.set_rollback(True)

        # ── Grand summary ─────────────────────────────────────────────────────
        if dry_run:
            self.stdout.write(self.style.WARNING(
                f"\n{'═' * 60}"
                f"\nDRY RUN complete."
                f"\n  Invoices processed : 8"
                f"\n  Would add          : {grand_added} products"
                f"\n  Would skip         : {grand_skipped} duplicates"
            ))
        else:
            self.stdout.write(self.style.SUCCESS(
                f"\n{'═' * 60}"
                f"\n✓ All invoices loaded!"
                f"\n  Invoices processed : 8"
                f"\n  Total added        : {grand_added} products"
                f"\n  Total skipped      : {grand_skipped} duplicates"
            ))
