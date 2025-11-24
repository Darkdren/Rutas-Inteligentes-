import pandas as pd
from sqlalchemy import text
from database.connection_template import obtener_conexion

CSV_PATH = "data/rutas.csv"

def sync_rutas():
    df = pd.read_csv(CSV_PATH)

    engine = obtener_conexion()

    with engine.begin() as conn:
        # Vaciar tabla
        conn.execute(text("DELETE FROM rutas_grafo;"))

        # Insertar registros
        for _, row in df.iterrows():
            conn.execute(
                text("""
                    INSERT INTO rutas_grafo (origen, destino, distancia_km, tiempo_min, costo_soles)
                    VALUES (:origen, :destino, :distancia, :tiempo, :costo);
                """),
                {
                    "origen": row["origen"],
                    "destino": row["destino"],
                    "distancia": row["distancia_km"],
                    "tiempo": row["tiempo_min"],
                    "costo": row["costo_soles"]
                }
            )

    print("✔️ Datos sincronizados correctamente con PostgreSQL usando SQLAlchemy.")

if __name__ == "__main__":
    sync_rutas()
