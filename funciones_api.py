import re
from urllib.parse import parse_qs, urlparse

import json
import pandas as pd

import streamlit as st
from pyyoutube import Client

def extract_playlist_id(text: str) -> str | None:
    """Accept a full YouTube URL, a youtu.be/short link, or a bare playlist ID."""
    text = text.strip()
    if not text:
        return None

    if "youtube.com" in text or "youtu.be" in text:
        if "://" not in text:
            text = "https://" + text
        ids = parse_qs(urlparse(text).query).get("list")
        return ids[0] if ids else None

    # Bare ID: playlist IDs are alphanumeric with _ and -
    if re.fullmatch(r"[A-Za-z0-9_-]{10,}", text):
        return text
    return None


#Se amplía la función original de obtención
#se obtiene la playlist como antes, pero ahora se obtiene la información de cada video y 
#se agrega a la playlist
#la función recuperaba únicamente los elementos
#básicos de una playlist por playlistItems.list()
#Se incorpora una segunda consulta mediante videos.list()
# #para obtener información adicional de cada vídeo:
#- Metadatos: título, descripción, canal y fecha de publicación.
#- Información técnica: duración y categoría.
#- Estadísticas: visualizaciones y likes.
#Los resultados se relacionan mediante el ID de cada vídeo
#y se consultan en lotes de hasta 50 elementos para reducir
#el número de peticiones a la API.
@st.cache_data(ttl=600, show_spinner="Cargando...")
def fetch_playlist(api_key: str, playlist_id: str) -> dict:

    client = Client(api_key=api_key)
    items, page_token = [], None

    # 1. Obtener todos los elementos de la playlist
    while True:
        resp = client.playlistItems.list(
            playlist_id=playlist_id,
            part="snippet,contentDetails",
            max_results=50,
            page_token=page_token,
        )

        data = resp.to_dict()
        items.extend(data.get("items", []))

        page_token = (
            data.get("nextPageToken")
            or data.get("next_page_token")
        )

        if not page_token:
            break

    # 2. Extraer los ID de los vídeos
    video_ids = []

    for item in items:
        snippet = item.get("snippet", {})
        content = item.get("contentDetails", {})

        video_id = (
            content.get("videoId")
            or snippet.get("resourceId", {}).get("videoId")
        )

        if video_id:
            video_ids.append(video_id)

    # 3. Obtener los detalles de los vídeos en lotes de 50
    videos_by_id = {}

    for start in range(0, len(video_ids), 50):
        batch_ids = video_ids[start:start + 50]

        resp = client.videos.list(
            parts="snippet,contentDetails,statistics",
            video_id=batch_ids,
        )

        video_data = resp.to_dict()

        for video in video_data.get("items", []):
            videos_by_id[video["id"]] = video

    # 4. Incorporar los detalles a cada elemento original
    for item in items:
        snippet = item.get("snippet", {})
        content = item.get("contentDetails", {})

        video_id = (
            content.get("videoId")
            or snippet.get("resourceId", {}).get("videoId")
        )

        item["videoDetails"] = videos_by_id.get(video_id, {})

    return {
        "playlistId": playlist_id,
        "items": items
    }

#El codigo anterior solo obtenía los datos de la playlist,  ahora se obtienen los datos de cada video y se agregan al DataFrame
#Si el video no tiene datos, se agregan valores por defecto para evitar errores y que todo explote
#Se amplía la función original normalize() para transformar
#los datos de la playlist y los detalles adicionales de cada
#vídeo en un único DataFrame.
#Esto permite que app.py trabaje con columnas homogéneas
#y acceda fácilmente a la información necesaria para:
#- Mostrar las tarjetas de vídeo.
#- Buscar y filtrar contenidos.
#- Ordenar vídeos por sus metadatos.
#- Generar estadísticas y visualizaciones.
def normalize(items: list[dict]) -> pd.DataFrame:
   
    rows = []

    for item in items:
        # Datos originales de la playlist
        playlist_snippet = item.get("snippet", {})
        playlist_content = item.get("contentDetails", {})

        # Datos adicionales del vídeo
        video = item.get("videoDetails", {})
        video_snippet = video.get("snippet", {})
        video_content = video.get("contentDetails", {})
        statistics = video.get("statistics", {})

        # Identificador del vídeo
        video_id = (
            playlist_content.get("videoId")
            or playlist_snippet.get("resourceId", {}).get("videoId")
        )

        # Miniatura
        thumbnails = (
            video_snippet.get("thumbnails")
            or playlist_snippet.get("thumbnails", {})
        )
        thumbnail = (
            thumbnails.get("medium")
            or thumbnails.get("default")
            or {}
        ).get("url")
        rows.append({
            "video_id": video_id,
            "position": playlist_snippet.get("position"),
            "title": (
                video_snippet.get("title")
                or playlist_snippet.get("title", "")
            ),
            "description": video_snippet.get("description", ""),
            "channel": (
                video_snippet.get("channelTitle")
                or playlist_snippet.get("videoOwnerChannelTitle", "")
            ),
            "added": playlist_snippet.get("publishedAt", "")[:10],
            "published": video_snippet.get("publishedAt", "")[:10],
            "duration": video_content.get("duration"),
            "views": int(statistics["viewCount"])

            if statistics.get("viewCount") is not None else None,

            "likes": int(statistics["likeCount"])
            if statistics.get("likeCount") is not None else None,

            "category_id": video_snippet.get("categoryId"),
            "thumbnail": thumbnail,
            "url": (
                f"https://www.youtube.com/watch?v={video_id}"
                if video_id else None
            ),
        })

    return pd.DataFrame(rows)


 #Obtiene el título de una playlist de YouTube.
#Además, consulta los metadatos de la playlist para obtener el título, 
#y si no se encuentra, devuelve "Playlist sin título".
#recupera el nombre de la playlist
#mediante sus metadatos.
#Se mantiene separada de fetch_playlist() para distinguir
#la obtención del título de la recuperación de los vídeos
#y sus estadísticas.
@st.cache_data(ttl=600, show_spinner=False)
def fetch_playlist_title(api_key: str, playlist_id: str) -> str:


    client = Client(api_key=api_key)

    resp = client.playlists.list(
        playlist_id=playlist_id,
        part="snippet",
    )

    items = resp.to_dict().get("items", [])

    if not items:
        return "Playlist sin título"

    return items[0].get("snippet", {}).get(
        "title",
        "Playlist sin título"
    )