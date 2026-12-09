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

@st.cache_data(ttl=600, show_spinner="Cargando...") # tuve que añadir cache 10 minutos de Streamlit porque la API gasta mucho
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

def normalize(items: list[dict]) -> pd.DataFrame: # normalize crea el dataframe principal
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
        video_id = (
            playlist_content.get("videoId")
            or playlist_snippet.get("resourceId", {}).get("videoId")
        )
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

# funciones para filtrar df por categoria y metadatos
ORDEN = {
    "Duración: más largos primero": ("duration", True),
    "Duración: de cortos a largos": ("duration", False),
    "De más likes a menos": ("likes", True),
    "Más vistos": ("views", True),
    "Por canal A-Z": ("channel", False),
    "De nuevo a antiguo": ("published", True),
    "Orden en que se añadió a la lista": ("position", False),
}

def duracion_a_segundos(iso):
    td = pd.to_timedelta(iso, errors="coerce") # parsear tiempo ISO 8601 directamente con pandas
    if pd.isna(td):
        return None
    return int(td.total_seconds())

@st.cache_data(ttl=300, show_spinner=False)
def fetch_nombres_categorias(api_key: str, region: str = "ES") -> dict[str, str]:
    client = Client(api_key=api_key)
    resp = client.videoCategories.list(part="snippet", region_code=region)
    return {
        c["id"]: c.get("snippet", {}).get("title", f"Categoría {c['id']}")
        for c in resp.to_dict().get("items", [])
    }

def categorias_en_playlist(df, nombres: dict[str, str]) -> dict[str, str]:
    ids = set(df["category_id"].dropna())
    pares = {nombres.get(i, f"Categoría {i}"): i for i in ids}
    return dict(sorted(pares.items()))


def filtrar_por_categoria(df, category_id):
    if category_id is None:
        return df
    return df[df["category_id"] == category_id]


def ordenar_df(df, criterio):
    if criterio not in ORDEN:
        return df
    columna, descendente = ORDEN[criterio]
    out = df.copy()
    if columna == "duration":
        out["_orden"] = out["duration"].map(duracion_a_segundos)
        columna = "_orden"
    out = out.sort_values(
        columna,
        ascending=not descendente,
        na_position="last",
        kind="stable",
    )
    return out.drop(columns="_orden", errors="ignore")

def filtrar_por_texto(df, texto):
    if not texto or not texto.strip():
        return df
    return df[df["title"].str.contains(
        texto.strip(),
        case=False,
        na=False,
        regex=False,
    )]

def aplicar_filtros(df, criterio, category_id, texto):
    """Aplica categoría, texto y orden, en ese orden."""
    vista = filtrar_por_categoria(df, category_id)
    vista = filtrar_por_texto(vista, texto)
    return ordenar_df(vista, criterio)