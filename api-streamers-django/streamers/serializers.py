from rest_framework import serializers


class BusquedaSerializer(serializers.Serializer):
    q = serializers.CharField(max_length=100)
    limite = serializers.IntegerField(min_value=1, max_value=20, default=5)


class JuegoSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=100)
