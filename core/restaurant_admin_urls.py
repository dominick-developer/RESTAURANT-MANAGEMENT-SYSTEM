from django.urls import path
from core import views_restaurant_admin

app_name = "restaurant_admin"

urlpatterns = [
    path("r/<str:restaurant_id>/delivery/",
         views_restaurant_admin.restaurant_delivery_settings,
         name="delivery_settings"),
]
