"""
Management command to load 8 supplier invoices in one shot.

Usage:
    python manage.py load_all_new_invoices --email owner@example.com
    python manage.py load_all_new_invoices --email owner@example.com --dry-run

Invoices covered:
  1. Al-Madina Surgical Traders     #24418        23/11/2026
  2. Rasheed Pharmacy               #172233       21/11/2026
  3. Ali Gohar & Company (Pvt) Ltd  #00768754     23/12/2026
  4. UDL Distribution (Pvt) Ltd     #772756       10/12/2026
  5. Prime Medicine Company         #112977       22/11/2026
  6. Premier Sales (Pvt) Ltd        #25595 p2     05/12/2026
  7. NR Pharma                      #10218        23/11/2026
  8. NTM Distributor                #118289SLS    20/11/2026
"""
import datetime
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model

User = get_user_model()

# ---------------------------------------------------------------------------
# INVOICE 1 — Al-Madina Surgical Traders
# ---------------------------------------------------------------------------
INV1 = {
    "supplier": {
        "name":           "Al-Madina Surgical Traders",
        "phone":          "0301-2672710 / 0337-7111097",
        "email":          "",
        "address":        "Opposite THQ Hospital, Kasur Road, Depalpur",
        "city":           "Depalpur",
        "tax_number":     "3330297391527",
        "license_no":     "02-355-0029-119340D",
        "company_code":   "24418",
        "website":        "",
        "salesman_name":  "",
        "salesman_phone": "",
        "notes":          "Surgical & Medical Supplies Distributor.",
    },
    "po": "PO-AMST-24418",
    "gr": "GR-AMST-24418",
    "date": datetime.date(2026, 11, 23),
    "posted_at": datetime.datetime(2026, 11, 23, 12, 35, 0, tzinfo=datetime.timezone.utc),
    "net_payable": Decimal("14720.00"),
    "category": "Surgical Supplies",
    "notes": "Al-Madina Surgical Traders Invoice 24418 | Customer: AL SHIFA P/M Code 0410 Mandi-Ahmadabad",
    "products": [
        # (name, manufacturer, batch, expiry, rate, qty, form, strength)
        ("BP 407 METER DIG CERTEZA",    "Various", "", "2028-01-01", Decimal("4500.00"), 1,  "DEVICE",     ""),
        ("BREAST PUMP MEDX",            "Various", "", "2028-01-01", Decimal("115.00"),  12, "DEVICE",     ""),
        ("CORD CLAMP VICE CARE",        "Various", "", "2028-01-01", Decimal("10.00"),   50, "SURGICAL",   ""),
        ("EXAMI GLOVES BLUE",           "Various", "", "2028-01-01", Decimal("1250.00"), 1,  "GLOVES",     "1x100"),
        ("EXAMINATION GLOVES SENIOR L", "Various", "", "2028-01-01", Decimal("1100.00"), 1,  "GLOVES",     "1x100"),
        ("ECG ROLL SAFETY 80MM",        "Various", "", "2028-01-01", Decimal("180.00"),  5,  "CONSUMABLE", "80MM"),
        ("EUSOL SOLUTION",              "Various", "", "2028-01-01", Decimal("230.00"),  4,  "SOLN",       ""),
        ("EXAM GLOVES BLACK",           "Various", "", "2028-01-01", Decimal("130.00"),  2,  "GLOVES",     ""),
        ("SCISSORS",                    "Various", "", "2028-01-01", Decimal("180.00"),  12, "SURGICAL",   ""),
        ("BABY SUCTION BULB MAXMED",    "Various", "", "2028-01-01", Decimal("450.00"),  1,  "DEVICE",     ""),
        ("SANITIZER 500ML GELL",        "Various", "", "2028-01-01", Decimal("450.00"),  1,  "SOLN",       "500ML"),
    ],
}

# ---------------------------------------------------------------------------
# INVOICE 2 — Rasheed Pharmacy
# ---------------------------------------------------------------------------
INV2 = {
    "supplier": {
        "name":           "Rasheed Pharmacy",
        "phone":          "040-4550561",
        "email":          "rasheedpharmacy0@gmail.com",
        "address":        "30/W, Scheme#2, Farid Town, Sahiwal",
        "city":           "Sahiwal",
        "tax_number":     "3553299-8",
        "license_no":     "02-367-0154-02782D",
        "company_code":   "172233",
        "website":        "",
        "salesman_name":  "Inaam",
        "salesman_phone": "0326-7066786",
        "notes":          "Pharmaceutical Distributor Sahiwal. WhatsApp: 0326-7066786.",
    },
    "po": "PO-RP-172233",
    "gr": "GR-RP-172233",
    "date": datetime.date(2026, 11, 21),
    "posted_at": datetime.datetime(2026, 11, 21, 15, 15, 0, tzinfo=datetime.timezone.utc),
    "net_payable": Decimal("62742.00"),
    "category": "Pharmaceuticals",
    "notes": "Rasheed Pharmacy Invoice 172233 | Customer: DR NIAZ (OKARA) #036 | Salesman: Inaam",
    "products": [
        ("AZITHADVAN CAP 250MG",   "Advanced Pharma", "753C",    "2028-08-01", Decimal("431.80"),  15, "CAP",  "250MG"),
        ("REXICAM TAB 20MG",       "Advanced Pharma", "748T",    "2028-07-01", Decimal("335.75"),  15, "TAB",  "20MG"),
        ("CEFIXMA CAP 400MG",      "Advanced Pharma", "746C",    "2028-07-01", Decimal("464.95"),  10, "CAP",  "400MG"),
        ("CEFIXMA SUSP",           "Advanced Pharma", "528DS",   "2028-08-01", Decimal("254.15"),  3,  "SUSP", "30ML"),
        ("CITALEX TAB 10MG",       "Advanced Pharma", "734T",    "2028-07-01", Decimal("913.75"),  15, "TAB",  "10MG"),
        ("CITRA K",                "Advanced Pharma", "CK-002",  "2028-09-01", Decimal("250.75"),  20, "TAB",  ""),
        ("COSLAX SYP",             "Advanced Pharma", "2610-01", "2028-09-01", Decimal("250.75"),  20, "SYP",  "120ML"),
        ("COSMO D CAP",            "Advanced Pharma", "CDS-015", "2028-09-01", Decimal("505.75"),  10, "CAP",  ""),
        ("GIBIL CAP",              "Advanced Pharma", "022",     "2028-09-01", Decimal("382.50"),  10, "CAP",  ""),
        ("GINCOS SYP",             "Advanced Pharma", "2605-01", "2027-11-01", Decimal("314.50"),  3,  "SYP",  "120ML"),
        ("PROTAK TAB 50MG",        "Advanced Pharma", "747T",    "2028-06-01", Decimal("246.50"),  10, "TAB",  "50MG"),
        ("SILBERG SYP",            "Advanced Pharma", "2608-01", "2028-07-01", Decimal("412.25"),  10, "SYP",  "120ML"),
        ("SULBACADVAN 1GM",        "Advanced Pharma", "754DI",   "2028-07-01", Decimal("263.50"),  10, "INJ",  "1GM"),
        ("WELRUS TAB 10MG",        "Advanced Pharma", "638",     "2028-09-01", Decimal("0.00"),    10, "TAB",  "10MG"),
    ],
}

# ---------------------------------------------------------------------------
# INVOICE 3 — Ali Gohar & Company (Pvt) Ltd
# ---------------------------------------------------------------------------
INV3 = {
    "supplier": {
        "name":           "Ali Gohar & Company (Pvt) Ltd",
        "phone":          "040-4501001",
        "email":          "",
        "address":        "House No 192, Al-Haseeb Town, Arif Wala Road, Sahiwal",
        "city":           "Sahiwal",
        "tax_number":     "0709567-8",
        "license_no":     "02-367-0154-101271D",
        "company_code":   "00768754",
        "website":        "",
        "salesman_name":  "Mr Muhammad Amin",
        "salesman_phone": "",
        "notes":          "Sales Tax Reg: 12-00-3300-091-55. License Validity: 04-01-2028. Delivery: Adnan Sarfraz (0076).",
    },
    "po": "PO-AGC-00768754",
    "gr": "GR-AGC-00768754",
    "date": datetime.date(2026, 12, 23),
    "posted_at": datetime.datetime(2026, 12, 23, 12, 0, 0, tzinfo=datetime.timezone.utc),
    "net_payable": Decimal("4855.56"),
    "category": "Pharmaceuticals",
    "notes": "Ali Gohar & Company Invoice 00768754 | Customer: DR NIAZ AHMAD #021835 C/O AL SHIFA | Advance Tax 236H: 24.16",
    "products": [
        ("HUMULIN 70/30 MIX INJ 10ML 100IU", "Eli Lilly",  "A0070148", "2029-07-01", Decimal("1413.55"), 2, "INJ", "70/30 100IU"),
        ("BREXIN TABS 20MG 30S",             "Pfizer",     "CH8G",     "2028-08-01", Decimal("1002.15"), 2, "TAB", "20MG"),
    ],
}

# ---------------------------------------------------------------------------
# INVOICE 4 — UDL Distribution (Pvt) Ltd
# ---------------------------------------------------------------------------
INV4 = {
    "supplier": {
        "name":           "UDL Distribution (Pvt) Ltd",
        "phone":          "(040) 2035602",
        "email":          "cares@udld.biz",
        "address":        "133-C, Small Industrial Estate, Sahiwal",
        "city":           "Sahiwal",
        "tax_number":     "1330170-5",
        "license_no":     "W.S. 02-367-0154-11889D",
        "company_code":   "772756",
        "website":        "udld.biz",
        "salesman_name":  "Umar Hassan",
        "salesman_phone": "0301-8282922",
        "notes":          "STN: 12-00-3000-497-82. Booker: Husnain Ali. WhatsApp: 0301-8282918.",
    },
    "po": "PO-UDL-772756",
    "gr": "GR-UDL-772756",
    "date": datetime.date(2026, 12, 10),
    "posted_at": datetime.datetime(2026, 12, 10, 12, 0, 0, tzinfo=datetime.timezone.utc),
    "net_payable": Decimal("2531.00"),
    "category": "Pharmaceuticals",
    "notes": "UDL Distribution Cash Memo 772756 | Customer: NIAZ AHMAD DR SWL-3161 Mandi Ahmadabad | DC No: 30182",
    "products": [
        ("INDERAL TAB 10MG 50S",          "LCI Pakistan", "D504",   "2028-01-01", Decimal("147.74"), 1, "TAB",  "10MG"),
        ("INDERAL TAB 10MG 50S",          "LCI Pakistan", "F4504",  "2028-01-01", Decimal("147.74"), 1, "TAB",  "10MG"),
        ("INDERAL TAB 40MG 50S",          "LCI Pakistan", "F8F134", "2028-01-01", Decimal("268.60"), 1, "TAB",  "40MG"),
        ("OPTOPRED SUSP 5ML",             "Sant Pharma",  "F924",   "2028-01-01", Decimal("106.21"), 3, "SUSP", "5ML"),
        ("DEXOFLOKON OPHTHALMIC SUSP 5ML","Sant Pharma",  "B221",   "2028-01-01", Decimal("265.63"), 3, "SUSP", "5ML"),
        ("DERAFOR EAR DROPS 5ML",         "Sant Pharma",  "B214",   "2028-01-01", Decimal("204.37"), 3, "DROP", "5ML"),
        ("CLINACIN GEL 10GM",             "Sant Pharma",  "C7133",  "2028-01-01", Decimal("225.25"), 1, "GEL",  "10GM"),
    ],
}

# ---------------------------------------------------------------------------
# INVOICE 5 — Prime Medicine Company
# ---------------------------------------------------------------------------
INV5 = {
    "supplier": {
        "name":           "Prime Medicine Company",
        "phone":          "0313-4040000",
        "email":          "primeokara@gmail.com",
        "address":        "144-Rehmat Ullah Town, Street 03, Faisalabad Road, Near Knowledge School System Okara",
        "city":           "Okara",
        "tax_number":     "9449068-4",
        "license_no":     "02-355-0028-97613D",
        "company_code":   "112977",
        "website":        "clicknet.biz",
        "salesman_name":  "Talha",
        "salesman_phone": "0313-4040000",
        "notes":          "Summary#: 2974. Prepared & Printed by: Mehwish.",
    },
    "po": "PO-PMC-112977",
    "gr": "GR-PMC-112977",
    "date": datetime.date(2026, 11, 22),
    "posted_at": datetime.datetime(2026, 11, 22, 14, 0, 0, tzinfo=datetime.timezone.utc),
    "net_payable": Decimal("17038.00"),
    "category": "Pharmaceuticals",
    "notes": "Prime Medicine Company Invoice 112977 | Customer: DR NIAZ AHMED MANDI #622833 | Sale Tax: 1780.93 | Adv Tax 236H: 84.77",
    "products": [
        ("MEIJI FM-T S",          "Global Brands",    "9360000001", "2028-01-01", Decimal("1981.17"), 3,   "POWDER", "400GM"),
        ("MEIJI PRE",             "Global Brands",    "9360000034", "2028-01-01", Decimal("1663.55"), 2,   "POWDER", "400GM"),
        ("CLIMED V VAGINAL CREAM","Medera Pharma",    "035",        "2028-06-01", Decimal("246.00"),  3,   "CREAM",  "40G"),
        ("ARNIL 75MG TAB",        "Metier",           "057G24",     "2027-07-01", Decimal("72.00"),   10,  "TAB",    "75MG"),
        ("ARNIL-P TAB",           "Metier",           "015G26",     "2028-07-01", Decimal("50.00"),   10,  "TAB",    ""),
        ("PHLOGIN 20MG GEL",      "Metier",           "13F26",      "2029-06-01", Decimal("74.00"),   6,   "GEL",    "20MG"),
        ("HEALTHCARE 20ML SET",   "Sayyad Healthcare","IVS0087",    "2031-06-01", Decimal("35.00"),   100, "SET",    "20ML"),
    ],
}

# ---------------------------------------------------------------------------
# INVOICE 6 — Premier Sales (Pvt) Ltd  (Page 2 of 3)
# ---------------------------------------------------------------------------
INV6 = {
    "supplier": {
        "name":           "Premier Sales (Pvt) Ltd",
        "phone":          "0333-9920996",
        "email":          "info@premiergroup.com",
        "address":        "Ground Floor Plot 923/372 56/2L, Safder Gahfoor, Karmanwala Town, GT Road Okara",
        "city":           "Okara",
        "tax_number":     "6925517-8",
        "license_no":     "STRN: 32-77-8761-961-85",
        "company_code":   "25595",
        "website":        "premiergroup.com",
        "salesman_name":  "Zafar Iqbal",
        "salesman_phone": "",
        "notes":          "S.Rep: Muhammad Nadeem. Head Office: Plot I-A/15 Sector 15 Korangi Industrial Area Karachi.",
    },
    "po": "PO-PSL-25595",
    "gr": "GR-PSL-25595",
    "date": datetime.date(2026, 12, 5),
    "posted_at": datetime.datetime(2026, 12, 5, 17, 30, 0, tzinfo=datetime.timezone.utc),
    "net_payable": Decimal("0.00"),
    "category": "Pharmaceuticals",
    "notes": "Premier Sales Invoice 25595 (Page 2 of 3) | Customer: DR NIAZ AHMED Pull Bazar Mandi Ahmad Abad | Supply Id: 1338-20595-1",
    "products": [
        ("ANSAID 100MG TABLETS 30S",       "LCI Pakistan",  "261P081", "2029-07-01", Decimal("459.00"),  4, "TAB",  "100MG"),
        ("PONSTAN FORTE 500MG TAB 200S",   "LCI Pakistan",  "265P322", "2031-08-01", Decimal("1241.00"), 1, "TAB",  "500MG"),
        ("ATENDM 10MG TABLET 20S",         "Ferozsons",     "261482",  "2031-09-01", Decimal("259.37"),  3, "TAB",  "10MG"),
        ("ATENDM 50MG TABLETS 14S",        "Ferozsons",     "261182",  "2031-06-01", Decimal("118.96"),  7, "TAB",  "50MG"),
        ("ATENDM 100MG TABLETS 10S",       "Ferozsons",     "261779",  "2029-09-01", Decimal("238.00"),  1, "TAB",  "100MG"),
        ("ATENVIR 75MG NEBULISER SOL 10S", "Creesi Pharma", "1281604", "2028-05-01", Decimal("1369.35"), 1, "SOLN", "75MG"),
        ("AIRTAL 100MG TABLETS 15S",       "Curexa Health", "262691",  "2030-03-01", Decimal("339.41"),  4, "TAB",  "100MG"),
        ("TEES OREC FORTE",                "Curexa Health", "261544",  "2028-05-01", Decimal("255.00"),  1, "TAB",  "FORTE"),
    ],
}

# ---------------------------------------------------------------------------
# INVOICE 7 — NR Pharma
# ---------------------------------------------------------------------------
INV7 = {
    "supplier": {
        "name":           "NR Pharma",
        "phone":          "03089199149",
        "email":          "",
        "address":        "Ratta Khana Road Depalpur",
        "city":           "Depalpur",
        "tax_number":     "",
        "license_no":     "02-355-0029-11955ID",
        "company_code":   "10218",
        "website":        "",
        "salesman_name":  "Muhammad Nasir",
        "salesman_phone": "",
        "notes":          "Pharmaceutical Distributor Depalpur.",
    },
    "po": "PO-NRP-10218",
    "gr": "GR-NRP-10218",
    "date": datetime.date(2026, 11, 23),
    "posted_at": datetime.datetime(2026, 11, 23, 12, 0, 0, tzinfo=datetime.timezone.utc),
    "net_payable": Decimal("15014.53"),
    "category": "Pharmaceuticals",
    "notes": "NR Pharma Invoice 10218 | Customer: AL SHIFA MEDICAL STORE #408 Mandi Ahmad Abad | Total Bill: 15,014.53",
    "products": [
        ("LAKTUS CARE",      "NR Pharma", "SLL-26425", "2027-12-01", Decimal("920.00"),  5,  "POWDER", "200GM"),
        ("PEDROL SYRUP",     "NR Pharma", "S-473",     "2029-01-01", Decimal("53.51"),   15, "SYP",    ""),
        ("FURAMID SYRUP",    "NR Pharma", "S-465",     "2028-09-01", Decimal("85.00"),   10, "SYP",    ""),
        ("VEFLOX D EYE DROPS","NR Pharma","615806",    "2028-06-01", Decimal("187.00"),  2,  "DROP",   ""),
        ("VEFLOX EYE DROPS", "NR Pharma", "605403",    "2028-06-01", Decimal("119.00"),  2,  "DROP",   ""),
        ("SPASFON INJ",      "NR Pharma", "H14694",    "2030-07-01", Decimal("1477.30"), 1,  "INJ",    "1x6"),
        ("OCUMOX EYE DROPS", "NR Pharma", "CD0089",    "2027-06-01", Decimal("323.00"),  1,  "DROP",   ""),
        ("LIGNOCIP EAR DROPS","NR Pharma","ET0174",    "2028-06-01", Decimal("212.50"),  1,  "DROP",   ""),
        ("LAKTUS 1 MILK",    "NR Pharma", "S1-26572",  "2028-03-01", Decimal("893.00"),  10, "POWDER", "200GM"),
    ],
}

# ---------------------------------------------------------------------------
# INVOICE 8 — NTM Distributor (Estimated Bill)
# ---------------------------------------------------------------------------
INV8 = {
    "supplier": {
        "name":           "NTM Distributor",
        "phone":          "0321-6968153",
        "email":          "",
        "address":        "Mandi Ahmad Abad",
        "city":           "Mandi Ahmad Abad",
        "tax_number":     "",
        "license_no":     "",
        "company_code":   "118289SLS",
        "website":        "",
        "salesman_name":  "Rao Nabeel Azeemi",
        "salesman_phone": "0321-6968153",
        "notes":          "Estimated Bill. Software: Click and Get Solution.",
    },
    "po": "PO-NTM-118289SLS",
    "gr": "GR-NTM-118289SLS",
    "date": datetime.date(2026, 11, 20),
    "posted_at": datetime.datetime(2026, 11, 21, 11, 19, 0, tzinfo=datetime.timezone.utc),
    "net_payable": Decimal("11569.00"),
    "category": "Pharmaceuticals",
    "notes": "NTM Distributor Estimated Bill 118289SLS | Customer: AL SHIFA M/S Mandi Ahmad Abad | 12 items",
    "products": [
        ("10CC SKY",             "NTM",    "00",    "2028-01-01", Decimal("9.70"),   200, "CONSUMABLE", "10CC"),
        ("CERELAC RICE 175GM",   "Nestle", "***",   "2028-01-01", Decimal("454.00"), 3,   "POWDER",     "175GM"),
        ("CERELAC 3F 175GM",     "Nestle", "000",   "2028-01-01", Decimal("454.00"), 3,   "POWDER",     "175GM"),
        ("CERELAC RED FRUIT 175GM","Nestle","**",   "2028-01-01", Decimal("542.00"), 3,   "POWDER",     "175GM"),
        ("CERELAC STRAW 200GM",  "Nestle", "000",   "2028-01-01", Decimal("542.00"), 3,   "POWDER",     "200GM"),
        ("CERELAC WHEAT 175GM",  "Nestle", "***",   "2028-01-01", Decimal("455.00"), 3,   "POWDER",     "175GM"),
        ("CERIDAL 100S 10MG TAB","Various","24",    "2028-01-01", Decimal("165.00"), 2,   "TAB",        "10MG"),
        ("EPLOPOT 50MG TAB",     "Various","BL031", "2028-01-01", Decimal("35.00"),  10,  "TAB",        "50MG"),
        ("EPLOPOT 75MG TAB",     "Various","PE110", "2028-01-01", Decimal("37.00"),  10,  "TAB",        "75MG"),
        ("GENBET 15GM CREAM",    "Various","19M03", "2028-01-01", Decimal("65.00"),  5,   "CREAM",      "15GM"),
        ("OMEGA 20MG CAP",       "Various","9D147", "2028-01-01", Decimal("331.50"), 2,   "CAP",        "20MG"),
        ("TOMADOL-P TAB",        "Various","9K143", "2028-01-01", Decimal("70.00"),  5,   "TAB",        ""),
    ],
}

ALL_INVOICES = [INV1, INV2, INV3, INV4, INV5, INV6, INV7, INV8]


class Command(BaseCommand):
    help = "Load 8 supplier invoices in one shot (Al-Madina, Rasheed, Ali Gohar, UDL, Prime, Premier, NR Pharma, NTM)"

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

        grand_added   = 0
        grand_skipped = 0

        with transaction.atomic():
            branch = shop_branch(business)
            if not branch:
                raise CommandError("No branch found for this business.")

            unit = (
                Unit.objects.filter(business=business, short_code__iexact="pcs").first()
                or Unit.objects.filter(business=business).first()
            )
            if not unit:
                unit = Unit.objects.create(business=business, name="Pieces", short_code="pcs")

            for inv in ALL_INVOICES:
                s      = inv["supplier"]
                po_num = inv["po"]
                gr_num = inv["gr"]

                self.stdout.write(f"\n{'='*60}")
                self.stdout.write(f"  Invoice : {po_num}")

                # ── Supplier ──────────────────────────────────────────────
                supplier, created = Supplier.objects.get_or_create(
                    business=business,
                    name=s["name"],
                    defaults={k: v for k, v in s.items() if k != "name"},
                )
                if not created:
                    for field in ("phone","email","address","city","tax_number",
                                  "license_no","company_code","website",
                                  "salesman_name","salesman_phone","notes"):
                        setattr(supplier, field, s[field])
                    supplier.save()
                self.stdout.write(f"  Supplier : {supplier.name} ({'new' if created else 'updated'})")

                # ── Category ──────────────────────────────────────────────
                category, _ = Category.objects.get_or_create(
                    business=business, name=inv["category"]
                )

                # ── Purchase Order ────────────────────────────────────────
                po, po_created = PurchaseOrder.objects.get_or_create(
                    business=business,
                    number=po_num,
                    defaults={
                        "supplier":      supplier,
                        "branch":        branch,
                        "status":        PurchaseOrder.Status.ORDERED,
                        "notes":         inv["notes"],
                        "expected_date": inv["date"],
                        "created_by":    owner,
                    },
                )
                self.stdout.write(f"  PO       : {po_num} ({'new' if po_created else 'exists'})")

                # ── Goods Receipt ─────────────────────────────────────────
                gr, gr_created = GoodsReceipt.objects.get_or_create(
                    business=business,
                    number=gr_num,
                    defaults={
                        "supplier":       supplier,
                        "branch":         branch,
                        "purchase_order": po,
                        "status":         GoodsReceipt.Status.POSTED,
                        "notes":          f"Auto-imported: {inv['notes']}",
                        "posted_at":      inv["posted_at"],
                        "created_by":     owner,
                    },
                )
                self.stdout.write(f"  GR       : {gr_num} ({'new' if gr_created else 'exists'})")

                # ── Products ──────────────────────────────────────────────
                seen_skus:  dict[str, int] = {}
                inv_added      = 0
                inv_skipped    = 0
                inv_total_cost = Decimal("0")

                for (name, manufacturer, batch_no, expiry_str,
                     tp_rate, qty, dosage_form, strength) in inv["products"]:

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
                        self.stdout.write(self.style.WARNING(f"    SKIP: {name} [{sku}]"))
                        inv_skipped += 1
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
                        description=f"Batch: {batch_no} | Mfr: {manufacturer} | {inv['notes'][:60]}",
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

                    line_total      = tp_rate * qty
                    inv_total_cost += line_total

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
                        reason=f"Invoice {gr_num}",
                        reference_type="goods_receipt",
                        reference_id=gr.id,
                        idempotency_key=f"{gr_num.lower().replace('-','')}:{variant.id}",
                    )

                    self.stdout.write(
                        f"    {'[dry] ' if dry_run else ''}+ {name} | "
                        f"SKU: {sku} | Batch: {batch_no} | "
                        f"Rs {tp_rate} x {qty} = {line_total}"
                    )
                    inv_added += 1

                # ── Payable ───────────────────────────────────────────────
                net = inv["net_payable"]
                if inv_added > 0 and not dry_run and gr_created and net > 0:
                    SupplierPayable.objects.get_or_create(
                        business=business,
                        goods_receipt=gr,
                        defaults={
                            "supplier":    supplier,
                            "amount":      net,
                            "paid_amount": Decimal("0"),
                            "status":      SupplierPayable.Status.OPEN,
                        },
                    )
                    po.status = PurchaseOrder.Status.RECEIVED
                    po.save(update_fields=["status"])

                self.stdout.write(
                    f"  Result   : added={inv_added} skipped={inv_skipped} "
                    f"TP=Rs {inv_total_cost:,.2f} payable=Rs {net:,.2f}"
                )
                grand_added   += inv_added
                grand_skipped += inv_skipped

            if dry_run:
                transaction.set_rollback(True)
                self.stdout.write(self.style.WARNING(
                    f"\nDRY RUN complete."
                    f"\n  Would add  : {grand_added} products"
                    f"\n  Would skip : {grand_skipped} duplicates"
                ))
            else:
                self.stdout.write(self.style.SUCCESS(
                    f"\n{'='*60}"
                    f"\n  All 8 invoices loaded!"
                    f"\n  Total added   : {grand_added} products"
                    f"\n  Total skipped : {grand_skipped} duplicates"
                ))
