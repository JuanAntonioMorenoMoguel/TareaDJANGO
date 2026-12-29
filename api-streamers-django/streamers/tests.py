import os
from unittest.mock import Mock, patch

import requests
from rest_framework.test import APISimpleTestCase

from . import twitch

STREAMER = {
    "login": "ibai", "display_name": "ibai", "description": "", "broadcaster_type": "partner",
    "profile_image_url": "", "created_at": "2015-02-20T16:47:56Z",
}
DIRECTO = {"title": "Hola", "game_name": "Minecraft", "viewer_count": 10, "started_at": "2026-01-01T00:00:00Z"}


def respuesta(codigo, datos):
    return Mock(status_code=codigo, json=Mock(return_value=datos))


@patch.dict(os.environ, {"TWITCH_CLIENT_ID": "id", "TWITCH_CLIENT_SECRET": "secreto"})
@patch("streamers.twitch.requests.get")
@patch("streamers.twitch.requests.post")
class TwitchTest(APISimpleTestCase):
    """Las respuestas de Twitch están simuladas: estos tests no necesitan internet."""

    def setUp(self):
        twitch._cache.clear()
        twitch._token["valor"] = None
        self.token = respuesta(200, {"access_token": "abc", "expires_in": 3600})

    def test_streamer_en_directo(self, post, get):
        post.return_value = self.token
        get.side_effect = [respuesta(200, {"data": [STREAMER]}), respuesta(200, {"data": [DIRECTO]})]
        r = self.client.get("/twitch/streamers/ibai")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["directo"]["espectadores"], 10)
        self.assertEqual(r["Cache-Control"], "public, max-age=60")
        # La segunda consulta sale de la caché
        self.client.get("/twitch/streamers/ibai")
        self.assertEqual(get.call_count, 2)
        self.assertEqual(post.call_count, 1)

    def test_no_encontrados(self, post, get):
        post.return_value = self.token
        get.return_value = respuesta(200, {"data": []})
        self.assertEqual(self.client.get("/twitch/streamers/noexiste").status_code, 404)
        self.assertEqual(self.client.get("/twitch/juegos?nombre=noexiste").status_code, 404)

    def test_parametros_no_validos(self, post, get):
        for url in ["/twitch/buscar", "/twitch/buscar?q=ibai&limite=50", "/twitch/juegos"]:
            self.assertEqual(self.client.get(url).status_code, 400)
        get.assert_not_called()

    def test_errores_de_twitch(self, post, get):
        post.return_value = respuesta(403, {})
        self.assertEqual(self.client.get("/twitch/streamers/ibai").status_code, 502)
        post.side_effect = requests.ConnectionError()
        self.assertEqual(self.client.get("/twitch/streamers/ibai").status_code, 503)

    def test_sin_credenciales(self, post, get):
        with patch.dict(os.environ, {"TWITCH_CLIENT_ID": ""}):
            self.assertEqual(self.client.get("/twitch/streamers/ibai").status_code, 500)
