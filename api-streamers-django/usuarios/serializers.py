from django.db import transaction
from rest_framework import serializers

from .models import Preferencia, Usuario


def quitar_repetidos(valores):
    vistos = []
    resultado = []
    for valor in valores:
        if valor.lower() not in vistos:
            vistos.append(valor.lower())
            resultado.append(valor)
    return resultado


class PreferenciasSerializer(serializers.Serializer):
    """Agrupa las filas de Preferencia de un usuario en tres listas."""

    streamers = serializers.ListField(
        child=serializers.RegexField(r"^[A-Za-z0-9_]{1,25}$"), required=False, default=list
    )
    juegos = serializers.ListField(
        child=serializers.CharField(max_length=100), required=False, default=list
    )
    idiomas = serializers.ListField(
        child=serializers.CharField(min_length=2, max_length=5), required=False, default=list
    )

    def validate_streamers(self, valores):
        return quitar_repetidos([v.lower() for v in valores])

    def validate_juegos(self, valores):
        return quitar_repetidos(valores)

    def validate_idiomas(self, valores):
        return quitar_repetidos([v.lower() for v in valores])

    def to_representation(self, usuario):
        datos = {"streamers": [], "juegos": [], "idiomas": []}
        for p in usuario.preferencias.all():
            datos[p.tipo + "s"].append(p.valor)
        return datos

    def update(self, usuario, datos):
        nuevas = []
        for tipo in ["streamer", "juego", "idioma"]:
            for valor in datos[tipo + "s"]:
                nuevas.append(Preferencia(usuario=usuario, tipo=tipo, valor=valor))
        # O se cambia todo o no se cambia nada
        with transaction.atomic():
            usuario.preferencias.all().delete()
            Preferencia.objects.bulk_create(nuevas)
        return usuario


class UsuarioSerializer(serializers.ModelSerializer):
    nombre = serializers.CharField(min_length=2, max_length=50)
    edad = serializers.IntegerField(min_value=0, max_value=120, required=False, allow_null=True)
    preferencias = PreferenciasSerializer(source="*", read_only=True)
    enlaces = serializers.SerializerMethodField()

    class Meta:
        model = Usuario
        fields = ["id", "nombre", "email", "edad", "creado", "preferencias", "enlaces"]
        # El email repetido se comprueba en validate_email
        extra_kwargs = {"email": {"validators": []}}

    def validate_email(self, email):
        email = email.lower()
        repetidos = Usuario.objects.filter(email=email)
        if self.instance:
            repetidos = repetidos.exclude(id=self.instance.id)
        if repetidos.exists():
            raise serializers.ValidationError("Ya existe un usuario con ese email")
        return email

    def get_enlaces(self, usuario) -> dict:
        base = "/usuarios/" + str(usuario.id)
        return {
            "self": base,
            "preferencias": base + "/preferencias",
            "favoritos": base + "/favoritos",
        }
