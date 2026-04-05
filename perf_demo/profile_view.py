#!/usr/bin/env python
"""
Stand-alone script to profile the slow order list view with cProfile.

This produces a .prof file that you can visualise with snakeviz:

    python perf_demo/profile_view.py
    snakeviz perf_demo/output.prof

Usage:
    cd /path/to/django-perf-demo
    source venv/bin/activate
    python perf_demo/profile_view.py
"""

import cProfile
import os
import sys

# Ensure project root is on sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Django setup
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "perf_demo_project.settings")

import django

django.setup()

from django.contrib.auth.models import AnonymousUser
from django.test import RequestFactory

from perf_demo.views import order_list_slow


def run_slow_view():
    """Execute the slow view once via RequestFactory."""
    factory = RequestFactory()
    request = factory.get("/demo/orders/slow/")
    request.user = AnonymousUser()

    response = order_list_slow(request)
    return response


def main():
    output_path = os.path.join(os.path.dirname(__file__), "output.prof")

    print("Profiling order_list_slow ...")
    profiler = cProfile.Profile()
    profiler.enable()
    run_slow_view()
    profiler.disable()

    profiler.dump_stats(output_path)
    print(f"\nProfile saved to: {output_path}")
    print(f"\nTo visualise, run:\n  snakeviz {output_path}")

    # Also print the top 25 functions by cumulative time
    import pstats

    print("\n" + "=" * 70)
    print("Top 25 functions by cumulative time:")
    print("=" * 70)
    stats = pstats.Stats(output_path)
    stats.sort_stats("cumulative")
    stats.print_stats(25)


if __name__ == "__main__":
    main()
