# Youtube Playlist Filter

> Dashboard web para ver todos los vídeos de cualquier lista de reproducción de YT pública de manera organizada, construido con el  lenguaje de programación Python, y con librerías de manipulación y presentación de datos: Pandas, Streamlit, y Matplotlib.

![Diagrama provisional](/referencia/screenshot-sin-matplotlib.png)

# Lógica de aplicación (funcionamiento)

Primero, se pide al usuario la **URL de una playlist pública** de youtube a organizar; desde la cual **se extrae automáticamente el playlist ID** (utilizando expresiones regulares y urllib), para pasarlo a la librería [python-youtube](https://github.com/sns-sdks/python-youtube), la cual **solicita mediante método GET y recibe (en formato JSON) la información de la playlist**, El acceso a la información de las listas se hace a través de la API pública de Youtube (YouTube API V3).

Con esta respuesta JSON de la API, **se prepara la información relevante en un pandas dataframe**, presentándose en el navegador en **un dashboard web modificable, construido con Streamlit**.

En este dashboard usuario se le presentan dos secciones principales:

Una, primera, con gráficos interactivos (mediante el uso de tres fitros individuales y compatibles entre sí), ubicados en la barra de navegación superior, modificados mediante el uso de Pandas dataframes customizados por el usuario usando los selectores de la web.
La cuadrícula, (una "st.table" altamente modificados visualmente, alimentada por el pandas dataframe filtrado) se pasan a la librería Matpotlib para el dibujo de diagramas en la segunda pestaña.

La siguiente sección PONER AQUI COMO FUNCIONAN LOS GRAFICOS DE MATPLOTLIB (Por hacer)

### Cómo usar la aplicación
1. Descargar el repositorio y abrirlo en una terminal. Crear un entorno virtual de python  ``` python -m venv .venv``` y ACTIVARLO.
1. Instalar los requirements.txt con PIP en el entorno virtual:  ``` pip install -r requirements.txt```
1. Correr el comando, desde el .venv activado: ``` streamlit run app.py```

**Playlists para hacer pruebas:** (enlaces para copiar y pegar)
1. [Tecnología](https://www.youtube.com/watch?v=yTXHZxXXjPI&list=PLI7DzplO2FYQiqZG4DSe9dBFdlWwrSpUV&pp)
3. [Cocina y café](https://www.youtube.com/watch?v=8dp0NHN1bh4&list=PLI7DzplO2FYSeJbTuwcZSZa-Q_lSgpg1d&pp)
3. [Música (DJ sets)](https://www.youtube.com/watch?v=cmUov7X5Pjc&list=PLwNezwhuNNtHHr_2yd3m1k_hf2tiKE8Iu)

## Documentación y librerías usadas
- [youtube API v3](https://developers.google.com/youtube/data)
  - [llamadas a yotube API](https://googleapis.dev/java/google-api-services-youtube/latest/com/google/api/services/youtube/YouTube.html)

- [Deepwiki python-youtube](https://deepwiki.com/sns-sdks/python-youtube/1.1-getting-started)
  - [Módulo client, de python-youtube](https://sns-sdks.lkhardy.cn/python-youtube/usage/work-with-client/) 

- [Documentación Streamlit](https://docs.streamlit.io/)
    - [Referencia de elementos streamlit](https://cheat-sheet.streamlit.app/)

- [Pandas docs](https://pandas.pydata.org/docs/reference/index.html)
- [Librería "re"](https://docs.python.org/3/library/re.html) (expresiones regulares) y [urllib](https://docs.python.org/3/library/re.html) (parsear enlaces)
- [Matplotlib docs](https://matplotlib.org/stable/users/explain/quick_start.html)

---

### Sobre los autores:
Saúl es un electricista madrileño, apasionado del buen café y del senderismo de montaña. Es [@Saultools](https://github.com/saultools) en github.

Aarón es DESCRIPCIÓN AQUI. Es [@Aaronrivera](https://github.com/Aaronrrivera) en github.

### Sobre el proyecto:

> Proyecto colaborativo de fin de curso del taller 150H DyV de datos con Python en Getafe, Madrid de Oct-Dic 2026.
- Lista de [Tareas y futuras mejoras](/tareas.md)