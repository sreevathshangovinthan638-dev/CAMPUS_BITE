from .base import *
from .models import *
from django.utils import timezone as tz
from django.http import HttpResponse
from datetime import datetime, timedelta
from django.db.models import Count, Sum, Q
from django.shortcuts import get_object_or_404 as get
import os
from django.core.signing import Signer
from secrets import compare_digest


def pickup_code(order):
    return Signer(salt="campus.collection").signature(
        f"{order.pk}:{order.owner_id}:{order.created_at.isoformat()}"
    )[:12]


@dispatch
def workspace(u, role, d, a):
    staff = u.is_staff
    orders = Order.objects.order_by("-pk")
    if not staff:
        orders = orders.filter(owner=u)
    now = tz.now()
    key = os.getenv("STRIPE_TEST_KEY", "")
    sandbox = key.startswith("sk_test_")
    faculty = role == "faculty" and u.has_perm("core.view_slot")

    def room(s):
        return (
            s.capacity
            - s.order_set.exclude(status="cancelled").count()
            - (1 if settings.CAMPUS and not faculty and s.capacity > 1 else 0)
        )

    if a == "order":
        cart = d["cart"]
        require(isinstance(cart, dict) and 0 < len(cart) <= 50)
        slot = None
        if settings.CAMPUS:
            slot = get(Slot.objects.select_for_update(), pk=d["slot"], start__gt=now)
            require(room(slot) > 0, "Pickup full")
        pay = d.get("pay", "cash")
        require(pay == "cash" or (sandbox and pay == "stripe"))
        o = Order.objects.create(
            owner=u, customer_name=u.username, payment_method=pay, slot=slot
        )
        for k in sorted(cart):
            f = get(Food.objects.select_for_update(), pk=int(k))
            n = cart[k]
            require(
                type(n) == int and 0 < n <= f.stock and f.price > 0,
                "Insufficient stock",
            )
            f.stock -= n
            f.save()
            o.items.create(
                food=f, food_name=f.name, price=f.price, quantity=n, total=f.price * n
            )
            o.total_amount += f.price * n
        if d.get("coupon"):
            c = get(Coupon, code=d["coupon"], active=True, percent__lt=100)
            o.total_amount -= o.total_amount * c.percent // 100
        o.save()
        if pay == "stripe":
            import stripe

            url = os.getenv("RETURN_URL", "http://127.0.0.1:5175/")
            session = stripe.checkout.Session.create(
                api_key=key,
                mode="payment",
                success_url=url,
                cancel_url=url,
                line_items=[
                    dict(
                        price_data=dict(
                            currency="inr",
                            unit_amount=o.total_amount * 100,
                            product_data=dict(name=f"Order {o.pk}"),
                        ),
                        quantity=1,
                    )
                ],
            )
            o.session = session.id
            o.save()
            return {"url": session.url}
    elif a in ("verify", "status", "bill", "rate"):
        o = get(orders.select_for_update(), pk=d["id"])
        if a == "verify":
            import stripe

            require(sandbox and o.session)
            s = stripe.checkout.Session.retrieve(o.session, api_key=key)
            require(
                s.payment_status == "paid"
                and s.amount_total == o.total_amount * 100
                and s.currency == "inr",
                "Payment not confirmed",
            )
            o.paid = True
            o.save()
        if a == "status":
            if not staff:
                raise PermissionDenied()
            require(o.payment_method == "cash" or o.paid, "Verify payment first")
            require(o.status in ["pending", "preparing"])
            if o.status == "preparing":
                code = d.get("code", "")
                require(
                    isinstance(code, str)
                    and code.isascii()
                    and compare_digest(code, pickup_code(o)),
                    "Invalid pickup code",
                )
            o.status = {"pending": "preparing", "preparing": "completed"}[o.status]
            if o.status == "completed":
                o.paid = True
            o.save()
        if a == "bill":
            from reportlab.pdfgen.canvas import Canvas

            r = HttpResponse(content_type="application/pdf")
            pdf = Canvas(r)
            pdf.drawString(
                40,
                790,
                f"Bill #{o.pk}   {o.customer_name}   {o.created_at:%Y-%m-%d}   "
                + ("Paid" if o.paid else "Unpaid"),
            )
            for j, l in enumerate(o.items.all()):
                pdf.drawString(
                    40,
                    755 - j * 13,
                    f"{l.food_name[:42]}  x {l.quantity} @ {l.price} = INR {l.total}",
                )
            pdf.drawString(40, 60, f"Total after offers INR {o.total_amount}")
            pdf.save()
            return r
        if a == "rate":
            require(
                o.status == "completed" and o.owner == u and 1 <= int(d["stars"]) <= 5
            )
            Feedback.objects.update_or_create(
                order=o, defaults=dict(stars=d["stars"], comment=d["comment"][:500])
            )
    elif a == "book":
        t = tz.make_aware(datetime.fromisoformat(d["when"]))
        require(
            t > now
            and 1 <= int(d["guests"]) <= 10
            and t.minute in (0, 30)
            and not t.second
            and not t.microsecond
        )
        Booking.objects.create(
            owner=u,
            customer_name=u.username,
            phone=d["phone"][:15],
            date=t.date(),
            time=t.time(),
            guests=d["guests"],
        )
    elif a == "slot" and settings.CAMPUS:
        if not staff:
            raise PermissionDenied()
        start = tz.make_aware(datetime.fromisoformat(d["start"]))
        capacity = int(d["capacity"])
        require(start > now and 0 <= capacity <= 500)
        slot, _ = Slot.objects.select_for_update().get_or_create(start=start)
        require(
            slot.order_set.exclude(status="cancelled").count() <= capacity,
            "Existing orders exceed capacity",
        )
        slot.capacity = capacity
        slot.save()
    elif a == "category":
        if not staff:
            raise PermissionDenied()
        old = get(Category.objects.select_for_update(), pk=d["id"])
        name = d["name"].strip()
        require(0 < len(name) <= 100)
        Food.objects.filter(category=old.name).update(category=name)
        old.name = name
        old.save()
    elif a == "food":
        if not staff:
            raise PermissionDenied()
        require(
            0 < int(d["price"]) < 100000
            and 0 <= int(d["stock"]) <= 10000
            and 0 < len(d["name"]) <= 100
        )
        cat = Category.objects.get_or_create(name=d["category"][:100])[0]
        Food.objects.update_or_create(
            name=d["name"],
            defaults=dict(price=d["price"], stock=d["stock"], category=cat.name),
        )
    elif a:
        raise ValidationError("Unknown action")
    foods = list(Food.objects.values().order_by("id"))
    if foods:
        from sklearn.feature_extraction.text import TfidfVectorizer

        history = " ".join(
            OrderItem.objects.filter(order__owner=u).values_list(
                "food__category", flat=True
            )
        )
        m = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4)).fit_transform(
            [f["category"] + " " + f["name"] for f in foods] + [history]
        )
        for f, v in zip(foods, (m[:-1] @ m[-1].T).toarray()):
            f["match"] = float(v[0])
        foods.sort(key=lambda f: -f["match"])
    # Keep the public demo usable across long-running container sessions.
    if settings.CAMPUS and os.getenv("CLOUD_DEMO") == "1":
        hour = now.replace(minute=0, second=0, microsecond=0)
        end = hour + timedelta(hours=8)
        if not Slot.objects.filter(start=end).exists():
            Slot.objects.bulk_create(
                [Slot(start=hour + timedelta(hours=i)) for i in range(1, 9)],
                ignore_conflicts=True,
            )
    slots = [
        dict(id=s.pk, label=str(tz.localtime(s.start))[:16], free=room(s))
        for s in Slot.objects.filter(start__gt=now).order_by("start")[:50]
        if room(s) > 0
    ]
    return dict(
        categories=list(Category.objects.values()) if staff else [],
        customers=(
            list(
                User.objects.filter(is_staff=False)
                .values("username", "is_active")
                .annotate(purchases=Count("order"))
                .order_by("-purchases")[:100]
            )
            if staff
            else []
        ),
        popular=(
            list(
                OrderItem.objects.filter(order__status="completed")
                .values("food_name")
                .annotate(units=Sum("quantity"))
                .order_by("-units")[:10]
            )
            if staff
            else []
        ),
        windows=(
            list(
                Slot.objects.filter(start__gt=now)
                .annotate(
                    taken=Count(
                        "order",
                        filter=Q(
                            order__status__in=["pending", "preparing", "completed"]
                        ),
                    )
                )
                .values("start", "capacity", "taken")
                .order_by("start")[:50]
            )
            if staff and settings.CAMPUS
            else []
        ),
        foods=foods,
        slots=sorted(slots, key=lambda s: -s["free"]),
        faculty=faculty,
        sandbox=sandbox,
        offers=list(Coupon.objects.filter(active=True).values()),
        bookings=list(Booking.objects.filter(owner=u).values()),
        sales=orders.filter(status="completed").aggregate(
            amount=Sum("total_amount"), count=Count("id")
        ),
        orders=[
            dict(
                id=o.pk,
                name=o.customer_name,
                total=o.total_amount,
                status=o.status,
                code=(
                    pickup_code(o)
                    if o.owner_id == u.pk and o.status in ("pending", "preparing")
                    else ""
                ),
                verify=bool(o.session and not o.paid),
                lines=", ".join(f"{l.quantity} × {l.food_name}" for l in o.items.all()),
                pickup=str(tz.localtime(o.slot.start))[:16] if o.slot else "",
            )
            for o in orders.select_related("slot").prefetch_related("items")[:100]
        ],
    )
