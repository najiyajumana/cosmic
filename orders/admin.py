from django.contrib import admin
from .models import Cart, Order, OrderItem, Address,Coupon
admin.site.register(Cart)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(Address)
admin.site.register(Coupon)