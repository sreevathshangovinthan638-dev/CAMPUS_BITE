from .models import *
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from rest_framework.test import APITestCase
from unittest.mock import patch
from django.core.management import call_command
import os


class Operations(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user("staff", is_staff=True)
        self.u = User.objects.create_user("customer")
        self.client.force_authenticate(self.admin)

    def post(self, a, **d):
        return self.client.post("/api/work", dict(action=a, **d), format="json")

    def test_management(self):
        response = self.post("food", name="Rice", category="Lunch", stock=4, price=30)
        cat = response.data["categories"][0]["id"]
        self.post("category", id=cat, name="Meals")
        f = Food.objects.get()
        self.assertEqual(f.category, "Meals")
        if settings.CAMPUS:
            t = (timezone.localdate() + timedelta(days=1)).isoformat()
            self.post("slot", start=t + "T12:00", capacity=2)
            r = self.post("slot", start=t + "T13:00", capacity=8)
            self.assertEqual(r.data["slots"][0]["free"], 7)
            self.assertEqual(len(r.data["windows"]), 2)
        slot = Slot.objects.first()
        self.client.force_authenticate(self.u)
        self.assertEqual(self.post("category", id=cat, name="Private").status_code, 403)
        r = self.post("order", slot=slot.pk if slot else None, cart={str(f.pk): 2})
        self.assertGreater(r.data["foods"][0]["match"], 0)
        self.assertEqual(r.data["customers"], [])
        code = r.data["orders"][0]["code"]
        self.assertTrue(code)
        self.client.force_authenticate(self.admin)
        pk = Order.objects.get().pk
        result = self.post("status", id=pk)
        self.assertEqual(result.data["orders"][0]["code"], "")
        self.assertEqual(self.post("status", id=pk, code="wrong").status_code, 400)
        r = self.post("status", id=pk, code=code)
        self.assertEqual(self.post("status", id=pk, code=code).status_code, 400)
        self.assertEqual(r.data["sales"]["amount"], 60)
        self.assertEqual(r.data["popular"][0]["units"], 2)
        self.assertEqual(r.data["customers"][0]["purchases"], 1)

    def test_expiry_once(self):
        f = Food.objects.create(name="Rice", stock=0, price=30)
        o = Order.objects.create(
            owner=self.u, payment_method="stripe", session="fixture"
        )
        o.items.create(food=f, price=30, total=30, quantity=1)
        with patch.dict(os.environ, STRIPE_TEST_KEY="sk_test_fixture"), patch(
            "stripe.checkout.Session.retrieve"
        ) as api:
            api.return_value.status = "expired"
            api.return_value.payment_status = "unpaid"
            for _ in range(2):
                call_command("reconcile")
        self.assertEqual(Food.objects.get().stock, 1)
        self.assertEqual(Order.objects.get().status, "cancelled")
