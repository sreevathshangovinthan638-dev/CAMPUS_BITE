from django.db import models


class Food(models.Model):
    name = models.CharField(max_length=100)
    stock = models.PositiveIntegerField(default=30)
    desc = models.TextField(blank=True)
    price = models.IntegerField()
    image = models.URLField(blank=True, null=True)
    category = models.CharField(max_length=100, default="Pure Veg")

    def __str__(self):
        return self.name


class Order(models.Model):
    owner = models.ForeignKey("auth.User", on_delete=models.PROTECT)
    slot = models.ForeignKey("Slot", on_delete=models.PROTECT, null=True, blank=True)
    paid = models.BooleanField(default=False)
    session = models.CharField(max_length=255, blank=True)
    PAYMENT_CHOICES = (
        ("cash", "Cash"),
        ("stripe", "Stripe test"),
    )

    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("preparing", "Preparing"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    )

    customer_name = models.CharField(max_length=100)
    customer_phone = models.CharField(max_length=15)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES)
    total_amount = models.IntegerField(default=0)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id} - {self.customer_name}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    food = models.ForeignKey(Food, on_delete=models.CASCADE)
    food_name = models.CharField(max_length=100)
    price = models.IntegerField()
    quantity = models.IntegerField()
    total = models.IntegerField()

    def __str__(self):
        return self.food_name


class Booking(models.Model):
    owner = models.ForeignKey("auth.User", on_delete=models.PROTECT)

    class Meta:
        unique_together = ("date", "time")

    customer_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    guests = models.IntegerField()
    date = models.DateField()
    time = models.TimeField()
    status = models.CharField(max_length=50, default="Booked")


class Offer(models.Model):
    title = models.CharField(max_length=100)
    desc = models.TextField()
    discount = models.CharField(max_length=50)


from django.contrib.auth.models import User


class Slot(models.Model):
    start = models.DateTimeField(unique=True)
    capacity = models.PositiveIntegerField(default=10)

    def __str__(self):
        return str(self.start)


class Coupon(models.Model):
    code = models.CharField(max_length=24, unique=True)
    percent = models.PositiveIntegerField()
    active = models.BooleanField(default=True)


class Feedback(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE)
    stars = models.PositiveSmallIntegerField()
    comment = models.TextField()


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name
