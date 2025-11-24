import networkx as nx

def ruta_a_coords(G, ruta):
    """Convierte una ruta de nodos → lista de (lat, lon)."""
    return [(G.nodes[n]["lat"], G.nodes[n]["lon"]) for n in ruta]


def calcular_metricas(G, ruta):
    """Suma métricas de una ruta."""
    distancia = sum(G[u][v]["distancia"] for u, v in zip(ruta, ruta[1:]))
    tiempo = sum(G[u][v]["tiempo"] for u, v in zip(ruta, ruta[1:]))
    costo = sum(G[u][v]["costo"] for u, v in zip(ruta, ruta[1:]))

    return {
        "ruta": ruta,
        "distancia_km": round(distancia, 2),
        "tiempo_min": round(tiempo, 2),
        "costo_soles": round(costo, 2)
    }


def rutas_alternativas(G, origen, destino, k=3):
    """
    Genera 3 rutas alternativas REALMENTE DISTINTAS.
    NO usa pesos (distancia/tiempo/costo), sino caminos diferentes.
    """
    rutas_finales = []
    G_temp = G.copy()

    for _ in range(k):
        try:
            # Ruta corta según distancia
            ruta = nx.shortest_path(G_temp, origen, destino, weight="distancia")

            rutas_finales.append(calcular_metricas(G_temp, ruta))

            # Identificar edge más largo y removerlo para evitar repetir ruta
            edges = [(u, v, G_temp[u][v]["distancia"]) for u, v in zip(ruta, ruta[1:])]
            edge_mayor = max(edges, key=lambda x: x[2])

            G_temp.remove_edge(edge_mayor[0], edge_mayor[1])

        except Exception:
            break

    return rutas_finales
