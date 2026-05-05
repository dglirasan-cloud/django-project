"""
URL routing for the store app.
"""

from django.urls import path

from . import views

urlpatterns = [
    # Auth
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('', views.dashboard, name='dashboard'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/weekly-sales-data/', views.weekly_sales_data, name='weekly_sales_data'),
    path('dashboard/category-sales-data/', views.category_sales_data, name='category_sales_data'),

    # Inventory
    path('inventory/', views.inventory_list, name='inventory_list'),
    path('inventory/<int:pk>/', views.product_detail, name='product_detail'),

    # Shop
    path('shop/', views.shop_list, name='shop_list'),

    # Orders
    path('orders/', views.order_list, name='order_list'),
    path('orders/<int:pk>/', views.order_detail, name='order_detail'),

    # Attendance
    path('attendance/', views.attendance_list, name='attendance_list'),
]
