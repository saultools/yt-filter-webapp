
    #-----------Limitar texto-----------
def truncate_text(text, limit):
    """Limita un texto a un número máximo de caracteres."""

    if pd.isna(text):
        return ""

    text = str(text).strip()

    if len(text) <= limit:
        return text

    return text[:limit - 3].rstrip() + "..."

    #-----------Formatear números-----------
def format_number(value):
    """Formatea números con separadores de miles."""

    if not has_value(value):
        return "No disponible"

    try:
        return f"{int(value):,}".replace(",", ".")

    except (ValueError, TypeError, OverflowError):
        return "No disponible"
    #-----------Formatear fechas-----------
def format_date(value):
    """Convierte una fecha ISO a DD/MM/YYYY."""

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
    """Comprueba si un valor existe y no es nulo."""

    if value is None:
        return False

    try:
        return not pd.isna(value)

    except (TypeError, ValueError):
        return True

    #-----------Obtener información de un vídeo-----------
def get_video_value(video, *keys):
    """Obtiene el primer valor disponible entre varias claves."""

    for key in keys:
        value = video.get(key)

        if has_value(value):
            return value

    return None