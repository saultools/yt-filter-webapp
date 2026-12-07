"""
Funciones auxiliares para la presentación de los vídeos.

Centraliza las operaciones de formato para evitar repetir
código dentro de app.py.

Permite limitar textos, formatear números y fechas,
convertir duraciones y comprobar si los datos están disponibles.
"""

import pandas as pd
import pandas as pd

    #-----------Limitar texto-----------
def truncate_text(text, limit):
    #Limita un texto a un número máximo de caracteres.

    if pd.isna(text):
        return ""
    text = str(text).strip()

    if len(text) <= limit:
        return text
    return text[:limit - 3].rstrip() + "..."

    #-----------Formatear números-----------
def format_number(value):
    #Formatea números con separadores de miles."""

    if not has_value(value):
        return "No disponible"

    try:
        return f"{int(value):,}".replace(",", ".")
    
    except (ValueError, TypeError, OverflowError):
        return "No disponible"
        
    #-----------Formatear fechas-----------
def format_date(value):
    #Convierte una fecha ISO a DD/MM/YYYY."""
    if not has_value(value):
        return "No disponible"
    date = pd.to_datetime(
        value,
        errors="coerce",
        utc=True
    )

    if pd.isna(date):
        return "No disponible"

    return date.strftime("%d/%m/%Y")

    #-----------Valor existente-----------
def has_value(value):
    #Comprueba si un valor existe y no es nulo.

    if value is None:
        return False

    try:
        return not pd.isna(value)

    except (TypeError, ValueError):
        return True

    #-----------Obtener información de un vídeo-----------
def get_video_value(video, *keys):
    #Obtiene el primer valor disponible entre varias claves.

    for key in keys:
        value = video.get(key)

        if has_value(value):
            return value

    return None

    #-----------Duración de video en formato reconocibke-----------
def format_duration(value):
    #Traduce la duración de un video de YouTube de formato ISO 8601 a un formato legible (HH:MM:SS). 

    if not has_value(value):
        return "No disponible"
    import re
    match = re.fullmatch(
        r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?",
        str(value)
    )
    if not match:
        return "No disponible"
    
    hours, minutes, seconds = match.groups()

    hours = int(hours or 0)
    minutes = int(minutes or 0)
    seconds = int(seconds or 0)

    if hours:
        return f"{hours}:{minutes:02d}:{seconds:02d}"
    return f"{minutes}:{seconds:02d}"