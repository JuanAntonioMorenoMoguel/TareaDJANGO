from django.urls import path

from . import views

urlpatterns = [
    path("buscar", views.BuscarCanalesView.as_view()),
    path("streamers/<str:login>", views.StreamerView.as_view()),
    path("juegos", views.JuegoView.as_view()),
]
