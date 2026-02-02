from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('product/<int:id>/', views.product_detail, name='product_detail'),

    path('add/<int:id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart, name='cart'),
    path('remove/<int:id>/', views.remove_from_cart, name='remove_from_cart'),

    path('checkout/', views.checkout, name='checkout'),
    path('products/', views.product_list, name='product_list'),
    path('checkout/<int:id>/', views.bill_page, name='checkout'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('bill/<int:order_id>/', views.download_bill, name='download_bill'),
    path('remove/<int:id>/', views.remove_from_cart, name='remove_from_cart'),


]
