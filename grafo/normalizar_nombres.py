import unicodedata

def normalizar(texto):
    """
    Corrige automáticamente nombres corruptos tipo 'HuÃ¡nuco' → 'Huánuco'.
    También elimina dobles codificaciones, reemplaza símbolos raros
    y devuelve texto limpio con acentos correctos.
    """
    if not isinstance(texto, str):
        return texto
    
    # Correcciones específicas por doble codificación UTF-8
    fixes = {
        "Ã¡": "á",
        "Ã©": "é",
        "Ãí": "í",
        "Ã³": "ó",
        "Ãº": "ú",
        "Ã": "Á",
        "Ã‰": "É",
        "Ã": "Í",
        "Ã": "Ó",
        "Ã": "Ú",
        "Ã±": "ñ",
        "Ã‘": "Ñ",
        "Ã¼": "ü",
        "Ãœ": "Ü",
        "Ã": "í",  # fallback común
    }

    fixed = texto
    for wrong, correct in fixes.items():
        fixed = fixed.replace(wrong, correct)

    # Normalizar espacios y mayúsculas
    fixed = unicodedata.normalize("NFC", fixed).strip()

    return fixed
