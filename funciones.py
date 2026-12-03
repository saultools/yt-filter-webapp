import re
from urllib.parse import parse_qs, urlparse

import json
import pandas as pd

import streamlit as st
from pyyoutube import Client

PLACEHOLDER_TITLES = {"Deleted video", "Private video"}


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


@st.cache_data(ttl=600, show_spinner="Fetching playlist...")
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


# ---------- UI ----------
st.set_page_config(page_title="Playlist Viewer", layout="wide")
st.title("▶️ Playlist Viewer")

api_key = st.secrets.get("YOUTUBE_API_KEY", "")
if not api_key:
    st.error("Set YOUTUBE_API_KEY in .streamlit/secrets.toml to use this app.")
    st.stop()

with st.form("playlist_form"):
    link = st.text_input(
        "Playlist link",
        placeholder="https://www.youtube.com/playlist?list=PLxxxxxxxx",
    )
    submitted = st.form_submit_button("Load playlist")

if submitted:
    playlist_id = extract_playlist_id(link)
    if not playlist_id:
        st.error("Couldn't find a playlist ID in that link. Make sure it contains `list=`.")
    else:
        try:
            st.session_state["playlist"] = fetch_playlist(api_key, playlist_id)
        except Exception as e:
            st.error(f"Failed to fetch playlist: {e}")

playlist = st.session_state.get("playlist")

if not playlist or not playlist.get("items"):
    st.info("Paste a public playlist link above to get started.")
else:
    items = playlist["items"]
    df = normalize(items)

    st.download_button(
        "Download raw JSON",
        data=json.dumps(playlist, indent=2, ensure_ascii=False),
        file_name=f"{playlist['playlistId']}.json",
        mime="application/json",
    )

    col1, col2 = st.columns([3, 1])
    query = col1.text_input("Search titles")
    hide_placeholders = col2.checkbox("Hide deleted/private", value=True)

    if hide_placeholders:
        df = df[~df["title"].isin(PLACEHOLDER_TITLES)]
    if query:
        df = df[df["title"].str.contains(query, case=False, na=False)]

    st.caption(f"{len(df)} of {len(items)} videos")
    st.dataframe(
        df,
        hide_index=True,
        use_container_width=True,
        column_config={
            "thumbnail": st.column_config.ImageColumn("Thumb", width="small"),
            "url": st.column_config.LinkColumn("Link", display_text="Watch"),
            "position": st.column_config.NumberColumn("#", width="small"),
        },
    )