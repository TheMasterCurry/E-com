from django.urls import path
from . import views

urlpatterns = [
    path(
        "api/paid/<int:user_id>/<str:total_cost>/<str:mop>/",
        views.payment_made,
        name="payment_made",
    ),
    path("api/payments/<int:user_id>/", views.payments, name="payments"),
]
