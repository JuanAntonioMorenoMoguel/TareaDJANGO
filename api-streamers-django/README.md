# API de Usuarios y Streamers con Django

API REST hecha con Django y Django REST Framework para gestionar usuarios y sus preferencias (streamers, juegos e idiomas), guardadas en MySQL, con datos de la API de Twitch (Helix). Es la versión en Django de la práctica de la unidad 2.

## Instalación

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Crear la base de datos en MySQL (8.0 o superior):

```sql
CREATE DATABASE streamers CHARACTER SET utf8mb4;
```

Copiar `.env.example` como `.env` y rellenar la clave de Django, los datos de MySQL y las credenciales de Twitch (se obtienen en https://dev.twitch.tv/console/apps).

Crear las tablas y arrancar:

```
python manage.py migrate
python manage.py runserver
```

La documentación interactiva (Swagger) queda en http://127.0.0.1:8000/docs

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| GET | /usuarios | Lista los usuarios |
| POST | /usuarios | Crea un usuario |
| GET | /usuarios/{id} | Devuelve un usuario |
| PUT | /usuarios/{id} | Actualiza un usuario completo |
| PATCH | /usuarios/{id} | Actualiza solo los campos enviados |
| DELETE | /usuarios/{id} | Elimina un usuario y sus preferencias |
| GET | /usuarios/{id}/preferencias | Preferencias del usuario |
| PUT | /usuarios/{id}/preferencias | Sustituye las preferencias |
| GET | /usuarios/{id}/favoritos | Datos de Twitch de sus streamers y juegos |
| GET | /twitch/buscar?q=...&limite=5 | Busca canales en Twitch |
| GET | /twitch/streamers/{login} | Información de un streamer y su directo |
| GET | /twitch/juegos?nombre=... | Información de un juego y sus directos más vistos |

## Tests

```
python manage.py test
```

Django crea una base de datos de prueba y la borra al terminar, así que el usuario de MySQL necesita permiso para crear bases de datos. Las respuestas de Twitch están simuladas.
