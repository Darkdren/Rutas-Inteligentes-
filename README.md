# Proyecto Rutas

Aplicación en **Streamlit** que muestra rutas seguras del Perú conectadas a una base de datos **PostgreSQL**.

---

## 🚀 Instalación

1. Crea la base de datos:
   ```sql
   CREATE DATABASE rutas;
Ejecuta el esquema:

bash
Copiar código
psql -U postgres -d rutas -f database/schema_postgres.sql
(Próximamente) Carga los datos:

bash
Copiar código
psql -U postgres -d rutas -f database/insert_data.sql
Configura tus credenciales en database/db_config.py.

Instala dependencias:

bash
Copiar código
pip install -r requirements.txt
Ejecuta:

bash
Copiar código
start.bat
⚙️ Estructura
app.py: Interfaz Streamlit.

backend/grafo_sql.py: Construcción de grafo y cálculo de rutas.

database/: Conexión y scripts SQL.

data/: Archivos de datos base.

💡 Notas
Asegúrate de tener PostgreSQL en ejecución.

Las rutas y coordenadas se obtienen de la tabla rutas_dataset.

Si deseas agregar más rutas, usa:

sql
Copiar código
INSERT INTO rutas_dataset (region, lat, lon, longitud_km, tiempo_estimado_h)
VALUES ('Nueva Región', -12.04318, -77.02824, 25.4, 1.2);