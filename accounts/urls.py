from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_page, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboards
    path('user_home/', views.user_home, name='user_home'),
    path('restaurant_home/', views.restaurant_home, name='restaurant_home'),
    path('delivery_home/', views.delivery_home, name='delivery_home'),

    # Restaurants & Menu
    path('restaurants/', views.restaurant_list, name='restaurant_list'),
    path('restaurants/<int:restaurant_id>/menu/', views.restaurant_menu, name='restaurant_menu'),
    path('restaurant/menu/', views.menu_list, name='menu_list'),
    path('restaurant/menu/add/', views.add_menu_item, name='add_menu_item'),
    path('restaurant/menu/update/<int:pk>/', views.update_menu_item, name='update_menu_item'),
    path('restaurant/menu/delete/<int:pk>/', views.delete_menu_item, name='delete_menu_item'),

    # Orders
    path('api/orders/place/<int:restaurant_id>/', views.place_order, name='place_order'),
    path('api/orders/update/<int:order_id>/', views.update_order_status, name='update_order_status'),
    path('restaurant/orders/', views.restaurant_orders_view, name='restaurant_orders'),
    path('delivery_info/', views.delivery_info, name='delivery_info'),
    path("orders/<int:order_id>/update_status/", views.update_delivery_status, name="update_delivery_status"),

    # Payments
    path("orders/<int:order_id>/payment/", views.payment_view, name="payment"),
    path("orders/<int:order_id>/payment/confirm/", views.payment_confirm, name="payment_confirm"),
]
