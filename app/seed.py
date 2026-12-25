from core.models import *
from django.utils import timezone
from datetime import timedelta
for name,category,price in [('Masala dosa','Breakfast',65),('Idli','Breakfast',30),('Veg biryani','Lunch',95),('Lemon rice','Lunch',55),('Filter coffee','Drinks',25),('Mango lassi','Drinks',60)]:
 Category.objects.get_or_create(name=category)
 Food.objects.get_or_create(name=name,defaults=dict(category=category,price=price))
Coupon.objects.get_or_create(code="HELLO10",defaults=dict(percent=10))
for i in range(1,9):
 Slot.objects.get_or_create(start=timezone.now().replace(minute=0,second=0,microsecond=0)+timedelta(hours=i))

