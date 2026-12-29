import re

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework.exceptions import NotFound
from rest_framework.response import Response
from rest_framework.views import APIView

from . import twitch
from .serializers import BusquedaSerializer, JuegoSerializer


class BuscarCanalesView(APIView):
    @extend_schema(parameters=[BusquedaSerializer], responses={200: OpenApiTypes.OBJECT})
    def get(self, request):
        datos = BusquedaSerializer(data=request.query_params)
        datos.is_valid(raise_exception=True)
        canales = twitch.buscar_canales(datos.validated_data["q"], datos.validated_data["limite"])
        return Response(canales, headers={"Cache-Control": "public, max-age=60"})


class StreamerView(APIView):
    @extend_schema(responses={200: OpenApiTypes.OBJECT})
    def get(self, request, login):
        streamer = None
        if re.match(r"^[A-Za-z0-9_]{1,25}$", login):
            streamer = twitch.info_streamer(login)
        if streamer is None:
            raise NotFound("Streamer no encontrado en Twitch")
        return Response(streamer, headers={"Cache-Control": "public, max-age=60"})


class JuegoView(APIView):
    @extend_schema(parameters=[JuegoSerializer], responses={200: OpenApiTypes.OBJECT})
    def get(self, request):
        datos = JuegoSerializer(data=request.query_params)
        datos.is_valid(raise_exception=True)
        juego = twitch.buscar_juego(datos.validated_data["nombre"])
        if juego is None:
            raise NotFound("Juego no encontrado en Twitch")
        return Response(juego, headers={"Cache-Control": "public, max-age=300"})
