import openrouteservice
import os

# --- Configurar tu API Key directamente aquí ---
ORS_API_KEY = "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6IjU0ZDg1ZGE3OWVjMTQyN2VhMmUyYWJmNmU4ZjcxYzI2IiwiaCI6Im11cm11cjY0In0="  # 🔑 

def trazar_ruta_api(lat_o, lon_o, lat_d, lon_d):
    """
    Traza una ruta entre dos coordenadas usando OpenRouteService.
    Retorna un diccionario con geometría, distancia y tiempo.
    """
    try:
        client = openrouteservice.Client(key=ORS_API_KEY)
        coords = ((lon_o, lat_o), (lon_d, lat_d))

        route = client.directions(
            coordinates=coords,
            profile='driving-car',
            format='geojson',
            radiuses=[50000, 50000]  # permite buscar rutas hasta 50 km de los puntos
        )

        distancia_km = route['features'][0]['properties']['summary']['distance'] / 1000
        tiempo_min = route['features'][0]['properties']['summary']['duration'] / 60

        return {
            "geometry": route["features"][0]["geometry"],
            "distancia_km": distancia_km,
            "tiempo_min": tiempo_min
        }

    except Exception as e:
        print("❌ Error al generar la ruta:", e)
        return None
