import streamlit as st
import datetime
import time

def render_velocidad(supabase):
    st.subheader("⏱️ Control Inteligente de Velocidad con Geolocalización")
    st.write("• Excesos moderados: Requieren permanencia continua (margen de adelantamiento).\n• Excesos > 30 km/h: Infracción gravísima inmediata con coordenadas GPS.")

    col1, col2 = st.columns(2)

    with col1:
        patente_simulada = st.text_input("Patente del Vehículo en Prueba", value="ABCD12", key="pat_vel")
        
        vehiculo_encontrado = None
        try:
            res_padron = supabase.table("vehiculos_registrados").select("*").eq("patente", patente_simulada.upper()).execute()
            if res_padron.data:
                vehiculo_encontrado = res_padron.data[0]
                st.success(f"📋 Padrón Encontrado: Titular **{vehiculo_encontrado.get('propietario', 'Sin registrar')}**")
            else:
                st.warning("⚠️ Patente no encontrada en el padrón central. Se usará un perfil temporal.")
        except Exception:
            st.info("Ingresa una patente registrada para ver el cruce automático.")

        tipo_zona = st.selectbox(
            "Seleccione el tipo de Zona / Ruta:",
            ["Zona Urbana - Av. Yungay (Límite: 50 km/h)", "Ruta Interurbana Ch-60 (Límite: 100 km/h)", "Autopista Los Libertadores (Límite: 120 km/h)"]
        )
        
        if "50" in tipo_zona:
            limite_legal = 50.0
            ubicacion_detectada = "Av. Yungay #1240, San Felipe"
            lat_gps, lon_gps = -32.7485, -70.7265
        elif "100" in tipo_zona:
            limite_legal = 100.0
            ubicacion_detectada = "Ruta CH-60 Km 45, Putaendo - San Felipe"
            lat_gps, lon_gps = -32.7312, -70.7104
        else:
            limite_legal = 120.0
            ubicacion_detectada = "Autopista Los Libertadores Km 78, Llay Llay"
            lat_gps, lon_gps = -32.8361, -70.7189

    with col2:
        velocidad_actual = st.slider("Velocidad Registrada del GPS (km/h)", min_value=20.0, max_value=180.0, value=73.0, step=1.0)
        tiempo_sostenido_requerido = st.slider("Umbral de Permanencia Continua (Segundos)", min_value=10, max_value=120, value=60, step=5)
        
        email_conductor = vehiculo_encontrado.get('email', 'propietario@correo.cl') if vehiculo_encontrado else "conductor.prueba@gmail.com"
        telefono_whatsapp = vehiculo_encontrado.get('telefono', '+56900000000') if vehiculo_encontrado else "+56912345678"
        
        st.text_input("Correo Obtenido del Padrón", value=email_conductor, disabled=True)
        st.text_input("WhatsApp Obtenido del Padrón", value=telefono_whatsapp, disabled=True)

    st.write("---")

    diferencia_velocidad = velocidad_actual - limite_legal

    if diferencia_velocidad > 30.0:
        st.error(f"🚨 **¡INFRACCIÓN GRAVÍSIMA / TEMERARIA DETECTADA!** Vehículo {patente_simulada.upper()} a {velocidad_actual} km/h en {ubicacion_detectada}.")

        if st.button("Registrar Infracción con Coordenadas GPS"):
            try:
                timestamp_actual = datetime.datetime.now().isoformat()
                datos_infraccion = {
                    "patente": patente_simulada.upper(),
                    "velocidad_registrada": velocidad_actual,
                    "limite_via": limite_legal,
                    "timestamp": timestamp_actual,
                    "conductor_id": email_conductor,
                    "lat": lat_gps,
                    "lon": lon_gps
                }
                supabase.table("eventos_infraccion").insert(datos_infraccion).execute()
                st.success("✅ Parte electrónico y coordenadas GPS registrados en Supabase.")
                st.info(f"📤 **Notificación JPL y WhatsApp:** Despachadas al titular en `{ubicacion_detectada}`.")
            except Exception as ex:
                st.error(f"Error al procesar: {ex}")

    elif diferencia_velocidad > 0.0:
        st.warning(f"⚠️ Vehículo {patente_simulada.upper()} a {velocidad_actual} km/h en {ubicacion_detectada}. Evaluando persistencia...")

        if st.button("Simular Trayecto Sostenido y Registrar con GPS"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for segundos_transcurridos in range(tiempo_sostenido_requerido + 1):
                porcentaje = int((segundos_transcurridos / tiempo_sostenido_requerido) * 100)
                progress_bar.progress(min(porcentaje, 100))
                status_text.text(f"Tiempo en exceso continuo: {segundos_transcurridos} de {tiempo_sostenido_requerido} segundos...")
                time.sleep(0.02)

            st.error(f"🚨 **INFRACCIÓN CONSOLIDADA** en `{ubicacion_detectada}` (+{diferencia_velocidad:.1f} km/h).")

            try:
                timestamp_actual = datetime.datetime.now().isoformat()
                datos_infraccion = {
                    "patente": patente_simulada.upper(),
                    "velocidad_registrada": velocidad_actual,
                    "limite_via": limite_legal,
                    "timestamp": timestamp_actual,
                    "conductor_id": email_conductor,
                    "lat": lat_gps,
                    "lon": lon_gps
                }
                supabase.table("eventos_infraccion").insert(datos_infraccion).execute()
                st.success("✅ ¡Infracción consolidada, geolocalizada y guardada en Supabase!")
                st.info(f"📤 **Notificación JPL y WhatsApp:** Alerta enviada formalmente al titular.")
            except Exception as ex:
                st.error(f"Error al registrar: {ex}")
    else:
        st.success(f"✅ **Tránsito Normal:** Vehículo respetando los límites en `{ubicacion_detectada}`.")

    st.divider()
    if st.button("Consultar Historial de Infracciones Registradas"):
        res_inf = supabase.table("eventos_infraccion").select("*").execute()
        if res_inf.data:
            st.dataframe(res_inf.data)
        else:
            st.info("Aún no hay infracciones guardadas.")