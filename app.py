import streamlit as st
import pandas as pd
import plotly.express as px

#configuracion
st.set_page_config(layout="wide")

#título
st.title("Youtbe Filter")

#fila filtros

col1, col2, col3, col4, col5 = st.columns(
    [2, 2, 1.5, 1.5, 1]
)

'''
    #no necesario?!
with col1:
    api_key = st.text_input(
        "API key",
        placeholder="youtube api key"
    )
'''
    #Introducir url
with col1:
    url_playlist = st.text_input(
        "url",
        placeholder="play list url")
        

st.selectbox("ordenar por tipo")
st.selectbox("ordenar por categoría")

if st.button("scan"):
    st.success("scaning")
    
df = pd.DataFrame({
    'Categoria': ['A', 'B', 'C', 'A', 'B', 'C'],
    'Valor': [10, 20, 15, 12, 22, 18]
})

#selector de gráficos
grafico = st.selectbox("graphics:",
                       ["Barras", "Líneas"])

if grafico == "Barras":
    fig = px.bar(df, x='Categoria', y='Valor', title="Gráfico de Barras")
    st.plotly_chart(fig, use_container_width=True)

elif grafico == "Línea":
    fig = px.line(df, x='Categoria', y='Valor', title="Gráfico de Línea")
    st.plotly_chart(fig, use_container_width=True)

#nombre de la lista de video
st.subheader("Nombre de la lista")

#contenido de la lista de videos