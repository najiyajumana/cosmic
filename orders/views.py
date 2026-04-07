from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.conf import settings
import stripe
from orders.models import Address
from .models import Cart, Order, OrderItem, Address, Coupon,Wallet, WalletTransaction
from products.models import Product
from django.views.decorators.cache import never_cache
from .models import CouponUsage  
from django.utils import timezone
from django.contrib import messages

stripe.api_key = settings.STRIPE_SECRET_KEY


# ================= ADD TO CART =================
@login_required
def add_to_cart(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        product=product
    )

    if created:
        
        if product.stock > 0:
            cart_item.quantity = 1
            cart_item.save()
    else:
        
        if cart_item.quantity < product.stock:
            cart_item.quantity += 1
            cart_item.save()

    return redirect('cart')


# ================= CART PAGE =================
@login_required
@never_cache
def cart_view(request):

    cart_items = Cart.objects.filter(user=request.user)

    
    for item in cart_items:
        if item.quantity > item.product.stock:
            item.quantity = item.product.stock
            item.save()

    total = sum(item.total_price() for item in cart_items)

    return render(request, 'orders/cart.html', {
        'cart_items': cart_items,
        'total': total
    })

# ================= REMOVE CART =================
@login_required
def remove_from_cart(request, cart_id):

    cart_item = get_object_or_404(Cart, id=cart_id, user=request.user)
    cart_item.delete()

    return redirect('cart')


# ================= INCREASE QTY =================
@login_required
def increase_quantity(request, cart_id):

    cart_item = get_object_or_404(Cart, id=cart_id, user=request.user)

    
    if cart_item.quantity < cart_item.product.stock:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('cart')

# ================= DECREASE QTY =================
@login_required
def decrease_quantity(request, cart_id):

    cart_item = get_object_or_404(Cart, id=cart_id, user=request.user)

    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.save()

    return redirect('cart')


# ================= APPLY COUPON =================

@login_required
def apply_coupon(request, coupon_id):

    
    coupon = get_object_or_404(Coupon, id=coupon_id, active=True)

    
    cart_items = Cart.objects.filter(user=request.user)

    if not cart_items.exists():
        messages.error(request, "Your cart is empty")
        return redirect("cart")

    
    subtotal = sum(item.total_price() for item in cart_items)

    
    valid, message = coupon.is_valid(request.user, subtotal)

    if not valid:
        request.session["coupon_id"] = None
        messages.error(request, message)
        return redirect("checkout")

    
    request.session["coupon_id"] = coupon.id

    messages.success(request, f"Coupon '{coupon.code}' applied successfully!")

    return redirect("checkout")


@login_required
@never_cache
def checkout_view(request):

    cart_items = Cart.objects.filter(user=request.user)

    if not cart_items.exists():
        return redirect('cart')

    addresses = Address.objects.filter(user=request.user)

    today = timezone.now().date()

    
    coupons = Coupon.objects.filter(
        active=True,
        valid_from__lte=today,
        valid_to__gte=today
    )

    subtotal = sum(item.total_price() for item in cart_items)

    discount = 0
    coupon = None

    coupon_id = request.session.get("coupon_id")

    if coupon_id:
        coupon = Coupon.objects.filter(id=coupon_id).first()

        if coupon:
            valid, message = coupon.is_valid(request.user, subtotal)

            if valid:
                discount = coupon.calculate_discount(subtotal)
            else:
                request.session["coupon_id"] = None
                coupon = None

    total = subtotal - discount

    return render(request, "orders/checkout.html", {
        "cart_items": cart_items,
        "addresses": addresses,
        "coupons": coupons,
        "subtotal": subtotal,
        "discount": discount,
        "total": total,
        "coupon": coupon,
        "today": today   
    })

# ================= PAYMENT PAGE =================
@login_required
@never_cache
def payment_view(request):

    cart_items = Cart.objects.filter(user=request.user)

    if not cart_items.exists():
        return redirect("cart")

    if request.method == "POST":
        request.session["address_id"] = request.POST.get("address")
        return redirect("payment")

    subtotal = sum(item.total_price() for item in cart_items)

    discount = 0
    coupon_id = request.session.get("coupon_id")

    if coupon_id:
        coupon = Coupon.objects.get(id=coupon_id)

        valid, message = coupon.is_valid(request.user, subtotal)

        if valid:
            discount = coupon.calculate_discount(subtotal)
        else:
            request.session["coupon_id"] = None

    total = subtotal - discount

    wallet, created = Wallet.objects.get_or_create(user=request.user)

    return render(request, "orders/payment.html", {
        "cart_items": cart_items,
        "total": total,
        "wallet": wallet
    })

# ================= ADD ADDRESS =================
@login_required
def add_address(request):

    if request.method == "POST":

        name = request.POST.get("name", "").strip()
        phone = request.POST.get("phone", "").strip()
        address_line = request.POST.get("address_line", "").strip()
        city = request.POST.get("city", "").strip()
        pincode = request.POST.get("pincode", "").strip()
        address_type = request.POST.get("address_type")

        
        if not name or not phone or not address_line or not city or not pincode:
            return redirect("checkout")

        
        if not phone.isdigit() or len(phone) != 10:
            return redirect("checkout")

        
        if not pincode.isdigit() or len(pincode) != 6:
            return redirect("checkout")

        Address.objects.create(
            user=request.user,
            name=name,
            phone=phone,
            address_line=address_line,
            city=city,
            pincode=pincode,
            address_type=address_type,
        )

    return redirect("checkout")

#---------place order-----------------


@login_required
def place_order(request):

    if request.method == "POST":

        payment_method = request.POST.get("payment_method")
        address_id = request.session.get("address_id")

        if not address_id:
            return redirect("checkout")

        if payment_method == "online":
            return redirect("stripe_checkout")

        address = get_object_or_404(Address, id=address_id, user=request.user)
        cart_items = Cart.objects.filter(user=request.user)

        
        for item in cart_items:
            if item.quantity > item.product.stock:
                return redirect("cart")

        subtotal = sum(item.total_price() for item in cart_items)

        coupon_id = request.session.get("coupon_id")

        discount = 0
        coupon = None

        # ================= COUPON =================
        if coupon_id:
            coupon = Coupon.objects.filter(id=coupon_id).first()

            if coupon:
                valid, message = coupon.is_valid(request.user, subtotal)

                if valid:
                    discount = coupon.calculate_discount(subtotal)

                    
                    CouponUsage.objects.create(
                        user=request.user,
                        coupon=coupon
                    )
                else:
                    coupon = None

        total = subtotal - discount

        # ================= WALLET =================
        if payment_method == "wallet":

            wallet, created = Wallet.objects.get_or_create(user=request.user)

            if wallet.balance < total:
                return redirect("payment")

            wallet.balance -= total
            wallet.save()

            WalletTransaction.objects.create(
                wallet=wallet,
                amount=total,
                transaction_type="debit",
                description=f"Payment for Order #{request.user.id}"
            )

            payment_type = "Wallet"

        # ================= COD =================
        else:
            payment_type = "COD"

        # ================= CREATE ORDER =================
        order = Order.objects.create(
            user=request.user,
            name=address.name,
            phone=address.phone,
            address_line=address.address_line,
            city=address.city,
            pincode=address.pincode,
            coupon=coupon,
            total_price=total,
            payment_method=payment_type
        )

        
        for item in cart_items:

            product = item.product

            
            product.stock -= item.quantity
            product.save()

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=item.quantity,
                price=product.price
            )

        
        cart_items.delete()

        
        request.session["coupon_id"] = None
        request.session["address_id"] = None

        return redirect("order_success", order_id=order.id)

    return redirect("checkout")

# ================= STRIPE CHECKOUT =================
@login_required
def stripe_checkout(request):

    cart_items = Cart.objects.filter(user=request.user)

    if not cart_items.exists():
        return redirect("cart")

    subtotal = sum(item.total_price() for item in cart_items)  

    discount = 0
    coupon_id = request.session.get("coupon_id")

    if coupon_id:
        coupon = Coupon.objects.get(id=coupon_id)

        valid, message = coupon.is_valid(request.user, subtotal)

        if valid:
            discount = coupon.calculate_discount(subtotal)
        else:
            request.session["coupon_id"] = None

    total = subtotal - discount

    request.session["stripe_total"] = float(total)  # store safely

    checkout_session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        customer_email=request.user.email or "test@gmail.com",

        line_items=[{
            'price_data': {
                'currency': 'inr',
                'product_data': {
                    'name': 'Cosmiq Order',
                },
                'unit_amount': int(float(total) * 100),  
            },
            'quantity': 1,
        }],

        mode='payment',

        success_url=request.build_absolute_uri('/orders/stripe-success/'),
        cancel_url=request.build_absolute_uri('/orders/checkout/')
    )

    return redirect(checkout_session.url)

# ================= STRIPE SUCCESS =================
@login_required
@never_cache
def stripe_success(request):

    cart_items = Cart.objects.filter(user=request.user)

    address_id = request.session.get("address_id")

    if not address_id:
        return redirect("checkout")

    address = get_object_or_404(Address, id=address_id, user=request.user)

    subtotal = request.session.get("stripe_total")

    
    order = Order.objects.create(
        user=request.user,
        name=address.name,
        phone=address.phone,
        address_line=address.address_line,
        city=address.city,
        pincode=address.pincode,
        total_price=subtotal,
        payment_method="Stripe",
        status="Delivered"   
    )

    
    for item in cart_items:

        product = item.product

        
        product.stock -= item.quantity
        product.save()

        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=item.quantity,
            price=product.price
        )

    
    cart_items.delete()

    
    request.session["address_id"] = None
    request.session["stripe_total"] = None

    return render(request, "orders/payment_success.html", {
        "order": order
    })

# ================= ORDER SUCCESS =================
@login_required
@never_cache
def order_success(request, order_id):

    order = get_object_or_404(Order, id=order_id, user=request.user)

    return render(request, "orders/order_success.html", {
        "order": order
    })


# ================= MY ORDERS =================
@login_required
def my_orders(request):

    orders = Order.objects.filter(user=request.user).order_by("-created_at")

    return render(request, "orders/my_orders.html", {
        "orders": orders
    })


# ================= ORDER DETAILS =================
@login_required
def order_details(request, order_id):

    order = get_object_or_404(Order, id=order_id, user=request.user)

    items = order.items.all()

    return render(request, "orders/order_details.html", {
        "order": order,
        "items": items
    })



@login_required
def profile_view(request):

    user = request.user

    addresses = Address.objects.filter(user=user)

    return render(request, "orders/profile.html", {
        "user": user,
        "addresses": addresses
    })
# ================= EDIT PROFILE =================
@login_required
def edit_profile(request):

    user = request.user

    if request.method == "POST":

        user.first_name = request.POST.get("first_name")
        user.last_name = request.POST.get("last_name")
        user.email = request.POST.get("email")

        user.save()

        return redirect("profile")

    return render(request, "orders/edit_profile.html", {
        "user": user
    })  
    # ================= EDIT ADDRESS =================
@login_required
def edit_address(request, address_id):

    address = get_object_or_404(Address, id=address_id, user=request.user)

    if request.method == "POST":

        name = request.POST.get("name", "").strip()
        phone = request.POST.get("phone", "").strip()
        address_line = request.POST.get("address_line", "").strip()
        city = request.POST.get("city", "").strip()
        pincode = request.POST.get("pincode", "").strip()
        address_type = request.POST.get("address_type")

        # ✅ EMPTY VALIDATION
        if not name or not phone or not address_line or not city or not pincode:
            from django.contrib import messages
            messages.error(request, "All fields are required")
            return redirect("profile")

        # ✅ PHONE VALIDATION
        if not phone.isdigit() or len(phone) != 10:
            from django.contrib import messages
            messages.error(request, "Invalid phone number")
            return redirect("profile")

        # ✅ PINCODE VALIDATION
        if not pincode.isdigit() or len(pincode) != 6:
            from django.contrib import messages
            messages.error(request, "Invalid pincode")
            return redirect("profile")

        # ✅ SAVE AFTER VALIDATION
        address.name = name
        address.phone = phone
        address.address_line = address_line
        address.city = city
        address.pincode = pincode
        address.address_type = address_type

        address.save()

        from django.contrib import messages
        messages.success(request, "Address updated successfully")

        return redirect("profile")

    return render(request, "orders/edit_address.html", {
        "address": address
    })


# ================= DELETE ADDRESS =================
@login_required
def delete_address(request, address_id):

    address = get_object_or_404(Address, id=address_id, user=request.user)

    address.delete()

    return redirect("profile")  

@login_required
def add_address_profile(request):

    if request.method == "POST":

        Address.objects.create(
            user=request.user,
            name=request.POST.get("name"),
            phone=request.POST.get("phone"),
            address_line=request.POST.get("address_line"),
            city=request.POST.get("city"),
            pincode=request.POST.get("pincode"),
            address_type=request.POST.get("address_type"),
        )

        return redirect("profile")

    return render(request, "orders/add_address.html")

# ================= WALLET PAGE =================
@login_required
def wallet_view(request):

    wallet, created = Wallet.objects.get_or_create(user=request.user)

    transactions = WalletTransaction.objects.filter(
        wallet=wallet
    ).order_by("-created_at")

    return render(request, "orders/wallet.html", {
        "wallet": wallet,
        "transactions": transactions
    })



@login_required
def cancel_order(request, order_id):

    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.status != "Cancelled":

        order.status = "Cancelled"
        order.save()

        # refund only for online payment
        if order.payment_method.lower() == "stripe":

            wallet, created = Wallet.objects.get_or_create(user=request.user)

            wallet.balance += order.total_price
            wallet.save()

            WalletTransaction.objects.create(
                wallet=wallet,
                amount=order.total_price,
                transaction_type="credit",
                description=f"Refund for Order #{order.id}"
            )

    return redirect("my_orders")

@login_required
def remove_coupon(request):
    request.session["coupon_id"] = None
    return redirect("checkout")

