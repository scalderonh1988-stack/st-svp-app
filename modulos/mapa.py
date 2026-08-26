import streamlit as st
import pandas as pd
import math
import streamlit.components.v1 as components

def render_mapa(supabase):
    st.subheader("🗺️ Monitoreo Táctico y Geocerca de 1 km (Vehículos Robados)")
    st.write("Radar Táctico en Vivo: Geolocalización automática de la unidad móvil en terreno.")

    # Componente HTML para capturar la ubicación real del celular
    geo_script = """
    <div style="padding: 10px; background-color: #f8f9fa; border-radius: 8px; border: 1px solid #dcdcdc; text-align: center;">
        <p id="geo-info" style="font-size: 14px; font-weight: bold; color: #333; margin-bottom: 8px;">📡 Presiona para sincronizar el GPS de tu celular:</p>
        <button onclick="fetchLocation()" style="background-color: #28a745; color: white; border: none; padding: 10px 20px; border-radius: 5px; font-weight: bold; cursor: pointer;">📍 Detectar Mi Ubicación Actual</button>
    </div>

    <script>
    function fetchLocation() {
        const info = document.getElementById("geo-info");
        if (!navigator.geolocation) {
            info.innerHTML = "❌ Tu navegador no soporta geolocalización.";
            return;
        }
        info.innerHTML = "🛰️ Conectando con los satélites GPS...";
        navigator.geolocation.getCurrentPosition((pos) => {
            const lat = pos.coords.latitude;
            const lon = pos.coords.longitude;
            info.innerHTML = "✅ ¡Ubicación detectada! Lat: " + lat.toFixed(4) + ", Lon: " + lon.toFixed(4);
            
            // Redirigir pasando las coordenadas por parámetros URL
            const cleanUrl = window.parent.location.href.split('?')[0];
            window.parent.location.href = cleanUrl + "?lat=" + lat + "&lon=" + lon;
        }, (err) => {
            info.innerHTML = "⚠️ Permiso denegado o GPS desactivado.";
        }, { enableHighAccuracy: true });
    }
    </script>
    """
    components.html(geo_script, height=110)

    # Lectura directa y segura de query_params en Streamlit
    query_params = st.query_params
    
    # Extraer lat y lon de la URL de forma robusta
    try:
        lat_url = query_params.get("lat")
        lon_url = query_params.get("lon")
        
        lat_default = float(lat_url) if lat_url else -32.7485
        lon_default = float(lon_url) if lon_url else -70.7265
    except Exception:
        lat_default, lon_default = -32.7485, -70.7265

    col_m1, col_m2 = st.columns(2)
    with col_m1:
        st.markdown(f"### 📍 Tu Posición Actual en Ruta")
        # Permitir ajuste o visualizar el valor exacto capturado
        lat_centro = st.number_input("Latitud Activa", value=lat_default, format="%.4f")
        lon_centro = st.number_input("Longitud Activa", value=lon_default, format="%.4f")
    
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

        # Construir el mapa uniendo tu posición GPS real y los objetivos
        df_base_mapa = pd.DataFrame(datos_alerta) if res_robados.data else pd.DataFrame(columns=["Patente", "Propietario", "Distancia (km)", "lat", "lon"])
        
        df_mapa_total = pd.concat([
            df_base_mapa, 
            pd.DataFrame([{
                "Patente": "📍 TÚ (GPS Real)", 
                "Propietario": "Dispositivo en Terreno", 
                "Distancia (km)": 0.0, 
                "lat": lat_centro, 
                "lon": lon_centro
            }])
        ], ignore_index=True)

        st.markdown("### 📍 Mapa Táctico en Vivo (Tu Ubicación vs Objetivos)")
        st.map(df_mapa_total, latitude="lat", longitude="lon", zoom=14, use_container_width=True)

    except Exception as err_geo:
        st.error(f"Error al calcular la geocerca en el mapa: {err_geo}")