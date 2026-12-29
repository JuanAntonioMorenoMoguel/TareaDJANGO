from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


def inicio(request):
    return JsonResponse({"mensaje": "API funcionando. Documentación en /docs"})


urlpatterns = [
    path("", inicio),
    path("", include("usuarios.urls")),
    path("twitch/", include("streamers.urls")),
    path("admin/", admin.site.urls),
    path("schema", SpectacularAPIView.as_view(), name="schema"),
    path("docs", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
]
