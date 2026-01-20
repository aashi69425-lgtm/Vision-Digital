import os
import uuid
from django.db import models
from django.conf import settings


def product_image_upload_to(instance, filename):
    """
    Generates a unique filename for each uploaded image.
    Format: <uuid4>.<extension>
    """
    ext = filename.split('.')[-1]  # get file extension
    unique_filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join("products/", unique_filename)
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, related_name="products", on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to=product_image_upload_to, blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.name


# -----------------------------
# Shopping Cart
# -----------------------------
class Cart(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def total_price(self):
        return sum(item.total_price() for item in self.items.all())

    def __str__(self):
        return f"Cart #{self.id} for {self.user}" if self.user else f"Cart #{self.id}"

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def total_price(self):
        return self.product.price * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.product.name} in Cart #{self.cart.id}"
# -----------------------------
# Orders & Payments
# -----------------------------
class OrderStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        PAID = "paid", "Paid"
        SHIPPED = "shipped", "Shipped"
        DELIVERED = "delivered", "Delivered"


class Order(models.Model):


    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    full_name = models.CharField(max_length=100)
    items = models.ManyToManyField('Product', through='OrderItem',default="")
    email = models.EmailField()
    address = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=OrderStatus.choices, default=OrderStatus.PENDING)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"Order #{self.id} by {self.user.username}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="order_items",default="")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def total_price(self):
        return self.price * self.quantity
    
    def __str__(self):
        return f"{self.quantity} * {self.product}"

class orderDetails(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="order_details")
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.DecimalField(max_digits=10, decimal_places=0,default=0)
    address = models.TextField()

    def __str__(self):
        return f"Details for Order #{self.order.id} by {self.full_name}"


