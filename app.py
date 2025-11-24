# ============================================================
# app.py – VERSIÓN FINAL (UN SOLO MAPA, SIN PARPADEO — COMPATIBLE)
# ============================================================

import streamlit as st
import folium
from streamlit_folium import st_folium
import requests

from grafo.cargar_grafo_rutas import cargar_grafo_rutas
from grafo.k_rutas import rutas_alternativas, ruta_a_coords
from grafo.api_rutas import trazar_ruta_real

import utils.transport
import utils.session
# ------------------------------------------------------------
# CONFIGURACIÓN GENERAL
# ------------------------------------------------------------
st.set_page_config(page_title="Rutas Inteligentes Perú", layout="wide")
st.title("🌐 Generador Inteligente de Rutas")

ORS_KEY = "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6IjU0ZDg1ZGE3OWVjMTQyN2VhMmUyYWJmNmU4ZjcxYzI2IiwiaCI6Im11cm11cjY0In0="
CLIMA_KEY = "804ffbfb07e243a0b0353719251511"


# ------------------------------------------------------------
# FUNCIÓN DE CLIMA
# ------------------------------------------------------------
def obtener_clima(lat, lon, api_key):
    try:
        url = f"http://api.weatherapi.com/v1/current.json?key={api_key}&q={lat},{lon}&lang=es"
        r = requests.get(url)

        if r.status_code == 200:
            d = r.json()
            return {
                "temperatura": d["current"]["temp_c"],
                "descripcion": d["current"]["condition"]["text"],
                "icono": "https:" + d["current"]["condition"]["icon"]
            }

        return {"error": "Clima no disponible"}

    except:
        return {"error": "Clima no disponible"}


# ------------------------------------------------------------
# CARGAR GRAFO UNA VEZ
# ------------------------------------------------------------
if "grafo" not in st.session_state:
    st.session_state["grafo"] = cargar_grafo_rutas()

G = st.session_state["grafo"]


# ------------------------------------------------------------
# SIDEBAR
# ------------------------------------------------------------
st.sidebar.header("📍 Parámetros de ruta")
regiones = sorted(G.nodes)

origen = st.sidebar.selectbox("Origen", regiones)
destino = st.sidebar.selectbox("Destino", regiones)


# ============================================================
# MAPA BASE — PERMANENTE
# ============================================================
if "mapa_base" not in st.session_state:
    st.session_state["mapa_base"] = folium.Map(location=[-9.19, -75.015], zoom_start=6)

mapa_base = st.session_state["mapa_base"]


# ============================================================
# GENERAR RUTAS
# ============================================================
if "rutas" not in st.session_state or st.sidebar.button("🔄 Regenerar rutas"):
    st.session_state["rutas"] = rutas_alternativas(G, origen, destino, k=3)
    st.session_state["ruta_activa"] = None
    st.session_state["api_trazada"] = False

rutas = st.session_state["rutas"]


# ============================================================
# SELECCIÓN DE RUTA
# ============================================================
st.subheader("🔀 Selección de ruta")
st.info(f"Rutas disponibles: {len(rutas)}")

c1, c2, c3 = st.columns(3)

if c1.button("Ruta 1"):
    st.session_state["ruta_activa"] = 0
    st.session_state["api_trazada"] = False

if c2.button("Ruta 2"):
    st.session_state["ruta_activa"] = 1
    st.session_state["api_trazada"] = False

if c3.button("Ruta 3"):
    st.session_state["ruta_activa"] = 2
    st.session_state["api_trazada"] = False

ruta_idx = st.session_state["ruta_activa"]

if ruta_idx is None:
    st_folium(mapa_base, width=1200, height=650, key="mapa_unico")
    st.stop()

if ruta_idx >= len(rutas):
    st.warning(f"La Ruta {ruta_idx+1} no existe.")
    st.stop()

ruta_sel = rutas[ruta_idx]
coords = ruta_a_coords(G, ruta_sel["ruta"])
st.session_state["coords_seleccionada"] = coords


# ============================================================
# MOSTRAR GRAFO SOLO SI LA API NO SE HA TRAZADO
# ============================================================
if not st.session_state["api_trazada"]:
    mapa_base = folium.Map(location=[coords[0][0], coords[0][1]], zoom_start=6)
    folium.PolyLine(coords, color="blue", weight=6).add_to(mapa_base)
    folium.Marker(coords[0], icon=folium.Icon(color="green")).add_to(mapa_base)
    folium.Marker(coords[-1], icon=folium.Icon(color="red")).add_to(mapa_base)
    st.session_state["mapa_base"] = mapa_base


# ============================================================
# ESTADÍSTICAS
# ============================================================
st.subheader("📊 Estadísticas de la Ruta")
cA, cB, cC = st.columns(3)
cA.metric("Distancia (km)", ruta_sel["distancia_km"])
cB.metric("Tiempo (min)", ruta_sel["tiempo_min"])
cC.metric("Costo (S/.)", ruta_sel["costo_soles"])


# ============================================================
# CLIMA
# ============================================================
st.subheader("🌦️ Clima actual")

lat_o, lon_o = coords[0]
lat_d, lon_d = coords[-1]

clima_o = obtener_clima(lat_o, lon_o, CLIMA_KEY)
clima_d = obtener_clima(lat_d, lon_d, CLIMA_KEY)

colO, colD = st.columns(2)

with colO:
    st.markdown(f"### 🟢 Origen: {origen}")
    if "error" in clima_o:
        st.write("Clima no disponible")
    else:
        st.image(clima_o["icono"], width=64)
        st.write(f"{clima_o['descripcion']} — {clima_o['temperatura']}°C")

with colD:
    st.markdown(f"### 🔴 Destino: {destino}")
    if "error" in clima_d:
        st.write("Clima no disponible")
    else:
        st.image(clima_d["icono"], width=64)
        st.write(f"{clima_d['descripcion']} — {clima_d['temperatura']}°C")


# ============================================================
# TRAZAR RUTA REAL (API)
# ============================================================
st.subheader("🚗 Trazar ruta real con OpenRouteService")

if st.button("Trazar ruta real (API)"):
    try:
        stats_api, coords_api = trazar_ruta_real(ORS_KEY, coords)

        mapa_api = folium.Map(location=[coords_api[0][0], coords_api[0][1]], zoom_start=7)
        folium.PolyLine(coords_api, color="purple", weight=7).add_to(mapa_api)

        st.session_state["mapa_base"] = mapa_api
        st.session_state["api_trazada"] = True

        st.success("Ruta real trazada exitosamente ✔")

    except Exception as e:
        st.error(f"Error al trazar ruta real: {e}")


# ============================================================
# RENDER FINAL — SIN PARPADEO (VERSIÓN COMPATIBLE)
# ============================================================
st_folium(
    st.session_state["mapa_base"],
    width=1200,
    height=650,
    key="mapa_unico"
)
