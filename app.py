import streamlit as st
from supabase import create_client

# Importar los módulos independientes
from modulos.velocidad import render_velocidad
from modulos.padron import render_padron
from modulos.gerencial import render_gerencial
from modulos.mapa import render_mapa

# Configuración de la página
st.set_page_config(page_title="ST-SVP Telemetría", page_icon="🚗", layout="wide")

st.title("🚗 ST-SVP: Sistema de Telemetría Vial (MVP)")
st.write("Módulo integral: Control de Velocidad, Padrón, Notificaciones, Mapa y Geocerca de 1 km para Vehículos Robados.")

try:
    # Cargar credenciales desde secrets.toml
    SUPABASE_URL = st.secrets["supabase_url"]
    SUPABASE_KEY = st.secrets["supabase_key"]

    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    st.sidebar.success("Estado: Conectado a Supabase")

    # Pestañas para organizar los módulos de la plataforma
    tab1, tab2, tab3, tab4 = st.tabs([
        "🚀 Simulación de Velocidad", 
        "🚨 Padrón y Lista Negra", 
        "📊 Panel Gerencial",
        "🗺️ Mapa y Geocerca (1 km)"
    ])

    # Renderizar cada módulo en su pestaña correspondiente
    with tab1:
        render_velocidad(supabase)

    with tab2:
        render_padron(supabase)

    with tab3:
        render_gerencial(supabase)

    with tab4:
        render_mapa(supabase)

except Exception as e:
    st.error(f"Ocurrió un error general en la aplicación: {e}")