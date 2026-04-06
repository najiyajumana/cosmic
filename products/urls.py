from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  
    path('categories/', views.categories_view, name='categories'),
    path('products/', views.products_view, name='products'),   
    path('products/<int:id>/', views.product_detail, name='products_details'),
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('add-to-wishlist/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),
    path('remove-from-wishlist/<int:product_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),

]




    

   