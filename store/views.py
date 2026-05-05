"""
Views for the AgriPet Livestock & Pet Store System.
"""

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import (
    Attendance, Customer, Order, OrderItem,
    PaymentProof, Product, SaleReport, Staff, Store,
)


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect(request.GET.get('next', 'dashboard'))
        messages.error(request, 'Invalid username or password.')

    return render(request, 'store/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

@login_required
def dashboard(request):
    today = timezone.now().date()

    today_sales = SaleReport.objects.filter(sale_date=today).aggregate(
        total=Sum('total_price')
    )['total'] or 0

    total_stock = Product.objects.aggregate(total=Sum('stock'))['total'] or 0
    low_stock_count = Product.objects.filter(stock__lt=5, stock__gt=0).count()
    out_of_stock_count = Product.objects.filter(stock=0).count()

    recent_orders = Order.objects.select_related('customer', 'store').order_by('-created_at')[:10]
    pending_orders = Order.objects.filter(status='pending').count()

    context = {
        'today_sales': today_sales,
        'total_stock': total_stock,
        'low_stock_count': low_stock_count,
        'out_of_stock_count': out_of_stock_count,
        'recent_orders': recent_orders,
        'pending_orders': pending_orders,
    }
    return render(request, 'store/dashboard.html', context)


@login_required
def weekly_sales_data(request):
    """JSON endpoint for weekly sales chart."""
    from datetime import timedelta
    today = timezone.now().date()
    labels = []
    data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        total = SaleReport.objects.filter(sale_date=day).aggregate(
            total=Sum('total_price')
        )['total'] or 0
        labels.append(day.strftime('%a'))
        data.append(float(total))
    return JsonResponse({'labels': labels, 'data': data})


@login_required
def category_sales_data(request):
    """JSON endpoint for category sales chart."""
    results = (
        SaleReport.objects
        .values('product__category')
        .annotate(total=Sum('total_price'))
        .order_by('-total')
    )
    labels = [r['product__category'] for r in results]
    data = [float(r['total']) for r in results]
    return JsonResponse({'labels': labels, 'data': data})


# ---------------------------------------------------------------------------
# Inventory
# ---------------------------------------------------------------------------

@login_required
def inventory_list(request):
    products = Product.objects.select_related('store').all()

    store_id = request.GET.get('store')
    category = request.GET.get('category')
    search = request.GET.get('search', '').strip()

    if store_id:
        products = products.filter(store_id=store_id)
    if category:
        products = products.filter(category=category)
    if search:
        products = products.filter(
            Q(name__icontains=search) | Q(description__icontains=search)
        )

    context = {
        'products': products,
        'stores': Store.objects.all(),
        'categories': Product.CATEGORY_CHOICES,
        'selected_store': store_id,
        'selected_category': category,
        'search': search,
    }
    return render(request, 'store/inventory_list.html', context)


@login_required
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'store/product_detail.html', {'product': product})


# ---------------------------------------------------------------------------
# Shop / Cart
# ---------------------------------------------------------------------------

@login_required
def shop_list(request):
    products = Product.objects.filter(stock__gt=0).select_related('store')

    store_id = request.GET.get('store')
    category = request.GET.get('category')
    search = request.GET.get('search', '').strip()

    if store_id:
        products = products.filter(store_id=store_id)
    if category:
        products = products.filter(category=category)
    if search:
        products = products.filter(name__icontains=search)

    stores = Store.objects.all()
    context = {
        'products': products,
        'stores': stores,
        'categories': Product.CATEGORY_CHOICES,
        'selected_store': store_id,
        'selected_category': category,
        'search': search,
    }
    return render(request, 'store/shop_list.html', context)


# ---------------------------------------------------------------------------
# Orders
# ---------------------------------------------------------------------------

@login_required
def order_list(request):
    orders = Order.objects.select_related('customer', 'store').all()

    status = request.GET.get('status')
    store_id = request.GET.get('store')
    if status:
        orders = orders.filter(status=status)
    if store_id:
        orders = orders.filter(store_id=store_id)

    context = {
        'orders': orders,
        'stores': Store.objects.all(),
        'status_choices': Order.STATUS_CHOICES,
        'selected_status': status,
        'selected_store': store_id,
    }
    return render(request, 'store/order_list.html', context)


@login_required
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.select_related('customer', 'store').prefetch_related('orderitem_set__product'),
        pk=pk,
    )
    return render(request, 'store/order_detail.html', {'order': order})


# ---------------------------------------------------------------------------
# Attendance
# ---------------------------------------------------------------------------

@login_required
def attendance_list(request):
    records = Attendance.objects.select_related('staff', 'staff__store').all()

    store_id = request.GET.get('store')
    date_filter = request.GET.get('date')
    if store_id:
        records = records.filter(staff__store_id=store_id)
    if date_filter:
        records = records.filter(date=date_filter)

    context = {
        'records': records,
        'stores': Store.objects.all(),
        'selected_store': store_id,
        'selected_date': date_filter,
    }
    return render(request, 'store/attendance_list.html', context)
