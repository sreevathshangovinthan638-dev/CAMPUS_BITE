from .models import *
from rest_framework.test import APITestCase
from django.utils import timezone
from datetime import timedelta


class Flow(APITestCase):
    def test_order(self):
        user = User.objects.create_user("customer")
        other = User.objects.create_user("other")
        f = Food.objects.create(name="Dosa", price=50, stock=2)
        s = Slot.objects.create(start=timezone.now() + timedelta(hours=2))
        Coupon.objects.create(code="TEN", percent=10)

        def post(a, **kw):
            return self.client.post("/api/work", dict(action=a, **kw), format="json")

        self.assertEqual(post("order").status_code, 401)
        self.client.force_authenticate(user)
        data = dict(slot=s.pk, cart={str(f.pk): 2}, coupon="TEN", price=1)
        self.assertEqual(post("order", **data).status_code, 200)
        o = Order.objects.get()
        self.assertEqual(o.total_amount, 90)
        self.assertEqual(post("order", **data).status_code, 400)
        self.assertEqual(Order.objects.count(), 1)
        self.assertTrue(post("bill", id=o.pk).content.startswith(b"%PDF"))
        self.assertEqual(post("status", id=o.pk).status_code, 403)
        self.client.force_authenticate(other)
        self.assertEqual(post("bill", id=o.pk).status_code, 404)

    def test_register(self):
        def create(role):
            return self.client.post(
                "/api/register",
                dict(username="member", password="12345example", role=role),
            )

        self.assertEqual(create("admin").status_code, 400)
        from django.conf import settings

        self.assertEqual(create(settings.ROLES[0]).status_code, 201)

    def test_service(self):
        from django.conf import settings
        from django.contrib.auth.models import Group, Permission

        u = User.objects.create_user("regular")
        staff = User.objects.create_user("manager", is_staff=True)
        self.client.force_authenticate(u)

        def post(a, **kw):
            return self.client.post("/api/work", dict(action=a, **kw), format="json")

        f = Food.objects.create(name="Coffee", price=25)
        s = Slot.objects.create(start=timezone.now() + timedelta(days=1), capacity=2)
        data = dict(cart={str(f.pk): 1}, slot=s.pk)
        self.assertEqual(post("order", **data).status_code, 200)
        o = Order.objects.get()
        if settings.CAMPUS:
            self.assertEqual(post("order", **data).status_code, 400)
            fac = User.objects.create_user("prof")
            fac.groups.add(Group.objects.create(name="faculty"))
            fac.user_permissions.add(Permission.objects.get(codename="view_slot"))
            self.client.force_authenticate(fac)
            self.assertEqual(post("order", **data).status_code, 200)
        else:
            when = (timezone.localdate() + timedelta(days=1)).isoformat() + "T12:30"
            for status in [200, 400]:
                self.assertEqual(
                    post("book", when=when, guests=3, phone="123").status_code, status
                )
        self.client.force_authenticate(staff)
        from .views import pickup_code

        for state in ["preparing", "completed"]:
            post("status", id=o.pk, code=pickup_code(o))
            o.refresh_from_db()
            self.assertEqual(o.status, state)
        self.client.force_authenticate(u)
        self.assertEqual(
            post("rate", id=o.pk, comment="Fast", stars=5).status_code, 200
        )


class DemoSlots(APITestCase):
    def test_refresh_expired_slots_without_duplicates(self):
        from unittest.mock import patch

        self.client.force_authenticate(User.objects.create_user("demo"))
        Slot.objects.create(start=timezone.now() - timedelta(hours=1))
        with patch.dict("os.environ", CLOUD_DEMO="1"):
            for _ in range(2):
                self.assertEqual(len(self.client.get("/api/work").data["slots"]), 8)
        self.assertEqual(Slot.objects.count(), 9)
