# Tareas conjuntas
- [x] Se iniciará un repositorio de github compartido, con acceso por terminal y visual studio al remoto.

## Saúl
- [x] Escribir un readme decente, inicial
    - [ ] Escribir [readme final](/readme.md)
- [x] Se hará un diagrama de funcionalidad básico antes de escribir código
    
- [x] Preparar el backend y las conexiones a la api de YT.
- [x] dar funcion de titulo de playlist a aaron

- [ ] preparar filtros por metadatos de video,, pasar dataframe modificado a aaron
    - [x] placeholder
    - [x] función
    - [x] dataframe modificado pasa correctamente a cuadricula 
- [ ] preparar filtros por categoria general, pasar dataframe modificado a aaron
    - [x] placeholder
    - [x] función
    - [x] dataframe modificado pasa correctamente a cuadricula 
**UI**
- [x] quitar cargar playlist h2
- [x] sacar categoria general saul, ocultar tarjeta
- [x] barras cortas (hacer grupo de tres columnas de filtros, de 3x1)


## Aarón
- [x] Se encarga de frontend (diseño de la interfaz)
- [x] Interfaz datos (vacios) streamlit basada en [la referencia](/referencia/Page%201.pdf)
- [x] Datos: views, likes, fecha publicación, duración, canal (creación def)
- [x] descripcion 140 caracteres(creación def)
- [x] titulo 60 caracteres (creación def)
- [x] comentar esconder priv
- [x] funciones auxiliares para la UI:
    - [x] Limitar txt
    - [x] Formatear números
    - [x] Formatear fechas
    - [x] Comprobar la existencia de valor existente

- [x] ampliar funciones api
- [x] mejoras en la info de los metadatos para evitar errores 


- [x] hacer h1 grande, con color,
    - [ ] ~~reducir la distancia h1 hacia arriba~~
- [x] ccs custom en streamlit!
- [x] jerarquias de textos
- [x] crear filtro de busqueda avanzada (items por texto)
- [x] footer

# Futuras tareas

**UI**
- [ ] Sustituir botón de "ver vídeo" en la cuadrícula, por un click/enlace en la thumbnail del vídeo
- [ ] Añadir GIF a thumbnail cuando hovering con ratón
- [ ] mover custom CSS a su propio styles.css

**Back-end**
- [ ] Escribir [funciones.md](/funciones.md)
- [ ] rotar API key de youtube después de que Antonio evalúe el ejercicio.
    - [ ] sacar secrets.toml de la repo pública mediante .gitignore
- [ ] Aprovechar que el módulo python-youtube perrmite Google Oauth para que el usuario seleccione sus propias listas privadas.