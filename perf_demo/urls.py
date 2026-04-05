from django.urls import path

from . import views

app_name = "perf_demo"

urlpatterns = [
    path("orders/slow/", views.order_list_slow, name="order_list_slow"),
    path("orders/fast/", views.order_list_fast, name="order_list_fast"),
]
