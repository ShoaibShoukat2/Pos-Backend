from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.businesses.models import Business, BusinessType
from apps.hostel.models import HostelBed, HostelCustomer, HostelEmployee, HostelPayment, HostelReservation
from apps.hostel.services import month_later

User = get_user_model()


class HostelWorkflowTests(APITestCase):
    def setUp(self):
        self.business = Business.objects.create(name="ABC Hostel", business_type=BusinessType.HOSTEL, city="Lahore")
        self.owner = User.objects.create_user(email="owner@hostel.test", password="owner-pass-1", business=self.business, is_owner=True, first_name="Owner")
        self.other = Business.objects.create(name="Grocery", business_type=BusinessType.GENERAL)
        self.retail = User.objects.create_user(email="shop@hostel.test", password="shop-pass-1", business=self.other, is_owner=True)
        self.client.force_authenticate(self.owner)

    def test_retail_business_cannot_open_hostel(self):
        self.client.force_authenticate(self.retail)
        response = self.client.get("/api/hostel/me/")
        self.assertEqual(response.status_code, 403)

    def test_booking_payment_and_branch_isolation(self):
        first = self.client.post("/api/hostel/branches/", {"name": "Lahore", "code": "LHR", "address": "Mall Road", "phone": "03001234567", "floors": 2, "monthly_rent": "15000", "security_deposit": "5000"}, format="json")
        second = self.client.post("/api/hostel/branches/", {"name": "Karachi", "code": "KHI", "address": "Clifton", "floors": 1}, format="json")
        self.assertEqual(first.status_code, 201, first.data)
        lahore = first.data["id"]
        karachi = second.data["id"]

        room = self.client.post("/api/hostel/rooms/", {"branch": lahore, "number": "204", "floor": 2, "room_type": "double", "monthly_rent": "15000", "security_deposit": "5000", "wifi": True}, format="json")
        self.assertEqual(room.status_code, 201, room.data)
        self.assertEqual(len(room.data["beds"]), 2)
        bed = room.data["beds"][0]["id"]
        other_bed = room.data["beds"][1]["id"]

        customer = self.client.post("/api/hostel/customers/", {
            "full_name": "Muhammad Ali", "mobile": "03001111111", "whatsapp": "03001111111",
            "cnic": "35202-1234567-1", "branch": lahore, "monthly_rent": "15000",
            "security_deposit": "5000", "registration_fee": "1000",
        }, format="json")
        self.assertEqual(customer.status_code, 201, customer.data)
        customer_id = customer.data["id"]

        clash_a = self.client.post("/api/hostel/reservations/", {
            "customer": customer_id, "bed": bed, "check_in_date": "2026-03-01", "expected_checkout": "2026-06-01",
            "monthly_rent": "15000", "security_deposit": "5000", "advance_payment": "0",
        }, format="json")
        self.assertEqual(clash_a.status_code, 201, clash_a.data)
        clash_b = self.client.post("/api/hostel/reservations/", {
            "customer": customer_id, "bed": bed, "check_in_date": "2026-04-01", "expected_checkout": "2026-07-01",
            "monthly_rent": "15000",
        }, format="json")
        self.assertEqual(clash_b.status_code, 400)

        other_ok = self.client.post("/api/hostel/reservations/", {
            "customer": customer_id, "bed": other_bed, "check_in_date": "2026-08-01", "expected_checkout": "2026-09-01",
            "monthly_rent": "15000", "status": "pending",
        }, format="json")
        self.assertEqual(other_ok.status_code, 201, other_ok.data)

        checked = self.client.post(f"/api/hostel/reservations/{clash_a.data['id']}/check-in/", {}, format="json")
        self.assertEqual(checked.status_code, 200, checked.data)
        self.assertEqual(HostelBed.objects.get(pk=bed).status, HostelBed.Status.OCCUPIED)

        generated = self.client.post("/api/hostel/billing/generate/", {"year": 2026, "month": 3, "branch": lahore}, format="json")
        self.assertEqual(generated.status_code, 200)
        partial = self.client.post("/api/hostel/payments/", {
            "customer": customer_id, "amount": "5000", "payment_type": "rent", "method": "cash",
            "payment_date": "2026-03-05", "period_year": 2026, "period_month": 3,
        }, format="json")
        self.assertEqual(partial.status_code, 201, partial.data)
        bill = self.client.get("/api/hostel/monthly/?customer=" + customer_id + "&year=2026&month=3")
        self.assertEqual(bill.data["results"][0]["amount_paid"], "5000.00")
        self.assertIn(bill.data["results"][0]["status"], ("partial", "overdue"))
        rest = self.client.post("/api/hostel/payments/", {
            "customer": customer_id, "amount": "10000", "payment_type": "rent", "method": "jazzcash",
            "payment_date": "2026-03-06", "period_year": 2026, "period_month": 3, "transaction_id": "JC1",
        }, format="json")
        self.assertEqual(rest.status_code, 201, rest.data)
        bill = self.client.get("/api/hostel/monthly/?customer=" + customer_id + "&year=2026&month=3")
        self.assertEqual(bill.data["results"][0]["status"], "paid")

        power = self.client.post("/api/hostel/payments/", {
            "customer": customer_id, "amount": "2000", "payment_type": "electricity", "method": "cash",
            "payment_date": "2026-03-07", "period_year": 2026, "period_month": 3,
        }, format="json")
        self.assertEqual(power.status_code, 201)
        profile = self.client.get(f"/api/hostel/customers/{customer_id}/")
        self.assertEqual(Decimal(profile.data["finance"]["remaining"]), Decimal("6000.00"))
        self.assertEqual(HostelPayment.objects.filter(customer_id=customer_id, is_void=False).count(), 3)

        voided = self.client.delete(f"/api/hostel/payments/{power.data['id']}/")
        self.assertEqual(voided.status_code, 204)
        self.assertTrue(HostelPayment.objects.get(pk=power.data["id"]).is_void)
        profile = self.client.get(f"/api/hostel/customers/{customer_id}/")
        self.assertEqual(Decimal(profile.data["finance"]["total_paid"]), Decimal("15000.00"))

        staff = self.client.post("/api/hostel/employees/", {
            "full_name": "Sara Khan", "email": "sara@hostel.test", "password": "staff-pass-1",
            "phone": "03002222222", "branch": lahore, "role": "employee", "designation": "Warden",
            "joining_date": "2026-01-01", "salary": "40000",
        }, format="json")
        self.assertEqual(staff.status_code, 201, staff.data)
        self.client.force_authenticate(User.objects.get(email="sara@hostel.test"))
        denied = self.client.get(f"/api/hostel/branches/{karachi}/")
        self.assertEqual(denied.status_code, 404)
        own = self.client.get("/api/hostel/customers/")
        self.assertEqual(own.data["count"], 1)
        report = self.client.get("/api/hostel/reports/?type=collections")
        self.assertEqual(report.status_code, 403)
        collected = self.client.post("/api/hostel/payments/", {
            "customer": customer_id, "amount": "500", "payment_type": "deposit", "method": "cash",
            "payment_date": "2026-03-08",
        }, format="json")
        self.assertEqual(collected.status_code, 201, collected.data)
        cannot_void = self.client.delete(f"/api/hostel/payments/{collected.data['id']}/")
        self.assertEqual(cannot_void.status_code, 403)
        removed = self.client.delete(f"/api/hostel/branches/{lahore}/")
        self.assertIn(removed.status_code, (403, 404))

        self.client.force_authenticate(self.owner)
        blocked = self.client.delete(f"/api/hostel/branches/{lahore}/")
        self.assertEqual(blocked.status_code, 400)
        closed = self.client.post(f"/api/hostel/reservations/{clash_a.data['id']}/check-out/", {}, format="json")
        self.assertEqual(closed.status_code, 200)
        self.assertEqual(HostelBed.objects.get(pk=bed).status, HostelBed.Status.AVAILABLE)
        self.assertEqual(HostelReservation.objects.get(pk=clash_a.data["id"]).status, HostelReservation.Status.COMPLETED)
        self.assertEqual(HostelCustomer.objects.get(pk=customer_id).bed_id, None)

    def test_staff_sign_in_uses_staff_portal(self):
        branch = self.client.post("/api/hostel/branches/", {"name": "Lahore", "code": "LHR2", "floors": 1}, format="json")
        self.client.post("/api/hostel/employees/", {
            "full_name": "Bilal", "email": "bilal@hostel.test", "password": "staff-pass-1",
            "branch": branch.data["id"], "role": "manager", "can_view_reports": True, "can_approve_expenses": True,
        }, format="json")
        self.client.logout()
        blocked = self.client.post("/api/auth/owner/login/", {"email": "bilal@hostel.test", "password": "staff-pass-1"}, format="json")
        self.assertEqual(blocked.status_code, 400)
        response = self.client.post("/api/auth/hostel/login/", {"email": "bilal@hostel.test", "password": "staff-pass-1"}, format="json")
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["user"]["is_owner"], False)
        self.client.force_authenticate(self.owner)
        owner_try = self.client.post("/api/auth/hostel/login/", {"email": self.owner.email, "password": "owner-pass-1"}, format="json")
        self.assertEqual(owner_try.status_code, 400)

    def test_manager_can_run_the_hostel_desk(self):
        branch = self.client.post("/api/hostel/branches/", {"name": "Lahore", "code": "LHR3", "floors": 1}, format="json")
        created = self.client.post("/api/hostel/employees/", {
            "full_name": "Hostel Manager", "email": "manager@hostel.test", "password": "staff-pass-1",
            "branch": branch.data["id"], "role": "manager",
        }, format="json")
        self.assertEqual(created.status_code, 201, created.data)
        other = self.client.post("/api/hostel/branches/", {"name": "Karachi", "code": "KHI3", "floors": 1}, format="json")
        secret = self.client.post("/api/hostel/customers/", {
            "full_name": "Other Branch Student", "mobile": "03009999999", "branch": other.data["id"],
            "monthly_rent": "8000",
        }, format="json")
        self.assertEqual(secret.status_code, 201, secret.data)
        self.client.force_authenticate(User.objects.get(email="manager@hostel.test"))
        me = self.client.get("/api/hostel/me/")
        self.assertEqual(me.status_code, 200)
        codes = set(me.data["permissions"])
        self.assertTrue({"customers.manage", "payments.collect", "reports.branch", "expenses.approve"} <= codes)
        self.assertNotIn("payments.void", codes)
        self.assertNotIn("settings.manage", codes)
        self.assertNotIn("branches.manage", codes)
        report = self.client.get("/api/hostel/reports/?type=collections")
        self.assertEqual(report.status_code, 200)
        board = self.client.get("/api/hostel/dashboard/")
        self.assertEqual(board.status_code, 200)
        self.assertTrue(board.data["show_finance"])
        self.assertIn("month_revenue", board.data["stats"])
        hidden_branch = self.client.get(f"/api/hostel/branches/{other.data['id']}/")
        self.assertEqual(hidden_branch.status_code, 404)
        hidden_customer = self.client.get(f"/api/hostel/customers/{secret.data['id']}/")
        self.assertEqual(hidden_customer.status_code, 404)
        listed = self.client.get("/api/hostel/customers/")
        self.assertEqual(listed.data["count"], 0)
        names = [row["name"] for row in self.client.get("/api/hostel/branches/").data]
        self.assertEqual(names, ["Lahore"])
        search = self.client.get("/api/hostel/search/?q=Other")
        self.assertEqual(search.data["customers"], [])
        self.assertIn("staff.manage", codes)
        hired = self.client.post("/api/hostel/employees/", {
            "full_name": "Ayesha Maid", "phone": "03005555555", "designation": "Maid",
            "salary": "25000", "branch": other.data["id"],
        }, format="json")
        self.assertEqual(hired.status_code, 201, hired.data)
        self.assertEqual(hired.data["branch_name"], "Lahore")
        self.assertEqual(hired.data["designation"], "Maid")
        self.assertEqual(hired.data["email"], "")
        self.assertIsNone(HostelEmployee.objects.get(pk=hired.data["id"]).user_id)
        today = date.today().isoformat()
        later = (date.today() + timedelta(days=40)).isoformat()
        first_room = self.client.post("/api/hostel/rooms/", {"branch": branch.data["id"], "number": "101", "floor": 1, "room_type": "double"}, format="json")
        second_room = self.client.post("/api/hostel/rooms/", {"branch": branch.data["id"], "number": "102", "floor": 1, "room_type": "double"}, format="json")
        self.assertEqual(first_room.status_code, 201, first_room.data)
        self.assertEqual(first_room.data["available_beds"], 2)
        member = self.client.post("/api/hostel/customers/", {
            "full_name": "Sara Student", "mobile": "03007777777", "branch": branch.data["id"],
            "bed_id": first_room.data["beds"][0]["id"], "check_in_now": True,
            "check_in_date": today, "expected_checkout": later, "monthly_rent": "12000",
        }, format="json")
        self.assertEqual(member.status_code, 201, member.data)
        moved = self.client.post(f"/api/hostel/customers/{member.data['id']}/change-room/", {"bed": second_room.data["beds"][0]["id"]}, format="json")
        self.assertEqual(moved.status_code, 200, moved.data)
        self.assertEqual(moved.data["room_number"], "102")
        board = self.client.get("/api/hostel/rooms/")
        by_number = {row["number"]: row for row in board.data}
        self.assertEqual(by_number["101"]["available_beds"], 2)
        self.assertEqual(by_number["102"]["available_beds"], 1)
        seated = next(bed for bed in by_number["102"]["beds"] if bed["occupant"])
        self.assertEqual(seated["occupant"]["name"], "Sara Student")
        self.assertEqual(seated["occupant"]["phone"], "03007777777")
        self.assertEqual(seated["occupant"]["status"], "checked_in")

    def test_owner_can_hand_over_a_branch_and_manager_can_add_seats(self):
        karachi = self.client.post("/api/hostel/branches/", {"name": "Karachi", "code": "KHI9", "floors": 1}, format="json")
        lahore = self.client.post("/api/hostel/branches/", {"name": "Lahore", "code": "LHR9", "floors": 1}, format="json")
        self.assertEqual(lahore.status_code, 201, lahore.data)
        made = self.client.post("/api/hostel/employees/", {
            "full_name": "Branch Lead", "email": "lead@hostel.test", "password": "staff-pass-1",
            "branch": karachi.data["id"], "role": "manager",
        }, format="json")
        self.assertEqual(made.status_code, 201, made.data)
        handed = self.client.post(f"/api/hostel/branches/{lahore.data['id']}/handover/", {"employee": made.data["id"]}, format="json")
        self.assertEqual(handed.status_code, 200, handed.data)
        self.assertEqual(handed.data["manager_name"], "Branch Lead")
        self.assertEqual(handed.data["manager_email"], "lead@hostel.test")

        self.client.force_authenticate(User.objects.get(email="lead@hostel.test"))
        names = [row["name"] for row in self.client.get("/api/hostel/branches/").data]
        self.assertEqual(names, ["Lahore"])
        self.assertEqual(self.client.get(f"/api/hostel/branches/{karachi.data['id']}/").status_code, 404)

        room = self.client.post("/api/hostel/rooms/", {
            "branch": lahore.data["id"], "number": "12", "floor": 1, "room_type": "triple",
            "bed_seats": 2, "mattress_seats": 1, "monthly_rent": "15000", "mattress_rent": "9000",
        }, format="json")
        self.assertEqual(room.status_code, 201, room.data)
        self.assertEqual(room.data["bed_count"], 2)
        self.assertEqual(room.data["mattress_count"], 1)
        kinds = [bed["furnishing"] for bed in room.data["beds"]]
        self.assertEqual(kinds.count("bed"), 2)
        self.assertEqual(kinds.count("mattress"), 1)
        mattress = next(bed for bed in room.data["beds"] if bed["furnishing"] == "mattress")
        self.assertEqual(mattress["monthly_rent"], "9000.00")

        added = self.client.post(f"/api/hostel/rooms/{room.data['id']}/seats/", {"count": 2, "furnishing": "mattress"}, format="json")
        self.assertEqual(added.status_code, 200, added.data)
        self.assertEqual(added.data["bed_count"], 2)
        self.assertEqual(added.data["mattress_count"], 3)
        self.assertEqual(len(added.data["beds"]), 5)

        self.client.force_authenticate(self.owner)
        created = self.client.post("/api/hostel/branches/", {"name": "Islamabad", "code": "ISB9", "floors": 1}, format="json")
        fresh = self.client.post(f"/api/hostel/branches/{created.data['id']}/handover/", {
            "full_name": "New Manager", "email": "new-manager@hostel.test", "password": "staff-pass-1",
        }, format="json")
        self.assertEqual(fresh.status_code, 200, fresh.data)
        self.client.force_authenticate(User.objects.get(email="new-manager@hostel.test"))
        visible = [row["name"] for row in self.client.get("/api/hostel/branches/").data]
        self.assertEqual(visible, ["Islamabad"])
        self.assertEqual(self.client.get(f"/api/hostel/branches/{lahore.data['id']}/").status_code, 404)

    def test_manager_records_one_month_notice(self):
        branch = self.client.post("/api/hostel/branches/", {"name": "Lahore", "code": "LHRN", "floors": 1}, format="json")
        self.client.post("/api/hostel/employees/", {
            "full_name": "Notice Manager", "email": "notice@hostel.test", "password": "staff-pass-1",
            "branch": branch.data["id"], "role": "manager",
        }, format="json")
        room = self.client.post("/api/hostel/rooms/", {
            "branch": branch.data["id"], "number": "8", "floor": 1, "room_type": "single",
        }, format="json")
        today = date.today().isoformat()
        later = (date.today() + timedelta(days=90)).isoformat()
        member = self.client.post("/api/hostel/customers/", {
            "full_name": "Leaving Student", "mobile": "03008888888", "branch": branch.data["id"],
            "bed_id": room.data["beds"][0]["id"], "check_in_now": True,
            "check_in_date": today, "expected_checkout": later, "monthly_rent": "10000",
        }, format="json")
        self.assertEqual(member.status_code, 201, member.data)
        self.client.force_authenticate(User.objects.get(email="notice@hostel.test"))
        noticed = self.client.post(f"/api/hostel/customers/{member.data['id']}/notice/", {"given_on": today, "note": "Going home"}, format="json")
        self.assertEqual(noticed.status_code, 200, noticed.data)
        self.assertEqual(noticed.data["notice_given_on"], today)
        self.assertEqual(noticed.data["notice_leave_on"], month_later(date.today()).isoformat())
        self.assertEqual(noticed.data["expected_checkout"], noticed.data["notice_leave_on"])
        listed = self.client.get("/api/hostel/customers/?notice=1")
        self.assertEqual(listed.data["count"], 1)
        board = self.client.get("/api/hostel/rooms/")
        person = board.data[0]["beds"][0]["occupant"]
        self.assertEqual(person["notice_leave_on"], noticed.data["notice_leave_on"])
        cleared = self.client.post(f"/api/hostel/customers/{member.data['id']}/notice/", {"cancel": True}, format="json")
        self.assertEqual(cleared.status_code, 200, cleared.data)
        self.assertIsNone(cleared.data["notice_given_on"])

    def test_scanned_room_details_are_only_for_the_branch_manager(self):
        branch = self.client.post("/api/hostel/branches/", {"name": "Lahore", "code": "LHRS", "floors": 1}, format="json")
        other = self.client.post("/api/hostel/branches/", {"name": "Karachi", "code": "KHIS", "floors": 1}, format="json")
        room = self.client.post("/api/hostel/rooms/", {
            "branch": branch.data["id"], "number": "3", "floor": 1, "room_type": "single",
        }, format="json")
        today = date.today().isoformat()
        later = (date.today() + timedelta(days=30)).isoformat()
        guest = self.client.post("/api/hostel/customers/", {
            "full_name": "Scan Guest", "mobile": "03006666666", "cnic": "35301-3263281-7",
            "branch": branch.data["id"], "bed_id": room.data["beds"][0]["id"], "check_in_now": True,
            "check_in_date": today, "expected_checkout": later, "monthly_rent": "8000",
        }, format="json")
        self.assertEqual(guest.status_code, 201, guest.data)
        staff = self.client.post("/api/hostel/employees/", {
            "full_name": "Warden", "email": "warden-scan@hostel.test", "password": "staff-pass-1",
            "branch": branch.data["id"], "role": "employee",
        }, format="json")
        self.assertEqual(staff.status_code, 201, staff.data)
        handed = self.client.post(f"/api/hostel/branches/{branch.data['id']}/handover/", {
            "full_name": "Scan Manager", "email": "scan-manager@hostel.test", "password": "staff-pass-1",
        }, format="json")
        self.assertEqual(handed.status_code, 200, handed.data)
        outsider = self.client.post(f"/api/hostel/branches/{other.data['id']}/handover/", {
            "full_name": "Other Manager", "email": "other-scan@hostel.test", "password": "staff-pass-1",
        }, format="json")
        self.assertEqual(outsider.status_code, 200, outsider.data)
        sheet = f"/api/hostel/rooms/{room.data['id']}/sheet/"

        self.client.force_authenticate(user=None)
        anonymous = self.client.get(sheet)
        self.assertEqual(anonymous.status_code, 401)
        self.assertNotIn(b"Scan Guest", anonymous.content)

        self.client.force_authenticate(User.objects.get(email="warden-scan@hostel.test"))
        denied = self.client.get(sheet)
        self.assertEqual(denied.status_code, 403)
        self.assertNotIn(b"Scan Guest", denied.content)
        self.assertNotIn(b"03006666666", denied.content)
        opened = self.client.get(f"/api/hostel/rooms/{room.data['id']}/")
        self.assertEqual(opened.status_code, 200)
        hidden = opened.data["beds"][0]["occupant"]
        self.assertTrue(hidden["restricted"])
        self.assertNotIn("name", hidden)
        self.assertNotIn("phone", hidden)

        self.client.force_authenticate(User.objects.get(email="other-scan@hostel.test"))
        foreign = self.client.get(sheet)
        self.assertEqual(foreign.status_code, 404)
        self.assertNotIn(b"Scan Guest", foreign.content)

        self.client.force_authenticate(self.retail)
        retail = self.client.get(sheet)
        self.assertEqual(retail.status_code, 403)
        self.assertNotIn(b"Scan Guest", retail.content)

        self.client.force_authenticate(User.objects.get(email="scan-manager@hostel.test"))
        allowed = self.client.get(sheet)
        self.assertEqual(allowed.status_code, 200, allowed.data)
        self.assertEqual(allowed.data["number"], "3")
        self.assertEqual(allowed.data["beds"][0]["occupant"]["name"], "Scan Guest")
        self.assertEqual(allowed.data["beds"][0]["occupant"]["phone"], "03006666666")
        self.assertEqual(allowed.data["beds"][0]["occupant"]["cnic"], "35301-3263281-7")

    def test_closed_month_stays_searchable_and_live_month_starts_clean(self):
        today = timezone.localdate()
        previous = today.replace(day=1) - timedelta(days=1)
        previous = previous.replace(day=10)
        branch = self.client.post("/api/hostel/branches/", {"name": "Lahore", "code": "LHRM", "floors": 1}, format="json")
        other = self.client.post("/api/hostel/branches/", {"name": "Karachi", "code": "KHIM", "floors": 1}, format="json")
        guest = self.client.post("/api/hostel/customers/", {
            "full_name": "Archive Student", "mobile": "03008881234", "branch": branch.data["id"], "monthly_rent": "8000",
        }, format="json")
        self.assertEqual(guest.status_code, 201, guest.data)
        outsider = self.client.post("/api/hostel/customers/", {
            "full_name": "Archive Student", "mobile": "03008889999", "branch": other.data["id"], "monthly_rent": "8000",
        }, format="json")
        old = self.client.post("/api/hostel/payments/", {
            "customer": guest.data["id"], "amount": "6400", "payment_type": "deposit", "method": "cash",
            "payment_date": previous.isoformat(),
        }, format="json")
        self.assertEqual(old.status_code, 201, old.data)
        current = self.client.post("/api/hostel/payments/", {
            "customer": guest.data["id"], "amount": "100", "payment_type": "deposit", "method": "cash",
            "payment_date": today.isoformat(),
        }, format="json")
        self.assertEqual(current.status_code, 201, current.data)
        hidden = self.client.post("/api/hostel/payments/", {
            "customer": outsider.data["id"], "amount": "9000", "payment_type": "deposit", "method": "cash",
            "payment_date": previous.isoformat(),
        }, format="json")
        self.assertEqual(hidden.status_code, 201, hidden.data)

        board = self.client.get("/api/hostel/dashboard/")
        self.assertEqual(board.status_code, 200, board.data)
        self.assertTrue(board.data["cycle"]["is_current"])
        self.assertEqual(Decimal(board.data["stats"]["month_revenue"]), Decimal("100"))
        closed = next(row for row in board.data["archive"] if row["key"] == f"{previous.year}-{previous.month:02d}")
        self.assertEqual(Decimal(closed["collected"]), Decimal("15400"))
        self.assertEqual(closed["payments"], 2)

        opened = self.client.get(f"/api/hostel/dashboard/?year={previous.year}&month={previous.month}")
        self.assertFalse(opened.data["cycle"]["is_current"])
        self.assertEqual(Decimal(opened.data["stats"]["month_revenue"]), Decimal("15400"))

        found = self.client.get("/api/hostel/dashboard/?q=Archive")
        receipts = {row["receipt_no"] for row in found.data["matches"]}
        self.assertIn(old.data["receipt_no"], receipts)
        self.assertNotIn(current.data["receipt_no"], receipts)

        manager = self.client.post("/api/hostel/employees/", {
            "full_name": "Month Manager", "email": "month-manager@hostel.test", "password": "staff-pass-1",
            "branch": branch.data["id"], "role": "manager",
        }, format="json")
        self.assertEqual(manager.status_code, 201, manager.data)
        self.client.force_authenticate(User.objects.get(email="month-manager@hostel.test"))
        scoped = self.client.get("/api/hostel/dashboard/")
        scoped_closed = next(row for row in scoped.data["archive"] if row["key"] == f"{previous.year}-{previous.month:02d}")
        self.assertEqual(Decimal(scoped.data["stats"]["month_revenue"]), Decimal("100"))
        self.assertEqual(Decimal(scoped_closed["collected"]), Decimal("6400"))
        manager_hits = {row["receipt_no"] for row in self.client.get("/api/hostel/dashboard/?q=Archive").data["matches"]}
        self.assertEqual(manager_hits, {old.data["receipt_no"]})

        staff = self.client.post("/api/hostel/employees/", {
            "full_name": "Month Warden", "email": "month-warden@hostel.test", "password": "staff-pass-1",
            "branch": branch.data["id"], "role": "employee",
        }, format="json")
        self.assertEqual(staff.status_code, 201, staff.data)
        self.client.force_authenticate(User.objects.get(email="month-warden@hostel.test"))
        warden = self.client.get("/api/hostel/dashboard/?q=Archive")
        self.assertEqual(warden.data["matches"], [])
        self.assertEqual(Decimal(warden.data["stats"]["month_revenue"]), Decimal("0"))

    def test_manager_updates_photo_and_deletes_customer_after_they_leave(self):
        branch = self.client.post("/api/hostel/branches/", {"name": "Lahore", "code": "LHRD", "floors": 1}, format="json")
        room = self.client.post("/api/hostel/rooms/", {"branch": branch.data["id"], "number": "12", "floor": 1, "room_type": "single"}, format="json")
        today = date.today().isoformat()
        later = (date.today() + timedelta(days=30)).isoformat()
        guest = self.client.post("/api/hostel/customers/", {
            "full_name": "Leaving Student", "mobile": "03004445566", "branch": branch.data["id"],
            "bed_id": room.data["beds"][0]["id"], "check_in_now": True,
            "check_in_date": today, "expected_checkout": later, "monthly_rent": "9000",
        }, format="json")
        self.assertEqual(guest.status_code, 201, guest.data)
        hired = self.client.post("/api/hostel/employees/", {
            "full_name": "Branch Manager", "email": "delete-manager@hostel.test", "password": "staff-pass-1",
            "branch": branch.data["id"], "role": "manager",
        }, format="json")
        self.assertEqual(hired.status_code, 201, hired.data)
        warden = self.client.post("/api/hostel/employees/", {
            "full_name": "Desk Warden", "email": "delete-warden@hostel.test", "password": "staff-pass-1",
            "branch": branch.data["id"], "role": "employee",
        }, format="json")
        self.assertEqual(warden.status_code, 201, warden.data)
        photo = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
        self.client.force_authenticate(User.objects.get(email="delete-manager@hostel.test"))
        updated = self.client.patch(f"/api/hostel/customers/{guest.data['id']}/", {"photo": photo, "full_name": "Leaving Student"}, format="json")
        self.assertEqual(updated.status_code, 200, updated.data)
        self.assertEqual(updated.data["photo"], photo)
        self.assertEqual(updated.data["full_name"], "Leaving Student")
        blocked = self.client.delete(f"/api/hostel/customers/{guest.data['id']}/")
        self.assertEqual(blocked.status_code, 400)
        self.client.force_authenticate(User.objects.get(email="delete-warden@hostel.test"))
        denied = self.client.delete(f"/api/hostel/customers/{guest.data['id']}/")
        self.assertEqual(denied.status_code, 403)
        self.client.force_authenticate(User.objects.get(email="delete-manager@hostel.test"))
        left = self.client.post(f"/api/hostel/customers/{guest.data['id']}/check-out/", {}, format="json")
        self.assertEqual(left.status_code, 200, left.data)
        removed = self.client.delete(f"/api/hostel/customers/{guest.data['id']}/")
        self.assertEqual(removed.status_code, 204)
        gone = self.client.get(f"/api/hostel/customers/{guest.data['id']}/")
        self.assertEqual(gone.status_code, 404)
        self.assertTrue(HostelCustomer.objects.get(pk=guest.data["id"]).is_deleted)
