from unittest.mock import patch

from rest_framework.test import APITestCase

from streamers.twitch import ErrorTwitch

from .models import Preferencia, Usuario


class UsuariosTest(APITestCase):
    def setUp(self):
        self.ana = Usuario.objects.create(nombre="Ana", email="ana@example.com", edad=25)
        self.url = "/usuarios/" + str(self.ana.id)

    def test_crear(self):
        r = self.client.post("/usuarios", {"nombre": "Luis", "email": "Luis@Example.com"}, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["email"], "luis@example.com")
        self.assertIsNone(r.data["edad"])
        self.assertEqual(r.data["preferencias"], {"streamers": [], "juegos": [], "idiomas": []})

    def test_datos_no_validos(self):
        r = self.client.post("/usuarios", {"nombre": "A", "email": "mal", "edad": 200}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(set(r.data), {"nombre", "email", "edad"})

    def test_email_repetido(self):
        r = self.client.post("/usuarios", {"nombre": "Otra", "email": "ANA@example.com"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.data["email"][0], "Ya existe un usuario con ese email")

    def test_listar_y_consultar(self):
        self.assertEqual(len(self.client.get("/usuarios").data), 1)
        self.assertEqual(self.client.get(self.url).data["nombre"], "Ana")

    def test_actualizar(self):
        r = self.client.put(self.url, {"nombre": "Ana María", "email": "ana@example.com", "edad": 26}, format="json")
        self.assertEqual(r.status_code, 200)
        r = self.client.patch(self.url, {"edad": 27}, format="json")
        self.assertEqual(r.status_code, 200)
        self.ana.refresh_from_db()
        self.assertEqual((self.ana.nombre, self.ana.edad), ("Ana María", 27))

    def test_eliminar_borra_sus_preferencias(self):
        Preferencia.objects.create(usuario=self.ana, tipo="streamer", valor="ibai")
        self.assertEqual(self.client.delete(self.url).status_code, 200)
        self.assertEqual(Usuario.objects.count(), 0)
        self.assertEqual(Preferencia.objects.count(), 0)

    def test_usuario_no_existe(self):
        for metodo in [self.client.get, self.client.put, self.client.patch, self.client.delete]:
            r = metodo("/usuarios/99999")
            self.assertEqual(r.status_code, 404)
            self.assertEqual(r.data["detail"], "Usuario no encontrado")

    def test_guardar_preferencias(self):
        datos = {"streamers": ["Ibai", "ibai", "auronplay"], "juegos": ["Pokémon", "Minecraft"], "idiomas": ["es"]}
        esperado = {"streamers": ["ibai", "auronplay"], "juegos": ["Pokémon", "Minecraft"], "idiomas": ["es"]}
        self.assertEqual(self.client.put(self.url + "/preferencias", datos, format="json").data, esperado)
        self.assertEqual(self.client.get(self.url + "/preferencias").data, esperado)
        # Un segundo PUT sustituye las anteriores
        r = self.client.put(self.url + "/preferencias", {"idiomas": ["en"]}, format="json")
        self.assertEqual(r.data, {"streamers": [], "juegos": [], "idiomas": ["en"]})

    def test_preferencias_no_validas(self):
        r = self.client.put(self.url + "/preferencias", {"streamers": ["con espacios"]}, format="json")
        self.assertEqual(r.status_code, 400)

    @patch("usuarios.views.twitch")
    def test_favoritos(self, twitch):
        Preferencia.objects.create(usuario=self.ana, tipo="streamer", valor="ibai")
        Preferencia.objects.create(usuario=self.ana, tipo="juego", valor="NoExiste")
        twitch.info_streamer.return_value = {"login": "ibai"}
        twitch.buscar_juego.return_value = None
        r = self.client.get(self.url + "/favoritos")
        self.assertEqual(r.data, {"streamers": [{"login": "ibai"}], "juegos": []})

    @patch("usuarios.views.twitch.info_streamer", side_effect=ErrorTwitch("No se pudo conectar con Twitch", 503))
    def test_favoritos_sin_conexion(self, info):
        Preferencia.objects.create(usuario=self.ana, tipo="streamer", valor="ibai")
        self.assertEqual(self.client.get(self.url + "/favoritos").status_code, 503)
