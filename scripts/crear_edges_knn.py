import pandas as pd
import numpy as np
from sklearn.neighbors import KDTree
import math
import os

# ----------------------------------------------
# CONFIG
# ----------------------------------------------

INPUT_PATH = "data/data-1763679942344.csv"     # Tu dataset original
OUTPUT_PATH = "data/edges_knn.csv"             # Nuevo archivo de edges
K = 5                                           # Vecinos por nodo

# ----------------------------------------------
# FUNCIÓN HAVERSINE (distancia en km)
# ----------------------------------------------

def haversine(lat1, lon1, lat2, lon2):
    R = 6371  # radio de la Tierra en km
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        np.sin(dlat / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    )
    c = 2 * np.arcsin(np.sqrt(a))
    return R * c  # km


# ----------------------------------------------
# CARGAR DATASET BASE (2325 NODOS)
# ----------------------------------------------

print("📌 Cargando dataset de nodos reales...")

df = pd.read_csv(INPUT_PATH, encoding="latin1")   # ← evita errores UTF-8
df = df.rename(columns={
    "lat_ajustada": "lat",
    "lon_ajustada": "lon"
})

# Validación
if not {"region", "lat", "lon"}.issubset(df.columns):
    raise ValueError("El CSV no tiene columnas: region, lat, lon")


print(f"✔ {len(df)} nodos cargados.")


# ----------------------------------------------
# CREAR KDTREE
# ----------------------------------------------

coords = df[["lat", "lon"]].to_numpy()
tree = KDTree(coords, leaf_size=30, metric="euclidean")

print("📌 Calculando vecinos KNN...")


# ----------------------------------------------
# GENERAR EDGES
# ----------------------------------------------

edges = []

for idx, row in df.iterrows():
    # Distancias solo para encontrar vecinos (euclidian ≠ haversine)
    dists, indices = tree.query([coords[idx]], k=K+1)

    for neighbor_idx in indices[0][1:]:  # saltamos el mismo nodo (posición 0)
        lat1, lon1 = row["lat"], row["lon"]
        lat2, lon2 = df.loc[neighbor_idx, "lat"], df.loc[neighbor_idx, "lon"]

        distancia_real = haversine(lat1, lon1, lat2, lon2)
        tiempo_min = (distancia_real / 60) * 60   # ≈ 60 km/h promedio
        costo_soles = distancia_real * 3.8

        edges.append({
            "origen": row["region"],
            "destino": df.loc[neighbor_idx, "region"],
            "lat_origen": lat1,
            "lon_origen": lon1,
            "lat_destino": lat2,
            "lon_destino": lon2,
            "distancia_km": round(distancia_real, 3),
            "tiempo_min": round(tiempo_min, 1),
            "costo_soles": round(costo_soles, 2),
        })

print(f"✔ {len(edges)} conexiones generadas (Grafo KNN con k={K})")


# ----------------------------------------------
# ELIMINAR EDGES DUPLICADOS (A→B y B→A repetidos)
# ----------------------------------------------

edges_df = pd.DataFrame(edges)
edges_df["pair"] = edges_df.apply(
    lambda r: tuple(sorted([r["origen"], r["destino"]])),
    axis=1
)

edges_df = edges_df.drop_duplicates(subset="pair").drop(columns="pair")

print(f"✔ Tras eliminar duplicados: {len(edges_df)} edges finales.")


# ----------------------------------------------
# EXPORTAR
# ----------------------------------------------

edges_df.to_csv(OUTPUT_PATH, index=False, encoding="utf-8-sig")
print(f"🎉 Archivo generado: {OUTPUT_PATH}")
