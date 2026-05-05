"""
Django admin configuration for the AgriPet Livestock & Pet Store System.
"""

from django.contrib import admin
from django.utils.html import format_html

from .models import (
    Store, Product, Customer, Order, OrderItem,
    PaymentProof, SaleReport, Staff, Attendance,
)


# ---------------------------------------------------------------------------
# Store
# ---------------------------------------------------------------------------

@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = ('name', 'store_type', 'product_count', 'created_at')
    list_filter = ('store_type',)
    search_fields = ('name',)

    def product_count(self, obj):
        return obj.product_count()
    product_count.short_description = 'Products'


# ---------------------------------------------------------------------------
# Product
# ---------------------------------------------------------------------------

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'store', 'formatted_price', 'stock_badge', 'updated_at')
    list_filter = ('store', 'category')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')

    def formatted_price(self, obj):
        return f'₱{obj.price:,.2f}'
    formatted_price.short_description = 'Price'

    def stock_badge(self, obj):
        if obj.stock == 0:
            colour = 'red'
        elif obj.stock < 5:
            colour = 'orange'
        else:
            colour = 'green'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>', colour, obj.stock
        )
    stock_badge.short_description = 'Stock'


# ---------------------------------------------------------------------------
# Customer
# ---------------------------------------------------------------------------

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact', 'email', 'order_count', 'created_at')
    search_fields = ('name', 'contact', 'email')

    def order_count(self, obj):
        return obj.order_count()
    order_count.short_description = 'Orders'


# ---------------------------------------------------------------------------
# Order & OrderItem
# ---------------------------------------------------------------------------

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1
    fields = ('product', 'quantity', 'unit_price', 'subtotal')
    readonly_fields = ('subtotal',)


class PaymentProofInline(admin.StackedInline):
    model = PaymentProof
    extra = 0
    fields = ('proof_type', 'image', 'verified', 'verified_by', 'notes')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'customer', 'store', 'status_badge', 'formatted_total', 'created_at')
    list_filter = ('status', 'store')
    search_fields = ('order_number', 'customer__name')
    readonly_fields = ('order_number', 'created_at', 'updated_at')
    inlines = [OrderItemInline, PaymentProofInline]

    def status_badge(self, obj):
        colours = {
            'pending': 'orange',
            'confirmed': 'blue',
            'completed': 'green',
            'cancelled': 'red',
        }
        colour = colours.get(obj.status, 'grey')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            colour, obj.get_status_display()
        )
    status_badge.short_description = 'Status'

    def formatted_total(self, obj):
        return f'₱{obj.total_amount:,.2f}'
    formatted_total.short_description = 'Total'


# ---------------------------------------------------------------------------
# Payment Proof
# ---------------------------------------------------------------------------

@admin.register(PaymentProof)
class PaymentProofAdmin(admin.ModelAdmin):
    list_display = ('order', 'proof_type', 'verification_badge', 'verified_by', 'uploaded_at')
    list_filter = ('verified', 'proof_type')
    search_fields = ('order__order_number', 'verified_by')
    readonly_fields = ('uploaded_at', 'image_preview')

    def verification_badge(self, obj):
        if obj.verified:
            return format_html('<span style="color: green; font-weight: bold;">✓ VERIFIED</span>')
        return format_html('<span style="color: red; font-weight: bold;">✗ PENDING</span>')
    verification_badge.short_description = 'Status'

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height: 200px; max-width: 300px;" />', obj.image.url
            )
        return '(no image)'
    image_preview.short_description = 'Preview'


# ---------------------------------------------------------------------------
# Sale Report
# ---------------------------------------------------------------------------

@admin.register(SaleReport)
class SaleReportAdmin(admin.ModelAdmin):
    list_display = ('product', 'store', 'quantity_sold', 'formatted_total', 'sale_date')
    list_filter = ('store', 'sale_date')
    search_fields = ('product__name',)
    date_hierarchy = 'sale_date'

    def formatted_total(self, obj):
        return f'₱{obj.total_price:,.2f}'
    formatted_total.short_description = 'Total Price'


# ---------------------------------------------------------------------------
# Staff & Attendance
# ---------------------------------------------------------------------------

class AttendanceInline(admin.TabularInline):
    model = Attendance
    extra = 1
    fields = ('date', 'time_in', 'time_out', 'status', 'notes')


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ('name', 'role', 'store', 'contact', 'active_badge', 'hire_date')
    list_filter = ('store', 'role', 'is_active')
    search_fields = ('name', 'contact', 'email')
    inlines = [AttendanceInline]

    def active_badge(self, obj):
        if obj.is_active:
            return format_html('<span style="color: green; font-weight: bold;">● Active</span>')
        return format_html('<span style="color: grey;">○ Inactive</span>')
    active_badge.short_description = 'Status'


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('staff', 'date', 'time_in', 'time_out', 'status', 'notes')
    list_filter = ('status', 'staff__store', 'date')
    search_fields = ('staff__name',)
    date_hierarchy = 'date'
