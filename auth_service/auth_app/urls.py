from django.urls import path
from . import views

urlpatterns = [
    path("", views.register_user, name="register_user"),
    path("register/", views.register_user, name="register_user"),
    path("signin/", views.sign_in, name="signin"),
    path("signout/", views.signout, name="signout"),
    path("products/", views.product_list, name="product_list"),
    path("product/<int:product_id>/", views.product_detail, name="product_detail"),
    path("cart/", views.view_cart, name="view_cart"),
    path("add_to_cart/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/add/<int:product_id>/",views.add_to_cart_fromcart,name="add_to_cart_cart",),
    path("cart/remove/<int:product_id>/", views.remove_item, name="remove_item"),
    path("payment/<str:total_cost>/", views.payment, name="payment"),
    path("profile/", views.profile, name="profile"),
    path("add_address/", views.add_address, name="add_address"),
    path("delete_address/<int:address_id>/", views.delete_address, name="delete_address"),
    path("payment/paid/<str:total_cost>/", views.pay, name="pay"),
    path("my_orders/", views.orders, name="orders"),
    path("filter/",views.filtered_list,name='filter_items'),
    path('search/',views.searched_list,name='searched_items'),
]
