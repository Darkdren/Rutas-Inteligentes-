# Backend API - Rutas del Perú

API REST construida con FastAPI para el cálculo de rutas y navegación.

## 🚀 Inicio Rápido

### Instalación

```bash
pip install -r requirements.txt
```

### Ejecutar el servidor

```bash
# Opción 1: Usando el script
python backend/run_server.py

# Opción 2: Usando uvicorn directamente
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

El servidor estará disponible en: `http://localhost:8000`

## 📚 Documentación

Una vez que el servidor esté corriendo, puedes acceder a:

- **Documentación interactiva (Swagger)**: `http://localhost:8000/docs`
- **Documentación alternativa (ReDoc)**: `http://localhost:8000/redoc`

## 🔌 Endpoints Disponibles

### `GET /`
Información general de la API

### `GET /health`
Verifica el estado de la API y la conexión a la base de datos

### `GET /regiones`
Obtiene todas las regiones disponibles con sus coordenadas

**Respuesta:**
```json
[
  {
    "region": "Lima",
    "lat": -12.04318,
    "lon": -77.02824
  }
]
```

### `GET /coordenadas/{region}`
Obtiene las coordenadas de una región específica

**Ejemplo:** `GET /coordenadas/Lima`

### `POST /ruta`
Calcula una ruta real entre dos coordenadas usando OpenRouteService

**Body:**
```json
{
  "lat_origen": -12.04318,
  "lon_origen": -77.02824,
  "lat_destino": -9.19,
  "lon_destino": -75.0152,
  "api_key": "opcional"
}
```

**Respuesta:**
```json
{
  "distancia_km": 450.5,
  "duracion_minutos": 320.2,
  "coordenadas_ruta": [[-77.02824, -12.04318], [-75.0152, -9.19]],
  "mensaje": "Ruta calculada exitosamente"
}
```

### `POST /ruta-grafo`
Calcula la ruta más corta entre dos regiones usando el grafo

**Body:**
```json
{
  "origen": "Lima",
  "destino": "Cusco"
}
```

**Respuesta:**
```json
{
  "ruta": ["Lima", "Arequipa", "Cusco"],
  "costo": 12.5,
  "mensaje": "Ruta encontrada con costo total: 12.50"
}
```

### `GET /grafo/info`
Obtiene información sobre el grafo construido

## 🔧 Configuración

Asegúrate de tener configurada la base de datos en `database/db_config.py`:

```python
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "rutas",
    "user": "postgres",
    "password": "tu_password"
}
```

## 📝 Notas

- La API usa CORS para permitir requests desde cualquier origen (ajusta en producción)
- El endpoint `/ruta` requiere una API key válida de OpenRouteService
- El endpoint `/ruta-grafo` usa el algoritmo de Dijkstra para encontrar la ruta más corta

