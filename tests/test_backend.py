"""
Script de prueba para el backend API
Ejecuta este script después de iniciar el servidor con: python backend/run_server.py
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Prueba el endpoint de health check"""
    print("🔍 Probando /health...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()

def test_regiones():
    """Prueba obtener todas las regiones"""
    print("🔍 Probando /regiones...")
    response = requests.get(f"{BASE_URL}/regiones")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        regiones = response.json()
        print(f"Total de regiones: {len(regiones)}")
        print(f"Primeras 3 regiones: {json.dumps(regiones[:3], indent=2)}")
    else:
        print(f"Error: {response.text}")
    print()

def test_coordenadas():
    """Prueba obtener coordenadas de una región específica"""
    print("🔍 Probando /coordenadas/Lima...")
    response = requests.get(f"{BASE_URL}/coordenadas/Lima")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()

def test_ruta_grafo():
    """Prueba calcular ruta usando el grafo"""
    print("🔍 Probando /ruta-grafo...")
    data = {
        "origen": "Lima",
        "destino": "Cusco"
    }
    response = requests.post(f"{BASE_URL}/ruta-grafo", json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()

def test_grafo_info():
    """Prueba obtener información del grafo"""
    print("🔍 Probando /grafo/info...")
    response = requests.get(f"{BASE_URL}/grafo/info")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()

def test_ruta_api():
    """Prueba calcular ruta usando OpenRouteService (requiere API key)"""
    print("🔍 Probando /ruta (OpenRouteService)...")
    data = {
        "lat_origen": -12.04318,
        "lon_origen": -77.02824,
        "lat_destino": -9.19,
        "lon_destino": -75.0152
    }
    response = requests.post(f"{BASE_URL}/ruta", json=data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    else:
        print(f"Error: {response.text}")
    print()

if __name__ == "__main__":
    print("=" * 50)
    print("🧪 PRUEBAS DEL BACKEND API")
    print("=" * 50)
    print()
    
    try:
        # Verificar que el servidor esté corriendo
        response = requests.get(f"{BASE_URL}/")
        print("✅ Servidor conectado")
        print()
    except requests.exceptions.ConnectionError:
        print("❌ Error: No se puede conectar al servidor")
        print("   Asegúrate de que el servidor esté corriendo:")
        print("   python backend/run_server.py")
        exit(1)
    
    # Ejecutar pruebas
    test_health()
    test_regiones()
    test_coordenadas()
    test_grafo_info()
    test_ruta_grafo()
    test_ruta_api()
    
    print("=" * 50)
    print("✅ Pruebas completadas")
    print("=" * 50)

