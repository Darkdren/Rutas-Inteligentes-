import os, sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import networkx as nx
import pandas as pd
from database.connection_template import obtener_conexion


def construir_grafo_sql():
    conn = obtener_conexion()
    df = pd.read_sql("SELECT region, lat, lon, longitud_km, tiempo_estimado_h FROM rutas_dataset;", conn)
    print("✅ Datos cargados desde PostgreSQL:", len(df), "registros")

    conn.close()

    G = nx.Graph()
    for _, row in df.iterrows():
        G.add_node(row['region'], lat=row['lat'], lon=row['lon'])

    regiones = df['region'].unique().tolist()
    for i in range(len(regiones) - 1):
        origen = regiones[i]
        destino = regiones[i + 1]
        sub_df = df[(df['region'] == origen) | (df['region'] == destino)]
        if not sub_df['tiempo_estimado_h'].isnull().all():
            peso = sub_df['tiempo_estimado_h'].mean()
        elif not sub_df['longitud_km'].isnull().all():
            peso = sub_df['longitud_km'].mean()
        else:
            peso = 1
        G.add_edge(origen, destino, weight=peso)
    return G

def ruta_mas_corta_sql(origen, destino):
    """Calcula la ruta más corta usando Dijkstra."""
    G = construir_grafo_sql()
    try:
        path = nx.shortest_path(G, origen, destino, weight='weight')
        costo = nx.shortest_path_length(G, origen, destino, weight='weight')
        return path, costo
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return None, None
