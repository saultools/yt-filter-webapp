import streamlit as st
import pandas as pd
import plotly.express as px
import funciones as fun

#configuracion
st.set_page_config(layout="wide")

# ---------- UI ----------
PLACEHOLDER_TITLES = {"Eliminar video", "Video privado"}
st.set_page_config(page_title="Youtube filter", layout="wide")
st.title("Youtube Filter")

api_key = st.secrets.get("YOUTUBE_API_KEY", "")
if not api_key:
    st.error("Configura YOUTUBE_API_KEY en .streamlit/secrets.toml para usar esta aplicación.")
    st.stop()

with st.form("playlist_form"):
    link = st.text_input(
        "Link de la lista de reproducción",
        placeholder="https://www.youtube.com/playlist?list=PLxxxxxxxx",
    )
    submitted = st.form_submit_button("Cargar lista de reproducción")

if submitted:
    playlist_id = fun.extract_playlist_id(link)
    if not playlist_id:
        st.error("No se pudo encontrar el Id de la lista de reproducción. Asegúrate de que contenga `list=`.")
    else:
        try:
            st.session_state["Lista de reproducción"] = fun.fetch_playlist(api_key, playlist_id)
        except Exception as e:
            st.error(f"No se pudo cargar la lista de reproducción: {e}")

playlist = st.session_state.get("Lista de reproducción")

if not playlist or not playlist.get("items"):
    st.info("Pega un enlace de lista de reproducción pública arriba para empezar.")
else:
    #nombre lista videos
    st.title("Saul ponme la funcion de titulo de playlist aqui")

    items = playlist["items"]
    df = fun.normalize(items)

    # st.download_button("Download raw JSON",data=json.dumps(playlist, indent=2, ensure_ascii=False),file_name=f"{playlist['playlistId']}.json",mime="application/json",   )

    col1, col2 = st.columns([3, 1])
    query = col1.text_input("Buscar títulos")
    hide_placeholders = col2.checkbox("esconder /privado", value=True)

    if hide_placeholders:
        df = df[~df["title"].isin(PLACEHOLDER_TITLES)]
    if query:
        df = df[df["title"].str.contains(query, case=False, na=False)]

    st.caption(f"{len(df)} de {len(items)} videos")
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
    