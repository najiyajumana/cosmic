from django.shortcuts import render, redirect, get_object_or_404
from products.models import Product, Category, Brand
from orders.models import Order, Coupon
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models import Sum





# ---------------- DASHBOARD ----------------
def dashboard(request):

    if not request.user.is_staff:
        return redirect('login')

    total_revenue = Order.objects.filter(
        status="Delivered"
    ).aggregate(Sum("total_price"))["total_price__sum"] or 0

    context = {
        "total_products": Product.objects.count(),
        "total_orders": Order.objects.count(),
        "total_customers": User.objects.filter(is_staff=False).count(),
        "total_revenue": total_revenue   
    }

    return render(request, "adminpanel/dashboard.html", context)

# ---------------- PRODUCTS ----------------
def admin_products(request):
    if not request.user.is_staff:
        return redirect('login')

    return render(request, "adminpanel/products.html", {
        "products": Product.objects.all()
    })


def add_product(request):
    if not request.user.is_staff:
        return redirect('login')

    categories = Category.objects.all()
    brands = Brand.objects.all()

    if request.method == "POST":
        Product.objects.create(
            name=request.POST.get("name"),
            description=request.POST.get("description"),

            
            ingredients=request.POST.get("ingredients"),
            how_to_use=request.POST.get("how_to_use"),

            price=request.POST.get("price"),
            stock=request.POST.get("stock"),
            category=get_object_or_404(Category, id=request.POST.get("category")),
            brand=get_object_or_404(Brand, id=request.POST.get("brand")),
            image=request.FILES.get("image"),
            is_featured=request.POST.get("is_featured") == "True"
        )
        return redirect("admin_products")

    return render(request, "adminpanel/add_product.html", {
        "categories": categories,
        "brands": brands
    })

def edit_product(request, id):
    if not request.user.is_staff:
        return redirect('login')

    product = get_object_or_404(Product, id=id)
    categories = Category.objects.all()
    brands = Brand.objects.all()

    if request.method == "POST":
        product.name = request.POST.get("name")
        product.description = request.POST.get("description")

        
        product.ingredients = request.POST.get("ingredients")
        product.how_to_use = request.POST.get("how_to_use")

        product.price = request.POST.get("price")
        product.stock = request.POST.get("stock")
        product.category = get_object_or_404(Category, id=request.POST.get("category"))
        product.brand = get_object_or_404(Brand, id=request.POST.get("brand"))
        product.is_featured = request.POST.get("is_featured") == "True"

        if request.FILES.get("image"):
            product.image = request.FILES.get("image")

        product.save()
        return redirect("admin_products")

    return render(request, "adminpanel/edit_product.html", {
        "product": product,
        "categories": categories,
        "brands": brands
    })

def delete_product(request, id):
    if not request.user.is_staff:
        return redirect('login')

    get_object_or_404(Product, id=id).delete()
    return redirect("admin_products")


# ---------------- CATEGORY ----------------
def admin_categories(request):
    if not request.user.is_staff:
        return redirect('login')

    return render(request, "adminpanel/categories.html", {
        "categories": Category.objects.all()
    })


def add_category(request):
    if not request.user.is_staff:
        return redirect('login')

    if request.method == "POST":
        Category.objects.create(
            name=request.POST.get("name"),
            description=request.POST.get("description"),
            image=request.FILES.get("image")
        )
        return redirect("admin_categories")

    return render(request, "adminpanel/add_category.html")


def edit_category(request, id):
    if not request.user.is_staff:
        return redirect('login')

    category = get_object_or_404(Category, id=id)

    if request.method == "POST":
        category.name = request.POST.get("name")
        category.description = request.POST.get("description")

        if request.FILES.get("image"):
            category.image = request.FILES.get("image")

        category.save()
        return redirect("admin_categories")

    return render(request, "adminpanel/edit_category.html", {"category": category})


def delete_category(request, id):
    if not request.user.is_staff:
        return redirect('login')

    get_object_or_404(Category, id=id).delete()
    return redirect("admin_categories")


# ---------------- ORDERS ----------------
def admin_orders(request):
    if not request.user.is_staff:
        return redirect('login')

    return render(request, "adminpanel/orders.html", {
        "orders": Order.objects.all().order_by('-id')
    })


def update_order_status(request, id):
    if not request.user.is_staff:
        return redirect('login')

    order = get_object_or_404(Order, id=id)

    if request.method == "POST":
        order.status = request.POST.get("status")
        order.save()

    return redirect("admin_orders")


# ---------------- CUSTOMERS ----------------
def admin_customers(request):
    if not request.user.is_staff:
        return redirect('login')

    return render(request, "adminpanel/customers.html", {
        "customers": User.objects.filter(is_staff=False)
    })


def toggle_customer_status(request, id):
    if not request.user.is_staff:
        return redirect('login')

    user = get_object_or_404(User, id=id)
    user.is_active = not user.is_active
    user.save()

    return redirect('admin_customers')



# ---------------- COUPON LIST ----------------
def admin_coupons(request):

    if not request.user.is_staff:
        return redirect('login')

    coupons = Coupon.objects.all()

    return render(request, "adminpanel/coupons.html", {
        "coupons": coupons,
        "now": timezone.now()   
    })


# ---------------- ADD COUPON ----------------
def add_coupon(request):

    if not request.user.is_staff:
        return redirect('login')

    if request.method == "POST":

        Coupon.objects.create(
            code=request.POST.get("code"),
            discount=request.POST.get("discount"),
            min_amount=request.POST.get("min_amount"),
            valid_from=request.POST.get("valid_from"),
            valid_to=request.POST.get("valid_to"),
            per_user_limit=1,   
            active=True
        )

        return redirect("admin_coupons")

    return render(request, "adminpanel/add_coupon.html")
# ---------------- EDIT COUPON ----------------
def edit_coupon(request, id):

    if not request.user.is_staff:
        return redirect('login')

    coupon = get_object_or_404(Coupon, id=id)

    if request.method == "POST":

        coupon.code = request.POST.get("code")
        coupon.discount = request.POST.get("discount")
        coupon.min_amount = request.POST.get("min_amount")
        coupon.valid_to = request.POST.get("valid_to")

        coupon.save()

        return redirect("admin_coupons")

    return render(request, "adminpanel/edit_coupon.html", {
        "coupon": coupon
    })

# ---------------- TOGGLE COUPON ----------------
def toggle_coupon(request, id):

    if not request.user.is_staff:
        return redirect('login')

    coupon = get_object_or_404(Coupon, id=id)

    coupon.active = not coupon.active
    coupon.save()

    return redirect("admin_coupons")


# ---------------- DELETE COUPON ----------------
def delete_coupon(request, id):

    if not request.user.is_staff:
        return redirect('login')

    get_object_or_404(Coupon, id=id).delete()

    return redirect("admin_coupons")

# ================= REVENUE MANAGEMENT =================


def revenue_management(request):

    if not request.user.is_staff:
        return redirect('login')

    # Total Revenue
    total_revenue = Order.objects.filter(
        status="Delivered"
    ).aggregate(Sum("total_price"))["total_price__sum"] or 0

    # Today Revenue
    today = timezone.now().date()

    today_revenue = Order.objects.filter(
        created_at__date=today,
        status="Delivered"
    ).aggregate(Sum("total_price"))["total_price__sum"] or 0

    # Orders list
    orders = Order.objects.filter(
        status="Delivered"
    ).order_by("-id")

    return render(request, "adminpanel/revenue.html", {
        "total_revenue": total_revenue,
        "today_revenue": today_revenue,
        "orders": orders
    })















