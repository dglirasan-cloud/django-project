"""
Models for the AgriPet Livestock & Pet Store System.

Covers: Store, Product, Customer, Order, OrderItem,
        PaymentProof, SaleReport, Staff, Attendance.
"""

import uuid
from datetime import date

from django.db import models
from django.utils import timezone


# ---------------------------------------------------------------------------
# Store
# ---------------------------------------------------------------------------

class Store(models.Model):
    STORE_TYPE_CHOICES = [
        ('livestock', 'Livestock Store'),
        ('agripet', 'AgriPet Store'),
    ]

    name = models.CharField(max_length=100)
    store_type = models.CharField(max_length=20, choices=STORE_TYPE_CHOICES)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def product_count(self):
        return self.product_set.count()


# ---------------------------------------------------------------------------
# Product / Inventory
# ---------------------------------------------------------------------------

class Product(models.Model):
    CATEGORY_CHOICES = [
        # Livestock
        ('chicken', 'Chicken'),
        ('pig', 'Pig'),
        ('duck', 'Duck'),
        ('goat', 'Goat'),
        ('cattle', 'Cattle'),
        # Pets
        ('dog', 'Dog'),
        ('cat', 'Cat'),
        ('bird', 'Bird'),
        ('rabbit', 'Rabbit'),
        # Feeds
        ('animal_feed', 'Animal Feed'),
        ('pet_food', 'Pet Food'),
        # Other
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    store = models.ForeignKey(Store, on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.store.name})'

    @property
    def is_low_stock(self):
        return self.stock < 5

    @property
    def is_out_of_stock(self):
        return self.stock == 0


# ---------------------------------------------------------------------------
# Customer
# ---------------------------------------------------------------------------

class Customer(models.Model):
    name = models.CharField(max_length=200)
    contact = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def order_count(self):
        return self.order_set.count()


# ---------------------------------------------------------------------------
# Order & OrderItem
# ---------------------------------------------------------------------------

def generate_order_number():
    today = timezone.now().strftime('%Y%m%d')
    suffix = uuid.uuid4().hex[:4].upper()
    return f'ORD-{today}-{suffix}'


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    order_number = models.CharField(
        max_length=30, unique=True, default=generate_order_number
    )
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    store = models.ForeignKey(Store, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.order_number} — {self.customer.name}'

    def recalculate_total(self):
        total = sum(item.subtotal for item in self.orderitem_set.all())
        self.total_amount = total
        self.save(update_fields=['total_amount'])


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        ordering = ['product__name']

    def __str__(self):
        return f'{self.product.name} x{self.quantity}'

    def save(self, *args, **kwargs):
        self.subtotal = self.unit_price * self.quantity
        super().save(*args, **kwargs)


# ---------------------------------------------------------------------------
# Payment Proof
# ---------------------------------------------------------------------------

class PaymentProof(models.Model):
    PROOF_TYPE_CHOICES = [
        ('receipt', 'Payment Receipt'),
        ('delivery', 'Delivery Proof'),
        ('other', 'Other Document'),
    ]

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment_proof')
    proof_type = models.CharField(max_length=20, choices=PROOF_TYPE_CHOICES, default='receipt')
    image = models.ImageField(upload_to='payment_proofs/')
    verified = models.BooleanField(default=False)
    verified_by = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        status = '✓ VERIFIED' if self.verified else '✗ PENDING'
        return f'Proof for {self.order.order_number} [{status}]'


# ---------------------------------------------------------------------------
# Sale Report
# ---------------------------------------------------------------------------

class SaleReport(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='sale_report')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity_sold = models.PositiveIntegerField()
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    sale_date = models.DateField(default=date.today)
    store = models.ForeignKey(Store, on_delete=models.CASCADE)

    class Meta:
        ordering = ['-sale_date']

    def __str__(self):
        return f'{self.product.name} — {self.quantity_sold} units on {self.sale_date}'


# ---------------------------------------------------------------------------
# Staff & Attendance
# ---------------------------------------------------------------------------

class Staff(models.Model):
    ROLE_CHOICES = [
        ('manager', 'Store Manager'),
        ('cashier', 'Cashier'),
        ('stock', 'Stock Handler'),
        ('delivery', 'Delivery Staff'),
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=200)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    store = models.ForeignKey(Store, on_delete=models.CASCADE)
    contact = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    hire_date = models.DateField(default=date.today)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Staff'

    def __str__(self):
        return f'{self.name} ({self.get_role_display()})'


class Attendance(models.Model):
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('leave', 'Leave'),
    ]

    staff = models.ForeignKey(Staff, on_delete=models.CASCADE)
    date = models.DateField(default=date.today)
    time_in = models.TimeField(null=True, blank=True)
    time_out = models.TimeField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='present')
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-date', 'staff__name']
        unique_together = ('staff', 'date')

    def __str__(self):
        return f'{self.staff.name} — {self.date} [{self.get_status_display()}]'
