import streamlit as st
import pandas as pd
import math

def render_mapa(supabase):
    st.subheader("🗺️ Monitoreo Táctico y Geocerca de 1 km (Vehículos Robados)")
    st.write("Radar Táctico Activo: Control de posición en tiempo real para simulación y terreno.")

    # Usamos la barra lateral para un control deslizante ultra fluido de la posición móvil
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🕹️ Panel Táctico GPS Móvil")
    
    # Sliders de precisión para mover tu posición exacta en vivo en el mapa
    lat_centro = st.sidebar.slider("Latitud Móvil (GPS)", min_value=-32.7800, max_value=-32.7100, value=-32.7485, step=0.0005)
    lon_centro = st.sidebar.slider("Longitud Móvil (GPS)", min_value=-70.7600, max_value=-70.6900, value=-70.7265, step=0.0005)

    col_m1, col_m2 = st.columns(2)
    with col_m1:
        st.markdown(f"### 📍 Tu Posición Actual en Ruta")
        st.success(f"Lat: **{lat_centro:.4f}** | Lon: **{lon_centro:.4f}**")
    
    with col_m2:
        st.markdown("### 🚨 Estado de la Geocerca")
        st.info("Radio de Alerta Activo: **1.0 Kilómetro** alrededor de tu posición.")

    try:
        res_robados = supabase.table("vehiculos_registrados").select("*").eq("en_lista_negra", True).execute()
        
        datos_alerta = []
        
        if res_robados.data:
            st.warning(f"⚠️ Se detectaron {len(res_robados.data)} vehículos con encargo por ROBO en la base de datos central.")
            
            for veh in res_robados.data:
                pat = veh.get('patente')
                prop = veh.get('propietario')
                
                # Posición simulada del vehículo robado en la ruta
                lat_obj = -32.7510 
                lon_obj = -70.7210
                
                # Fórmula de Haversine para la distancia exacta en kilómetros
                dlat = math.radians(lat_obj - lat_centro)
                dlon = math.radians(lon_obj - lon_centro)
                a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat_centro)) * math.cos(math.radians(lat_obj)) * math.sin(dlon / 2) ** 2
                c = 2 * math.asin(math.sqrt(a))
                distancia_km = 6371 * c
                
                datos_alerta.append({
                    "Patente": pat,
                    "Propietario": prop,
                    "Distancia (km)": round(distancia_km, 2),
                    "lat": lat_obj,
                    "lon": lon_obj
                })
                
                if distancia_km <= 1.0:
                    st.error(f"🚨 **¡ALERTA ROJA CRÍTICA!** El vehículo robado patente **{pat}** (Titular: {prop}) se encuentra a solo **{distancia_km*1000:.0f} metros** de tu posición (¡Dentro de la geocerca de 1 km!).")
                else:
                    st.success(f"🟢 El vehículo robado patente **{pat}** está a {distancia_km:.2f} km (Fuera del radio inmediato de 1 km).")
        else:
            st.info("ℹ️ No hay vehículos con encargo por robo en la Lista Negra. Ve a la Pestaña 2 y marca una patente como robada para ver el objetivo en el radar.")

        # Construir el mapa uniendo tu posición y los objetivos
        df_base_mapa = pd.DataFrame(datos_alerta) if res_robados.data else pd.DataFrame(columns=["Patente", "Propietario", "Distancia (km)", "lat", "lon"])
        
        df_mapa_total = pd.concat([
            df_base_mapa, 
            pd.DataFrame([{"Patente": "📍 TÚ (Unidad Móvil)", "Propietario": "En Desplazamiento", "Distancia (km)": 0.0, "lat": lat_centro, "lon": lon_centro}])
        ], ignore_index=True)

        st.markdown("### 📍 Mapa Táctico en Vivo (Tu Ubicación vs Objetivos)")
        st.map(df_mapa_total, latitude="lat", longitude="lon", zoom=14, use_container_width=True)

    except Exception as err_geo:
        st.error(f"Error al calcular la geocerca en el mapa: {err_geo}")