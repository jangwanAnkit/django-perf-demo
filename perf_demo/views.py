"""
Views for the performance demo app.

Two views for the same data:
  - order_list_slow: N+1 queries (for DDT / snakeviz screenshots)
  - order_list_fast: optimised with select_related + prefetch_related
"""

from django.db.models import Prefetch
from django.shortcuts import render

from .models import Order, OrderItem


def order_list_slow(request):
    """
    Deliberately un-optimised view.

    Loads orders with NO select_related or prefetch_related.
    Explicitly iterates over items in the view (not just the template)
    so that profiling captures the N+1 query pattern.
    """
    orders = list(Order.objects.all()[:50])
    # Force N+1: access customer and items for each order
    for order in orders:
        _ = order.customer.name
        for item in order.items.all():
            _ = item.product.name
    return render(
        request,
        "perf_demo/order_list.html",
        {
            "orders": orders,
            "mode": "slow",
            "title": "Orders (N+1 — No Optimisation)",
        },
    )


def order_list_fast(request):
    """
    Optimised view.

    Uses select_related for the ForeignKey to Customer and
    prefetch_related with a nested select_related for OrderItem → Product.
    Total query count: 3 (orders, items, products via prefetch).
    """
    orders = (
        Order.objects.all()[:50]  # Limit to 50 for demo
        .select_related("customer")
        .prefetch_related(
            Prefetch(
                "items",
                queryset=OrderItem.objects.select_related("product"),
            )
        )
    )
    return render(
        request,
        "perf_demo/order_list.html",
        {
            "orders": orders,
            "mode": "fast",
            "title": "Orders (Optimised — select_related + prefetch_related)",
        },
    )
