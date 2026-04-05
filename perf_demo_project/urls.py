from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.views.generic import RedirectView

urlpatterns = [
    path("", RedirectView.as_view(url="/demo/orders/slow/", permanent=False)),
    path("admin/", admin.site.urls),
    path("demo/", include("perf_demo.urls")),
]

if settings.DEBUG:
    import debug_toolbar.toolbar

    urlpatterns += debug_toolbar.toolbar.debug_toolbar_urls()
