#-----------importaciones----------
import html
import streamlit as st
import pandas as pd
import plotly.express as px
import funciones_api as fun
import funciones_ui as ui

#-----------configuración-----------
st.set_page_config(
    page_title="YouTube Filter",
    layout="wide",
    page_icon="▶")

#-----------estilos CSS-----------
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Special+Gothic+Condensed+One&display=swap');
        h1, h2, h3, h4, h5, h6 {
            font-family: 'Special Gothic Condensed One', sans-serif !important;
        }
        .stApp h1 {
            color: #FF0033;
            font-size: 2.8rem;
            font-weight: 800;
            letter-spacing: -0.04em;
            line-height: 1.1;
            margin-bottom: 0.3rem;
        }

        button[data-testid="stBaseButton-secondaryFormSubmit"] {
            background-color: #FF2E31 !important;
            padding: 0px !important;
            /** width: 140px !important; **/
        }
        button[data-testid="stBaseButton-secondaryFormSubmit"] p {
            font-family: 'Special Gothic Condensed One', sans-serif !important;
            font-size: 1.5rem !important;
        }
        .stAppDeployButton > button, div[data-testid="stMainMenuList"] button {
            background-color: white !important;
        }
    
        .block-container {
            padding-top: 1.8rem;
            padding-bottom: 2rem;
        }

        .app-footer {
            margin-top: 3rem;
            padding: 1.25rem 0 0.5rem;
            border-top: 1px solid rgba(128, 128, 128, 0.25);
            text-align: center;
            color: rgba(128, 128, 128, 0.9);
            font-size: 0.85rem;
        }

        .video-metadata {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 0.8rem;
            margin-top: 0.2rem;
            margin-bottom: 0.8rem;
        }

        .metadata-column {
            display: flex;
            flex-direction: column;
            gap: 0.8rem;
        }

        .metadata-item {
            display: flex;
            flex-direction: column;
            gap: 0.1rem;
        }

        .metadata-label {
            font-size: 0.75rem;
            color: rgba(128, 128, 128, 0.9);
        }

        .metadata-value {
            font-size: 0.9rem;
            font-weight: 600;
            line-height: 1.2;
        }
    </style>
    """,
    unsafe_allow_html=True
)

#-----------constanted de configuración-----------
PLACEHOLDER_TITLES = {"Eliminar video",
                      "Video privado"
}

    #número de columnas de la galería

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

with st.form("playlist_form"):
    col1, col2 = st.columns([5,1])
    
    with col1:
        link = st.text_input(
            "URL de la playlist",
            placeholder="https://www.youtube.com/playlist?list=PLxxxxxxxx",
            label_visibility="collapsed"
        )
    
    with col2:
        submitted = st.form_submit_button("Ordenar Playlist",use_container_width=True)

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
 
# Menú de filtros: Por metadato, categoría (de video), o palabra específica
    col1, col2, col3 = st.columns([1,1,1])
    
    col2.metadato_filtro = st.selectbox("",
    ["duración", "más likes", "opción", "opción", "opción"],
    index=None,placeholder="Ordenar por duración, canal, número de likes...")

    col3.categoria_filtro = st.selectbox("",
    ["categoría a", "categoría b", "otra categoría"], # <-- enviar diccionario con categorías extraidas del dataframe principal
    index=None,placeholder="Filtrar por categorías")

    query = col1.text_input("Búsqueda avanzada")

# Inicio de la cuadricula, incluyendo titulo de playlist
    items = playlist["items"]
    cuadricula_df = fun.normalize(items)

    # st.download_button("Download raw JSON",data=json.dumps(playlist, indent=2, ensure_ascii=False),file_name=f"{playlist['playlistId']}.json",mime="application/json",)
    
    # hide_placeholders = col2.checkbox("esconder / privado", value=True)
    # if hide_placeholders: cuadricula_df = cuadricula_df[~cuadricula_df["title"].isin(PLACEHOLDER_TITLES)]

    if query:
        cuadricula_df = cuadricula_df[cuadricula_df["title"].str.contains(
            query,
            case=False,
            na=False,
            regex=False)]

    #st.caption(f"Posición: {int(position) + 1}")
   # st.caption(f"Posición: {int(position)} + 1")
    
    #-----------tarjetas de videos-----------

    # consigue titulo de playlist
    playlist_id = st.session_state.get("playlist_id")

    if not cuadricula_df.empty and playlist_id:
        st.subheader(fun.fetch_playlist_title(api_key, playlist_id))

    if cuadricula_df.empty:
        st.info("No se encontraron vídeos que coincidan con la búsqueda.")
    else:
        st.caption(f"Vídeos encontrados: {len(cuadricula_df)}")
    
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

                    #título y descripción
                    #titulos con un maximo de 60 caracteres y
                    #descripciones con un máximo de 140 caracteres
                    #si se excede se trunca y se agrega "..."

                    title = ui.truncate_text(
                        video.get("title", "Sin título"),
                        60
                    )
                    st.write(f"**{title}**")
                    description = ui.truncate_text(
                        video.get("description", ""),
                        140
                    )
                    if description:
                        st.caption(description)

                    #posición playlist
                    position = video.get("position")
                    if pd.notna(position):
                        st.caption(f"Posición: {int(position) + 1}")
                   
                    #información adicional del video
                    
                    duration = ui.format_duration(video.get("duration"))
                    views = ui.format_number(video.get("views"))
                    likes = ui.format_number(video.get("likes"))
                    published = ui.format_date(video.get("published"))
                    added = ui.format_date(video.get("added"))

                    st.divider()

                    metadata_html = f"""
                    <div class="video-metadata">
                    <div class="metadata-column">
                    <div class="metadata-item">
                    <span class="metadata-label">Duración</span>
                    <span class="metadata-value">{html.escape(str(duration))}</span>
                    </div>
                    <div class="metadata-item">
                    <span class="metadata-label">Likes</span>
                    <span class="metadata-value">{html.escape(str(likes))}</span>
                    </div>
                    <div class="metadata-item">
                    <span class="metadata-label">Publicado</span>
                    <span class="metadata-value">{html.escape(str(published))}</span>
                    </div>
                    </div>
                    <div class="metadata-column">
                    <div class="metadata-item">
                    <span class="metadata-label">Visitas</span>
                    <span class="metadata-value">{html.escape(str(views))}</span>
                    </div>
                    <div class="metadata-item">
                    <span class="metadata-label">Añadido</span>
                    <span class="metadata-value">{html.escape(str(added))}</span>
                    </div>
                    </div>
                    </div>
                    """

                    st.markdown(metadata_html, unsafe_allow_html=True)

                    url = video.get("url")
                    if pd.notna(url) and url:
                        st.link_button(
                            "▶ Ver vídeo",
                            url,
                            use_container_width=True
                        )

#-----------footer-----------
st.markdown(
    """
    <div class="app-footer">
        YouTube Filter · Proyecto de análisis y organización de playlists
    </div>
    """,
    unsafe_allow_html=True
)
