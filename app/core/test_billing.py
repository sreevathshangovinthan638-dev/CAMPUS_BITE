import os
from types import SimpleNamespace
from unittest.mock import patch
from datetime import timedelta
from django.utils import timezone
from rest_framework.test import APITestCase
from .models import User, Food, Slot, Order


class Billing(APITestCase):
    def test_checkout_contract(self):
        self.client.force_authenticate(User.objects.create_user("buyer"))
        food = Food.objects.create(name="Lassi", price=50)
        slot = Slot.objects.create(start=timezone.now() + timedelta(days=1))

        def post(action, **data):
            return self.client.post(
                "/api/work", dict(action=action, **data), format="json"
            )

        with patch.dict(os.environ, STRIPE_TEST_KEY="sk_test_fixture"), patch(
            "stripe.checkout.Session.create"
        ) as create, patch("stripe.checkout.Session.retrieve") as retrieve:
            create.return_value = SimpleNamespace(
                url="https://example.invalid", id="fixture"
            )
            response = post("order", cart={str(food.pk): 1}, slot=slot.pk, pay="stripe")
            self.assertEqual(response.data["url"], create.return_value.url)
            order = Order.objects.get()
            retrieve.return_value = SimpleNamespace(
                payment_status="paid", currency="inr", amount_total=1
            )
            self.assertEqual(post("verify", id=order.pk).status_code, 400)
            retrieve.return_value.amount_total = 5000
            self.assertEqual(post("verify", id=order.pk).status_code, 200)
            self.assertTrue(Order.objects.get().paid)
