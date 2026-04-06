from django.urls import path
from . import views

urlpatterns = [

    
    path('cart/', views.cart_view, name='cart'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('remove-from-cart/<int:cart_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('increase/<int:cart_id>/', views.increase_quantity, name='increase_quantity'),
    path('decrease/<int:cart_id>/', views.decrease_quantity, name='decrease_quantity'),

    
    path('checkout/', views.checkout_view, name='checkout'),

    
    path('payment/', views.payment_view, name='payment'),

    
    path('place-order/', views.place_order, name='place_order'),

    
    path('stripe-checkout/', views.stripe_checkout, name='stripe_checkout'),
    path('stripe-success/', views.stripe_success, name='stripe_success'),

    
    path('apply-coupon/<int:coupon_id>/', views.apply_coupon, name='apply_coupon'),

    
    path('order-success/<int:order_id>/', views.order_success, name='order_success'),

    
    path('my-orders/', views.my_orders, name='my_orders'),
    path('order-details/<int:order_id>/', views.order_details, name='order_details'),

    
    path('profile/', views.profile_view, name='profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),

    
    
    path('edit-address/<int:address_id>/', views.edit_address, name='edit_address'),
    path('delete-address/<int:address_id>/', views.delete_address, name='delete_address'),
    path('wallet/', views.wallet_view, name='wallet'),
    path('cancel-order/<int:order_id>/', views.cancel_order, name='cancel_order'),
    
path('add-address/', views.add_address, name='add_address'),


path('add-address-profile/', views.add_address_profile, name='add_address_profile'),

path('remove-coupon/', views.remove_coupon, name='remove_coupon'),

]