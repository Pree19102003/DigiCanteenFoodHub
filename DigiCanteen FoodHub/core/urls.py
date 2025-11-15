# core/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Auth URLs
    path('', views.user_login, name='user_login'), 
   

    # User Ordering URLs
    path('menu/', views.menu_list, name='menu_list'), # Home page is the menu
    path('cart/add/<int:item_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('order/place/', views.place_order, name='place_order'),
    path('orders/track/', views.track_orders, name='track_orders'),

    path('logout/', views.user_logout, name='user_logout'),
    path('register/', views.user_register, name='user_register'),
]