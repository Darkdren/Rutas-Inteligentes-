# ============================================
# grafo/api_rutas.py — Versión estable (Opción 1)
# Rutas ORS usando el perfil driving-hgv
# ============================================

import requests

def trazar_ruta_real(api_key, coords_list):
    """
    coords_list = [(lat, lon), (lat, lon), ...]
    Devuelve stats y coords para Folium.
    """

    # Filtrar puntos inválidos
    coords_list = [(lat, lon) for lat, lon in coords_list if lat is not None and lon is not None]

    if len(coords_list) < 2:
        raise Exception("❌ No hay suficientes puntos válidos para trazar una ruta real.")

    # ORS requiere [lon, lat]
    ors_coords = [[lon, lat] for lat, lon in coords_list]

    # Eliminar duplicados consecutivos
    cleaned = []
    for c in ors_coords:
        if not cleaned or cleaned[-1] != c:
            cleaned.append(c)
    ors_coords = cleaned

    # =============================================
    # 🔥 CAMBIO PRINCIPAL: usar driving-hgv (más estable)
    # =============================================
    url = "https://api.openrouteservice.org/v2/directions/driving-hgv/geojson"

    headers = {"Authorization": api_key}
    payload = {"coordinates": ors_coords}

    response = requests.post(url, json=payload, headers=headers)
    data = response.json()

    # Manejo de errores
    if "error" in data:
        raise Exception(f"❌ ORS respondió error:\n{data}")

    if "features" not in data or not data["features"]:
        raise Exception(f"❌ ORS no devolvió rutas:\n{data}")

    ruta = data["features"][0]

    summary = ruta["properties"]["summary"]
    distancia_km = summary["distance"] / 1000
    duracion_min = summary["duration"] / 60
    costo_soles = round(distancia_km * 3.8, 2)

    # coords para folium: (lat, lon)
    coords_trazado = [(lat, lon) for lon, lat in ruta["geometry"]["coordinates"]]

    stats = {
        "distancia_km": round(distancia_km, 2),
        "duracion_min": round(duracion_min, 2),
        "costo_soles": costo_soles
    }

    return stats, coords_trazado
