from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    # Customer
    path('menu/', views.menu, name='menu'),
    path('add-to-cart/<int:item_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('update-cart/<int:item_id>/', views.update_cart, name='update_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('order-history/', views.order_history, name='order_history'),
    # Seller
    path('seller/dashboard/', views.seller_dashboard, name='seller_dashboard'),
    path('seller/create-restaurant/', views.create_restaurant, name='create_restaurant'),
    path('seller/menu/', views.manage_menu, name='manage_menu'),
    path('seller/menu/add/', views.add_food, name='add_food'),
    path('seller/menu/edit/<int:item_id>/', views.edit_food, name='edit_food'),
    path('seller/orders/', views.seller_orders, name='seller_orders'),
    path('seller/order/<int:order_id>/update/', views.update_order_status, name='update_order_status'),
    # Admin
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/users/', views.admin_users, name='admin_users'),
    path('admin/orders/', views.admin_orders, name='admin_orders'),
    # Chat
    path('chat/', views.chat_widget, name='chat_widget'),
    path('chat/api/', views.chat_api, name='chat_api'),
]