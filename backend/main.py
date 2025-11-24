"""
Backend API principal usando FastAPI
Proporciona endpoints REST para la aplicación de rutas
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import sys
import os

# Agregar el directorio raíz al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.api_routes import trazar_ruta_api
from backend.grafo_sql import construir_grafo_sql, ruta_mas_corta_sql
from database.connection_template import obtener_conexion
import pandas as pd

# =======================================================
# CONFIGURACIÓN DE FASTAPI
# =======================================================
app = FastAPI(
    title="API de Rutas del Perú",
    description="API REST para cálculo de rutas y navegación",
    version="1.0.0"
)

# Configurar CORS para permitir requests desde Streamlit
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar dominios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =======================================================
# MODELOS PYDANTIC
# =======================================================
class Coordenada(BaseModel):
    lat: float
    lon: float

class Region(BaseModel):
    region: str
    lat: float
    lon: float

class RutaRequest(BaseModel):
    lat_origen: float
    lon_origen: float
    lat_destino: float
    lon_destino: float
    api_key: Optional[str] = None

class RutaResponse(BaseModel):
    distancia_km: float
    duracion_minutos: float
    coordenadas_ruta: List[List[float]]  # [[lon, lat], ...]
    mensaje: str

class RutaGrafoRequest(BaseModel):
    origen: str
    destino: str

class RutaGrafoResponse(BaseModel):
    ruta: List[str]
    costo: float
    mensaje: str

# =======================================================
# ENDPOINTS
# =======================================================

@app.get("/")
async def root():
    """Endpoint raíz - información de la API"""
    return {
        "mensaje": "API de Rutas del Perú",
        "version": "1.0.0",
        "endpoints": {
            "/health": "Estado de la API",
            "/regiones": "Lista todas las regiones disponibles",
            "/ruta": "Calcula ruta entre dos coordenadas",
            "/ruta-grafo": "Calcula ruta más corta usando grafo",
            "/coordenadas/{region}": "Obtiene coordenadas de una región"
        }
    }

@app.get("/health")
async def health_check():
    """Verifica el estado de la API y la conexión a la base de datos"""
    try:
        conn = obtener_conexion()
        conn.close()
        return {
            "status": "healthy",
            "database": "connected",
            "message": "API y base de datos funcionando correctamente"
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Error de conexión: {str(e)}")

@app.get("/regiones", response_model=List[Region])
async def obtener_regiones():
    """Obtiene todas las regiones disponibles con sus coordenadas"""
    try:
        conn = obtener_conexion()
        
        # Intentar usar coordenadas ajustadas primero
        try:
            df = pd.read_sql(
                "SELECT region, lat_ajustada AS lat, lon_ajustada AS lon FROM rutas_dataset_ajustada;",
                conn
            )
        except:
            # Si no existe, usar coordenadas corregidas
            try:
                df = pd.read_sql(
                    "SELECT region, lat, lon FROM rutas_dataset_corregido;",
                    conn
                )
            except:
                # Último recurso: tabla original
                df = pd.read_sql(
                    "SELECT region, lat, lon FROM rutas_dataset;",
                    conn
                )
        
        conn.close()
        
        regiones = [
            Region(region=row["region"], lat=row["lat"], lon=row["lon"])
            for _, row in df.iterrows()
        ]
        
        return regiones
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener regiones: {str(e)}")

@app.get("/coordenadas/{region}")
async def obtener_coordenadas_region(region: str):
    """Obtiene las coordenadas de una región específica"""
    conn = None
    cursor = None
    try:
        conn = obtener_conexion()
        cursor = conn.cursor()
        
        # Intentar usar coordenadas ajustadas primero
        try:
            cursor.execute(
                "SELECT region, lat_ajustada AS lat, lon_ajustada AS lon FROM rutas_dataset_ajustada WHERE region = %s;",
                (region,)
            )
            row = cursor.fetchone()
            if row:
                return {
                    "region": row[0],
                    "lat": float(row[1]),
                    "lon": float(row[2])
                }
        except:
            pass
        
        # Intentar coordenadas corregidas
        try:
            cursor.execute(
                "SELECT region, lat, lon FROM rutas_dataset_corregido WHERE region = %s;",
                (region,)
            )
            row = cursor.fetchone()
            if row:
                return {
                    "region": row[0],
                    "lat": float(row[1]),
                    "lon": float(row[2])
                }
        except:
            pass
        
        # Último recurso: tabla original
        cursor.execute(
            "SELECT region, lat, lon FROM rutas_dataset WHERE region = %s;",
            (region,)
        )
        row = cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail=f"Región '{region}' no encontrada")
        
        return {
            "region": row[0],
            "lat": float(row[1]),
            "lon": float(row[2])
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener coordenadas: {str(e)}")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

@app.post("/ruta", response_model=RutaResponse)
async def calcular_ruta(request: RutaRequest):
    """
    Calcula una ruta real entre dos coordenadas usando OpenRouteService
    
    Requiere una API key válida de OpenRouteService
    """
    try:
        # API key por defecto (puede ser sobrescrita en el request)
        api_key = request.api_key or "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6IjU0ZDg1ZGE3OWVjMTQyN2VhMmUyYWJmNmU4ZjcxYzI2IiwiaCI6Im11cm11cjY0In0="
        
        mapa, distancia, duracion = trazar_ruta_api(
            request.lat_origen,
            request.lon_origen,
            request.lat_destino,
            request.lon_destino,
            api_key
        )
        
        # Extraer coordenadas de la ruta del mapa (simplificado)
        # En una implementación completa, se extraerían del GeoJSON
        coordenadas_ruta = [
            [request.lon_origen, request.lat_origen],
            [request.lon_destino, request.lat_destino]
        ]
        
        return RutaResponse(
            distancia_km=distancia,
            duracion_minutos=duracion,
            coordenadas_ruta=coordenadas_ruta,
            mensaje="Ruta calculada exitosamente"
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/ruta-grafo", response_model=RutaGrafoResponse)
async def calcular_ruta_grafo(request: RutaGrafoRequest):
    """
    Calcula la ruta más corta entre dos regiones usando el grafo
    """
    try:
        ruta, costo = ruta_mas_corta_sql(request.origen, request.destino)
        
        if ruta is None:
            raise HTTPException(
                status_code=404,
                detail=f"No se encontró una ruta entre '{request.origen}' y '{request.destino}'"
            )
        
        return RutaGrafoResponse(
            ruta=ruta,
            costo=float(costo),
            mensaje=f"Ruta encontrada con costo total: {costo:.2f}"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al calcular ruta: {str(e)}")

@app.get("/grafo/info")
async def info_grafo():
    """Obtiene información sobre el grafo construido"""
    try:
        G = construir_grafo_sql()
        return {
            "nodos": G.number_of_nodes(),
            "aristas": G.number_of_edges(),
            "regiones": list(G.nodes()),
            "mensaje": "Grafo construido exitosamente"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al construir grafo: {str(e)}")

# =======================================================
# EJECUCIÓN
# =======================================================
if __name__ == "__main__":
    import uvicorn
import utils.transport
import utils.session
    uvicorn.run(app, host="0.0.0.0", port=8000)

