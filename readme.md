# Youtube Playlist Sorter

> Proyecto de visualización de datos

Dashboard web para ver el contenido de cualquier lista de reproducción de YT pública (u oculta) de manera organizada, construido con el lenguaje de programación Python: y mejorado con librerías de manipulación y presentación de datos Matplotlib, Pandas y Streamlit.

![Diagrama provisional](/referencia/diagrama-prototipo.png)

## Lógica de aplicación

Primero, se le pide al usuario la URL de una playlist pública de youtube a organizar; desde la cual se extrae automáticamente (utilizando expresiones regulares) el playlist ID, para pasarlo a la librería [python-youtube](https://github.com/sns-sdks/python-youtube), la cual solicita mediante método GET y recibe (en formato JSON) la información de la playlist, desde la Youtube API V3.

Con esta respuesta JSON de la API, se procesa la información relevante en un dashboard web, construido con la librería Streamlit.

AL usuario se le presentan dos secciones principales:

Una, primera, con gráficos interactivos (mediante el uso de dos fitros individuales, ubicados en la barra de navegación superior), dibujados mediante el uso de Polars dataframes customizados por el usuario mediante filtros disponibles; que se pasan a la librería Matpotlib para el dibujo de diagramas en pantalla.

La siguiente sección PONER AQUI COMO FUNCIONAN LOS GRAFICOS DE MATPLOTLIB

## Recursos de soporte

Playlists IDs para hacer pruebas:
1. Tecnología: PLI7DzplO2FYRE_nlVRJkeEEmc5yQtjurU
2. Cocina y comida: PLI7DzplO2FYSeJbTuwcZSZa-Q_lSgpg1d
3. [PARA PRUEBAS ESTA](https://www.youtube.com/watch?v=bzDxa9da_Fk&list=PLLU_IzzSGosPOK5vv3DkxgXKDOY6On82u)

Alguna documentación de librerías usadas:
- [Deepwiki python-youtube](https://deepwiki.com/sns-sdks/python-youtube/1.1-getting-started)
- [Referencia de elementos streamlit](https://cheat-sheet.streamlit.app/)
- [Documentación Streamlit](https://docs.streamlit.io/)
- [Pandas docs](https://pandas.pydata.org/docs/reference/index.html)
- [Matplotlib docs](https://matplotlib.org/stable/users/explain/quick_start.html)


## Sobre los autores:
Saúl es un electricista madrileño, apasionado del buen café y del trekking de montaña. Es [@saultools](https://github.com/saultools) en github.

Aarón es DESCRIPCIÓN AQUI. Es [@Aaronrivera](https://github.com/Aaronrrivera) en github.