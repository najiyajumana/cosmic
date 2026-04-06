from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from .models import Category, Product, Wishlist


# ================= HOME PAGE =================
@never_cache
def home(request):
    categories = Category.objects.all()

    
    products = Product.objects.filter(is_featured=True)[:4]

    
    wishlist_products = []
    if request.user.is_authenticated:
        wishlist_products = list(
            Wishlist.objects.filter(user=request.user)
            .values_list('product_id', flat=True)
        )

    return render(request, 'products/home.html', {
        'categories': categories,
        'products': products,
        'wishlist_products': wishlist_products
    })


# ================= CATEGORIES PAGE =================
def categories_view(request):
    categories = Category.objects.all()

    return render(request, 'products/Categories.html', {
        'categories': categories
    })


# ================= PRODUCTS PAGE =================
def products_view(request):

    products = Product.objects.all()
    categories = Category.objects.all()

    
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)

    
    sort = request.GET.get('sort')
    if sort == "price_low":
        products = products.order_by('price')
    elif sort == "price_high":
        products = products.order_by('-price')

    
    wishlist_products = []
    if request.user.is_authenticated:
        wishlist_products = list(
            Wishlist.objects.filter(user=request.user)
            .values_list('product_id', flat=True)
        )

    context = {
        'products': products,
        'categories': categories,
        'product_count': products.count(),
        'wishlist_products': wishlist_products
    }

    return render(request, 'products/products.html', context)


# ================= PRODUCT DETAIL PAGE =================
def product_detail(request, id):

    product = get_object_or_404(Product, id=id)

    wishlist_products = []
    if request.user.is_authenticated:
        wishlist_products = list(
            Wishlist.objects.filter(user=request.user)
            .values_list('product_id', flat=True)
        )

    return render(request, 'products/product_detail.html', {
        'product': product,
        'wishlist_products': wishlist_products
    })


# ================= ADD TO WISHLIST =================
@login_required
def add_to_wishlist(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    Wishlist.objects.get_or_create(
        user=request.user,
        product=product
    )

    return redirect(request.META.get('HTTP_REFERER', 'home'))


# ================= WISHLIST PAGE =================
@login_required
@never_cache
def wishlist_view(request):

    wishlist_items = Wishlist.objects.filter(user=request.user)

    return render(request, 'products/wishlist.html', {
        'wishlist_items': wishlist_items
    })


# ================= REMOVE FROM WISHLIST =================
@login_required
def remove_from_wishlist(request, product_id):

    Wishlist.objects.filter(
        user=request.user,
        product_id=product_id
    ).delete()

    return redirect('wishlist')