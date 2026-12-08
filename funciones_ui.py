"""
Funciones auxiliares para la presentación de los vídeos.

Centraliza las operaciones de formato para evitar repetir
código dentro de app.py.

Permite limitar textos, formatear números y fechas,
convertir duraciones y comprobar si los datos están disponibles.
"""

import re

import pandas as pd

    #-----------Limitar texto-----------
def truncate_text(text, limit):
    if not isinstance(limit, int) or isinstance(limit, bool):
        raise TypeError("El límite debe ser un número entero.")

    if limit < 0:
        raise ValueError("El límite no puede ser negativo.")

    if not has_value(text):
        return ""
    text = str(text).strip()

    if len(text) <= limit:
        return text

    if limit <= 3:
        return "." * limit

    return text[:limit - 3].rstrip() + "..."

    #-----------Formatear números-----------
def format_number(value):
    if not has_value(value):
        return "No disponible"

    try:
        number = int(value)
        return f"{number:,}".replace(",", ".")
    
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
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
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
    if not has_value(value):
        return "No disponible"

    match = re.fullmatch(
        r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?",
        str(value)
    )

    if not match or not any(match.groups()):
        return "No disponible"

    hours, minutes, seconds = match.groups()

    hours = int(hours or 0)
    minutes = int(minutes or 0)
    seconds = int(seconds or 0)

    if hours:
        return f"{hours}:{minutes:02d}:{seconds:02d}"
    return f"{minutes}:{seconds:02d}"
