from django.urls import path
from . import views

urlpatterns = [

    path('admin-dashboard/', views.dashboard, name='admin_dashboard'),


    path('products/', views.admin_products, name='admin_products'),
    path('add-product/', views.add_product, name='add_product'),
    path('edit-product/<int:id>/', views.edit_product, name='edit_product'),
    path('delete-product/<int:id>/', views.delete_product, name='delete_product'),

    
    path('categories/', views.admin_categories, name='admin_categories'),
    path('add-category/', views.add_category, name='add_category'),
    path('edit-category/<int:id>/', views.edit_category, name='edit_category'),
    path('delete-category/<int:id>/', views.delete_category, name='delete_category'),

    
    path('orders/', views.admin_orders, name='admin_orders'),
    path('update-order-status/<int:id>/', views.update_order_status, name='update_order_status'),
    
    
    path('customers/', views.admin_customers, name='admin_customers'),
    path('customer-status/<int:id>/', views.toggle_customer_status, name='toggle_customer_status'),
    
    
    path('coupons/', views.admin_coupons, name='admin_coupons'),
    path('add-coupon/', views.add_coupon, name='add_coupon'),
    path('delete-coupon/<int:id>/', views.delete_coupon, name='delete_coupon'),
    path('toggle-coupon/<int:id>/', views.toggle_coupon, name='toggle_coupon'),
    path('edit-coupon/<int:id>/', views.edit_coupon, name='edit_coupon'),
    
    path("revenue/", views.revenue_management, name="revenue"),

]
