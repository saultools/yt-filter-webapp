#-----------importaciones----------
import html
import streamlit as st
import pandas as pd
import plotly.express as px
import funciones_api as fun

#-----------configuración-----------
st.set_page_config(
    page_title="YouTube Filter",
    layout="wide",
    page_icon="▶")

#-----------constanted de configuración-----------
PLACEHOLDER_TITLES = {"Eliminar video",
                      "Video privado"
}
NUM_COLUMNS = 4
#-----------cabezera-----------
st.title("YouTube Filter")

st.caption(
    "Analiza, organiza y categoriza vídeos de tus playlists favoritas de YouTube."
)
#-----------formulario carga playlist-----------

api_key = st.secrets.get("YOUTUBE_API_KEY", "")
if not api_key:
    st.error("Configura YOUTUBE_API_KEY en .streamlit/secrets.toml para usar esta aplicación.")
    st.stop()

st.subheader("Cargar playlist")

with st.form("playlist_form"):
    col1, col2 = st.columns([5,1])
    
    with col1:
        link = st.text_input(
            "URL de la playlist",
            placeholder="https://www.youtube.com/playlist?list=PLxxxxxxxx",
            label_visibility="collapsed"
        )
    
    with col2:
        submitted = st.form_submit_button(
            "Escanear",
            use_container_width=True
        )

# variables necesearias para todo el código de abajo

#-----------extraer ID-----------

if submitted:
    playlist_id = fun.extract_playlist_id(link)
    if not playlist_id:
        st.error("No se pudo encontrar el Id de la lista de reproducción. Asegúrate de que contenga `list=`.")
    else:
        try:
            st.session_state["playlist_id"] = playlist_id
            st.session_state["Lista de reproducción"] = fun.fetch_playlist(api_key, playlist_id)
        except Exception as e:
            st.error(f"No se pudo cargar la lista de reproducción: {e}")

playlist = st.session_state.get("Lista de reproducción")
playlist_id = st.session_state.get("playlist_id")

if not playlist or not playlist.get("items"):
    st.info("Pega un enlace de lista de reproducción pública arriba para empezar.")

else:
    #nombre lista videos
    '''
    Si queremos mostrar el nombre de la lista, tendremos que revisar 
    funciones.py y ver como es que obtenemos los metadatos
    '''
    playlist_name = playlist.get("snippet", {})

    playlist_title = (
        playlist_name.get("title")
        or playlist.get("title")
        or playlist.get("playListTitle")
        or "Lista de reproducción cargada"
    )

    st.subheader(playlist_title)
# selecctores de filtro: Por "metadatos" y "categoría (de video)"
    metadato_filtro = st.selectbox(
    "",
    ["duración", "más likes", "opción", "opción", "opción"],
    index=None,placeholder="Ordenar por duración, canal, número de likes...")

    categoria_filtro = st.selectbox(
    "",
    ["categoría a", "categoría b", "otra categoría"], # <-- enviar diccionario con categorías extraidas del dataframe principal
    index=None,placeholder="Filtrar por categorías")

# consigue titulo de playlist
    playlist_id = st.session_state.get("playlist_id")
    if playlist and playlist.get("items") and playlist_id:
        st.title(fun.fetch_playlist_title(api_key, playlist_id))

    items = playlist["items"]
    st.write("Claves del primer elemento recibido:")
    st.write(items[0].keys())

    st.json(items[0])

    cuadricula_df = fun.normalize(items)

    st.write("Columnas disponibles:", cuadricula_df.columns.tolist())
    st.dataframe(cuadricula_df.head())

    # st.download_button("Download raw JSON",data=json.dumps(playlist, indent=2, ensure_ascii=False),file_name=f"{playlist['playlistId']}.json",mime="application/json",   )

    col1, col2 = st.columns([3, 1])
    query = col1.text_input("Buscar títulos")
    
    hide_placeholders = col2.checkbox("esconder / privado", value=True)

    if hide_placeholders:
        cuadricula_df = cuadricula_df[~cuadricula_df["title"].isin(PLACEHOLDER_TITLES)]
    if query:
        cuadricula_df = cuadricula_df[cuadricula_df["title"].str.contains(
            query,
            case=False,
            na=False,
            regex=False)]

    #st.caption(f"Posición: {int(position) + 1}")
   # st.caption(f"Posición: {int(position)} + 1")
    
    #-----------tarjetas de videos-----------

    st.subheader("Vídeos de la playlist")

    #número de columnas de la galería

    NUM_COLUMNS = 4

    #divición de los videos en filas
    for start in range(0, len(cuadricula_df), NUM_COLUMNS):
            
        #cuatro columnas
        cols = st.columns(NUM_COLUMNS)
        
        #videos correspondientes a esa fila
        videos_row = cuadricula_df.iloc[start:start + NUM_COLUMNS]
        for col, (_, video) in zip(cols, videos_row.iterrows()):
            with col:

                #tarjeta de vídeo
                with st.container(border=True):
                #miniatura
                    thumbnail = video.get("thumbnail")
                    if pd.notna(thumbnail) and thumbnail:
                        st.image(
                            thumbnail,
                            use_container_width=True
                        )
                    else:
                        st.caption("Miniatura no disponible")
                    #título
                    title = video.get("title", "Sin título")
                    st.write(f"**{title}**")
                    #posición playlist
                    position = video.get("position")
                    if pd.notna(position):
                        st.caption(f"Posición: {int(position) + 1}")
                    #información adicional
                    channel = video.get("channel")
                    duration = video.get("duration")
                    views = video.get("viewCount")
                    added = video.get("added")                    
                    if pd.notna(channel) and channel:
                        st.caption(f"Canal: {channel}")
                        
                    if pd.notna(duration) and duration:
                        st.caption(f"Duración: {duration}")
                        
                    if pd.notna(views):
                        st.caption(f"Visualizaciones: {views:,}")
                        
                    if pd.notna(added) and added:
                        st.caption(f" Agregado en: {added}")
                        
                    #enlace del video
                    url = video.get("url")
                    if pd.notna(url) and url:
                        st.link_button(
                            "▶ Ver vídeo",
                            url,
                            use_container_width=True
                        )
