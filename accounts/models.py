from django.db import models
from django.contrib.auth.hashers import make_password, check_password
from decimal import Decimal

# -------------------------
# Custom User
# -------------------------
class CustomUser(models.Model):
    ROLE_CHOICES = [
        ('user', 'User'),
        ('restaurant', 'Restaurant'),
        ('delivery', 'Delivery'),
    ]

    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=255)  # hashed password
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    # User fields
    name = models.CharField(max_length=100, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)

    # Delivery fields
    mobile = models.CharField(max_length=20, blank=True, null=True)
    location_of_work = models.CharField(max_length=100, blank=True, null=True)

    # Restaurant fields
    restaurant_name = models.CharField(max_length=100, blank=True, null=True)
    restaurant_address = models.TextField(blank=True, null=True)
    restaurant_image = models.ImageField(upload_to="restaurant_images/", blank=True, null=True)

    # -------------------------
    # Password helper methods
    # -------------------------
    def set_password(self, raw_password):
        self.password = make_password(raw_password)
        self.save(update_fields=['password'])

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)

    def __str__(self):
        return self.username


# -------------------------
# Menu Item (Restaurant Food Items)
# -------------------------
class MenuItem(models.Model):
    restaurant = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        limit_choices_to={"role": "restaurant"}
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    image = models.ImageField(upload_to="menu_images/", blank=True, null=True)
    available = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} - ₹{self.price}"


# -------------------------
# Order
# -------------------------
class Order(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("preparing", "Preparing"),
        ("ready", "Ready for Pickup"),
        ("out_for_delivery", "Out for Delivery"),
        ("delivered", "Delivered"),
        ("cancelled", "Cancelled"),
    ]

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name="orders",
        limit_choices_to={"role": "user"}
    )
    restaurant = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name="restaurant_orders",
        limit_choices_to={"role": "restaurant"}
    )
    delivery_boy = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="deliveries",
        limit_choices_to={"role": "delivery"}
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    # Railway specific fields
    pnr_number = models.CharField(max_length=20, blank=True, null=True)
    train_number = models.CharField(max_length=10, blank=True, null=True)
    coach_number = models.CharField(max_length=5, blank=True, null=True)
    seat_number = models.CharField(max_length=5, blank=True, null=True)

    def __str__(self):
        return f"Order #{self.id} by {self.user.username}"


# -------------------------
# Order Item (Cart items inside an Order)
# -------------------------
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity} x {self.menu_item.name}"

    def get_total_price(self):
        return self.menu_item.price * self.quantity


# -------------------------
# Payment
# -------------------------
class Payment(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="payment")
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    upi_id = models.CharField(max_length=100, blank=True, null=True)
    qr_code_url = models.URLField()
    status = models.CharField(max_length=20, default="pending")  # optional: track payment status

    def __str__(self):
        return f"Payment for Order #{self.order.id} - ₹{self.amount}"
