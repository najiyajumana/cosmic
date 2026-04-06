from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from products.models import Product
from decimal import Decimal






# ================= CART MODEL =================
class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)

    quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    def total_price(self):
        return self.product.price * self.quantity

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"


# ================= ADDRESS MODEL =================
class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)

    address_line = models.TextField()
    city = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)

    address_type = models.CharField(
        max_length=10,
        choices=[("Home", "Home"), ("Work", "Work")]
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.city}"


#--------------------coupon code------------------------------
class Coupon(models.Model):
    code = models.CharField(max_length=50, unique=True)
    discount = models.IntegerField()

    min_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    valid_from = models.DateTimeField(default=timezone.now)
    valid_to = models.DateTimeField()

    per_user_limit = models.PositiveIntegerField(default=1)

    active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    
    def is_valid(self, user, cart_total):

        if not self.active:
            return False, "Coupon inactive"

        if timezone.now() > self.valid_to:
            return False, "Coupon expired"

        if timezone.now() < self.valid_from:
            return False, "Coupon not started"

        if cart_total < self.min_amount:
            return False, f"Minimum ₹{self.min_amount} required"

        user_used = CouponUsage.objects.filter(user=user, coupon=self).count()

        if user_used >= self.per_user_limit:
            return False, "Already used"

        return True, "Valid"

    
    def calculate_discount(self, cart_total):

        cart_total = Decimal(cart_total)
        discount_percent = Decimal(self.discount)

        discount = (cart_total * discount_percent) / Decimal(100)

        return discount

    def __str__(self):
        return self.code

# ================= COUPON USAGE =================
class CouponUsage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE)
    used_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} used {self.coupon.code}"



# ================= ORDER MODEL =================
class Order(models.Model):

    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Processing", "Processing"),
        ("Shipped", "Shipped"),
        ("Delivered", "Delivered"),
        ("Cancelled", "Cancelled"),
    ]

    PAYMENT_CHOICES = [
        ("COD", "Cash on Delivery"),
        ("Stripe", "Online Payment"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)

    
    name = models.CharField(max_length=100, default="N/A")
    phone = models.CharField(max_length=15, default="0000000000")
    address_line = models.TextField(default="N/A")
    city = models.CharField(max_length=100, default="N/A")
    pincode = models.CharField(max_length=10, default="000000")

    coupon = models.ForeignKey(
        Coupon,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    total_price = models.DecimalField(max_digits=10, decimal_places=2)

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_CHOICES,
        default="COD"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Pending"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id} - {self.user.username}"

# ================= ORDER ITEM MODEL =================
class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items"
    )

    product = models.ForeignKey(Product, on_delete=models.CASCADE)

    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def total_price(self):
        return self.quantity * self.price

    def __str__(self):
        return self.product.name


# ================= WALLET =================
class Wallet(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.user.username} Wallet"


# ================= WALLET TRANSACTION =================
class WalletTransaction(models.Model):
    wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE)

    amount = models.DecimalField(max_digits=10, decimal_places=2)

    transaction_type = models.CharField(
        max_length=10,
        choices=[("credit", "Credit"), ("debit", "Debit")]
    )

    description = models.CharField(max_length=255)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.wallet.user.username} - {self.transaction_type}"