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


@st.cache_data(ttl=600, show_spinner="Cargando...")
def fetch_playlist(api_key: str, playlist_id: str) -> dict:
    """Fetch every item in a playlist and return it as a plain JSON-serializable dict."""
    client = Client(api_key=api_key)
    items, page_token = [], None

    while True:
        resp = client.playlistItems.list(
            playlist_id=playlist_id,
            part="snippet,contentDetails",
            max_results=50,
            page_token=page_token,
        )
        data = resp.to_dict()
        items.extend(data.get("items", []))
        page_token = data.get("nextPageToken") or data.get("next_page_token")
        if not page_token:
            return {"playlistId": playlist_id, "items": items}


def normalize(items: list[dict]) -> pd.DataFrame:
    """Flatten raw playlistItems into a display table."""
    rows = []
    for it in items:
        sn = it.get("snippet", {})
        cd = it.get("contentDetails", {})
        thumbs = sn.get("thumbnails", {})
        thumb = (thumbs.get("medium") or thumbs.get("default") or {}).get("url")
        video_id = cd.get("videoId") or sn.get("resourceId", {}).get("videoId")

        rows.append({
            "position": sn.get("position"),
            "title": sn.get("title", ""),
            "channel": sn.get("videoOwnerChannelTitle", ""),
            "added": sn.get("publishedAt", "")[:10],
            "thumbnail": thumb,
            "url": f"https://www.youtube.com/watch?v={video_id}" if video_id else None,
        })
    return pd.DataFrame(rows)

def fetch_playlist_title(api_key: str, playlist_id: str) -> str:
    if not playlist_id:
        raise ValueError("playlist_id está vacío o no se recibió")

    client = Client(api_key=api_key)
    resp = client.playlists.list(
        playlist_id=playlist_id,
        part="snippet",
    )

    items = resp.to_dict().get("items", [])
    if not items:
        return "Playlist sin título"

    return items[0].get("snippet", {}).get("title", "Playlist sin título")

