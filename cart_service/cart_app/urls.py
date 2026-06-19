from django.urls import path
from . import views

urlpatterns = [
    path("api/cart/<int:id>/", views.view_cart_api, name="view_cart_api"),
    path(
        "api/add_to_cart/<int:user_id>/<int:product_id>/",
        views.add_to_cart_api,
        name="add_to_cart_api",
    ),
    path(
        "api/remove_item/<int:user_id>/<int:product_id>/",
        views.remove_item_api,
        name="remove_item_api",
    ),
    path("api/clear_cart/<int:user_id>/", views.clear_cart_api, name="clear_cart_api"),
]
