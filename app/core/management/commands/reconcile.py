import os
import stripe
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import F
from core.models import Order, Food


class Command(BaseCommand):
    help = "Refresh pending Stripe test sessions. Only confirmed expired sessions release inventory."

    def handle(self, **options):
        key = os.getenv("STRIPE_TEST_KEY", "")
        if not key.startswith("sk_test_"):
            raise CommandError("Stripe test key required")
        pending = Order.objects.filter(
            status="pending", payment_method="stripe", paid=False
        ).exclude(session="")
        for pk, session in pending.values_list("pk", "session"):
            state = stripe.checkout.Session.retrieve(session, api_key=key)
            with transaction.atomic():
                order = (
                    pending.select_for_update().filter(pk=pk, session=session).first()
                )
                if not order:
                    continue
                if (
                    state.payment_status == "paid"
                    and state.currency == "inr"
                    and state.amount_total == order.total_amount * 100
                ):
                    order.paid = True
                elif state.status == "expired" and state.payment_status == "unpaid":
                    for item in order.items.order_by("food_id"):
                        Food.objects.filter(pk=item.food_id).update(
                            stock=F("stock") + item.quantity
                        )
                    order.status = "cancelled"
                    order.session = ""
                else:
                    continue
                order.save()
