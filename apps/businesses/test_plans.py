from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from apps.businesses.models import Business, BusinessType
from apps.businesses.plans import BASIC, BUSINESS, ENTERPRISE, LIMITS, assert_limit
from apps.catalog.models import Product, Unit

User = get_user_model()


class PackageAccessTests(APITestCase):
    def setUp(self):
        self.saved_products = LIMITS[BASIC]["products"]
        self.business = Business.objects.create(
            name="Package Shop",
            business_type=BusinessType.GENERAL,
            city="Lahore",
            plan=BASIC,
        )
        self.owner = User.objects.create_user(
            email="owner-plan@shop.test",
            password="owner-pass-1",
            business=self.business,
            is_owner=True,
            first_name="Owner",
        )
        self.admin = User.objects.create_user(
            email="platform-plan@shop.test",
            password="admin-pass-1",
            is_platform_admin=True,
            first_name="Admin",
        )

    def tearDown(self):
        LIMITS[BASIC]["products"] = self.saved_products

    def test_new_shop_starts_on_basic_and_enterprise_opens_reports(self):
        created = self.client.post(
            "/api/auth/register/",
            {
                "business_name": "New Mart",
                "business_type": "general",
                "first_name": "Ayesha",
                "email": "ayesha-plan@shop.test",
                "password": "owner-pass-1",
            },
            format="json",
        )
        self.assertEqual(created.status_code, 201, created.data)
        self.assertEqual(created.data["user"]["package"]["code"], BASIC)
        self.assertEqual(created.data["user"]["package"]["price"], 1000)
        self.assertNotIn("reports", created.data["user"]["package"]["features"])

        self.client.force_authenticate(self.owner)
        blocked = self.client.get("/api/reports/sales/?period=today")
        self.assertEqual(blocked.status_code, 403, blocked.data)
        self.assertIn("Basic", str(blocked.data))

        self.client.force_authenticate(self.admin)
        switched = self.client.post(
            f"/api/platform/businesses/{self.business.id}/subscription/",
            {"action": "set_plan", "plan": "5000"},
            format="json",
        )
        self.assertEqual(switched.status_code, 200, switched.data)
        self.assertEqual(switched.data["plan"], ENTERPRISE)
        self.assertEqual(switched.data["plan_price"], 5000)

        self.client.force_authenticate(User.objects.get(pk=self.owner.pk))
        opened = self.client.get("/api/reports/sales/?period=today")
        self.assertEqual(opened.status_code, 200, opened.data)
        me = self.client.get("/api/auth/me/")
        self.assertEqual(me.data["package"]["code"], ENTERPRISE)
        self.assertIn("services", me.data["package"]["features"])

        self.client.force_authenticate(self.admin)
        mid = self.client.post(
            f"/api/platform/businesses/{self.business.id}/subscription/",
            {"action": "set_plan", "plan": BUSINESS},
            format="json",
        )
        self.assertEqual(mid.status_code, 200, mid.data)
        self.assertEqual(mid.data["plan_name"], "Business")
        self.assertEqual(mid.data["plan_price"], 3000)

    def test_basic_package_blocks_a_second_cashier_and_extra_products(self):
        self.client.force_authenticate(self.owner)
        first = self.client.post(
            "/api/cashiers/create/",
            {"first_name": "Ali", "email": "ali-plan@shop.test", "password": "cashier-pass-1"},
            format="json",
        )
        self.assertEqual(first.status_code, 201, first.data)
        second = self.client.post(
            "/api/cashiers/create/",
            {"first_name": "Sara", "email": "sara-plan@shop.test", "password": "cashier-pass-1"},
            format="json",
        )
        self.assertEqual(second.status_code, 400, second.data)
        self.assertIn("1 staff logins", str(second.data))

        unit = Unit.objects.create(business=self.business, name="Piece", short_code="pc")
        Product.objects.create(business=self.business, name="Soap", sku="SOAP", unit=unit, selling_price=10)
        LIMITS[BASIC]["products"] = 1
        with self.assertRaises(Exception):
            assert_limit(self.business, "products")
