# grafo/cargar_grafo_rutas.py

import pandas as pd
import networkx as nx
import os
import unidecode

DATA_DIR = "data"
REGIONES_FILE = os.path.join(DATA_DIR, "regiones_coords.csv")
RUTAS_FILE = os.path.join(DATA_DIR, "rutas.csv")

def normalizar(txt):
    """Quita tildes, pasa a minúsculas y limpia para usar como ID interno."""
    return unidecode.unidecode(str(txt)).strip().lower()

def cargar_grafo_rutas():
    # Cargar datasets
    regiones_df = pd.read_csv(REGIONES_FILE, encoding="utf-8")
    rutas_df = pd.read_csv(RUTAS_FILE, encoding="utf-8")

    G = nx.Graph()

    # =============================
    # 1️⃣ Agregar nodos (25 regiones)
    # =============================
    for _, row in regiones_df.iterrows():
        original = row["region"]
        norm = normalizar(original)

        G.add_node(
            norm,
            nombre=original,     # nombre real con tildes
            lat=float(row["lat"]),
            lon=float(row["lon"])
        )

    # =============================
    # 2️⃣ Agregar edges (todas las rutas)
    # =============================
    for _, row in rutas_df.iterrows():
        origen_norm = normalizar(row["origen"])
        destino_norm = normalizar(row["destino"])

        # Validar que ambos nodos existan
        if origen_norm not in G.nodes:
            print(f"⚠️ Región NO ENCONTRADA en nodos: {row['origen']}")
            continue

        if destino_norm not in G.nodes:
            print(f"⚠️ Región NO ENCONTRADA en nodos: {row['destino']}")
            continue

        G.add_edge(
            origen_norm,
            destino_norm,
            distancia=float(row["distancia_km"]),
            tiempo=float(row["tiempo_min"]),
            costo=float(row["costo_soles"])
        )

    return G
