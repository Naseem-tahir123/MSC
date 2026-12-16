from django.contrib import admin
from django.urls import URLPattern, URLResolver, include, path
from drf_spectacular.views import SpectacularAPIView

from apps.common.views import health

api_v1: list[URLPattern | URLResolver] = [
    # Module routers are added here as each module is built, e.g.
    # path("", include("apps.members.api.urls")),
]

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health", health, name="health"),
    path("api/schema", SpectacularAPIView.as_view(), name="schema"),
    path("api/v1/", include(api_v1)),
]
