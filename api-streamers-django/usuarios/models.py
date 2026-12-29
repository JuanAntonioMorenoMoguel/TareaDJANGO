from django.db import models


class Usuario(models.Model):
    nombre = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    edad = models.PositiveSmallIntegerField(null=True, blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.nombre


class Preferencia(models.Model):
    TIPOS = [
        ("streamer", "Streamer"),
        ("juego", "Juego"),
        ("idioma", "Idioma"),
    ]

    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name="preferencias")
    tipo = models.CharField(max_length=10, choices=TIPOS)
    valor = models.CharField(max_length=100)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.tipo + ": " + self.valor
