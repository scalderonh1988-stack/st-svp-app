import streamlit as st

def render_padron(supabase):
    st.subheader("🚨 Gestión del Padrón Vehicular y Lista Negra")
    
    patente_consulta = st.text_input("Ingrese Patente a Fiscalizar / Registrar:", value="ABCD12", key="pat_lista")

    col_b1, col_b2 = st.columns(2)

    with col_b1:
        if st.button("🔍 Consultar Padrón y Estado"):
            try:
                resultado = supabase.table("vehiculos_registrados").select("*").eq("patente", patente_consulta.upper()).execute()
                
                if resultado.data:
                    vehiculo = resultado.data[0]
                    st.write(f"**Propietario:** {vehiculo.get('propietario')}")
                    st.write(f"**Correo Electrónico:** {vehiculo.get('email')}")
                    st.write(f"**Teléfono WhatsApp:** {vehiculo.get('telefono')}")
                    st.write(f"**Revisión Técnica:** {'Al día ✅' if vehiculo.get('revision_tecnica') else 'Vencida ❌'}")
                    st.write(f"**SOAP:** {'Al día ✅' if vehiculo.get('soap') else 'Vencido ❌'}")
                    
                    if vehiculo.get('en_lista_negra'):
                        st.error(f"🚨 **¡ALERTA ROJA ACTIVA!** El vehículo {patente_consulta.upper()} posee encargo por ROBO.")
                    else:
                        st.success(f"🟢 Vehículo {patente_consulta.upper()} sin encargo vigente.")
                else:
                    st.warning(f"La patente {patente_consulta.upper()} no existe en el padrón central.")
            except Exception as err:
                st.error(f"Error en la consulta: {err}")

    with col_b2:
        st.markdown("### 📝 Registrar o Actualizar Padrón")
        nuevo_propietario = st.text_input("Nombre del Propietario", value="Juan Pérez")
        nuevo_correo = st.text_input("Correo del Titular", value="juan.perez@gmail.com")
        nuevo_tel = st.text_input("Teléfono WhatsApp", value="+56987654321")
        marcar_robo = st.checkbox("Marcar vehículo como ROBADO / Objeto de Interés")
        
        if st.button("Guardar en Padrón Central de Supabase"):
            try:
                datos_actualizacion = {
                    "patente": patente_consulta.upper(),
                    "propietario": nuevo_propietario,
                    "email": nuevo_correo,
                    "telefono": nuevo_tel,
                    "en_lista_negra": marcar_robo,
                    "revision_tecnica": True,
                    "soap": True
                }
                supabase.table("vehiculos_registrados").upsert(datos_actualizacion, on_conflict="patente").execute()
                st.success(f"✅ ¡Padrón de la patente {patente_consulta.upper()} actualizado con éxito!")
            except Exception as ex_up:
                st.error(f"Error al actualizar padrón: {ex_up}")