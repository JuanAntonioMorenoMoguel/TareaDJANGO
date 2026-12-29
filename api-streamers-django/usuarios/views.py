from django.http import Http404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound
from rest_framework.response import Response

from streamers import twitch

from .models import Usuario
from .serializers import PreferenciasSerializer, UsuarioSerializer


class UsuarioViewSet(viewsets.ModelViewSet):
    # El router genera las rutas del CRUD a partir de esta clase
    queryset = Usuario.objects.prefetch_related("preferencias")
    serializer_class = UsuarioSerializer
    lookup_value_regex = "[0-9]+"

    def get_object(self):
        try:
            return super().get_object()
        except Http404:
            raise NotFound("Usuario no encontrado")

    @extend_schema(responses={200: OpenApiTypes.OBJECT})
    def destroy(self, request, *args, **kwargs):
        self.get_object().delete()
        return Response({"mensaje": "Usuario eliminado"})

    @extend_schema(methods=["GET"], responses=PreferenciasSerializer)
    @extend_schema(methods=["PUT"], request=PreferenciasSerializer, responses=PreferenciasSerializer)
    @action(detail=True, methods=["get", "put"])
    def preferencias(self, request, pk=None):
        """Consulta o sustituye las preferencias del usuario."""
        usuario = self.get_object()
        if request.method == "PUT":
            serializer = PreferenciasSerializer(usuario, data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            usuario = self.get_object()
        return Response(PreferenciasSerializer(usuario).data)

    @extend_schema(responses={200: OpenApiTypes.OBJECT})
    @action(detail=True, methods=["get"])
    def favoritos(self, request, pk=None):
        """Datos de Twitch de los streamers y juegos favoritos del usuario."""
        prefs = PreferenciasSerializer(self.get_object()).data
        resultado = {"streamers": [], "juegos": []}
        for login in prefs["streamers"]:
            streamer = twitch.info_streamer(login)
            if streamer:
                resultado["streamers"].append(streamer)
        for nombre in prefs["juegos"]:
            juego = twitch.buscar_juego(nombre)
            if juego:
                resultado["juegos"].append(juego)
        return Response(resultado)
