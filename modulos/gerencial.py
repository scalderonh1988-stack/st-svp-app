import streamlit as st
import pandas as pd

def render_gerencial(supabase):
    st.subheader("📊 Panel Gerencial y Auditoría de Notificaciones")
    st.write("Vista consolidada de partes emitidos e historial del sistema.")

    if st.button("🔄 Actualizar Métricas", key="btn_gerencial"):
        st.rerun()

    try:
        res_kpi = supabase.table("eventos_infraccion").select("*").execute()
        
        if res_kpi.data:
            df_kpis = pd.DataFrame(res_kpi.data)
            
            col_k1, col_k2, col_k3 = st.columns(3)
            col_k1.metric(label="🚨 Total Infracciones Emitidas", value=len(df_kpis))
            col_k2.metric(label="🚗 Velocidad Promedio Registrada", value=f"{df_kpis['velocidad_registrada'].mean():.1f} km/h")
            col_k3.metric(label="⚡ Límite Promedio de Vías", value=f"{df_kpis['limite_via'].mean():.1f} km/h")

            st.divider()
            st.markdown("### 📋 Base de Datos Oficial de Infracciones y Citaciones")
            st.dataframe(df_kpis, use_container_width=True)
            
        else:
            st.info("Aún no hay infracciones registradas en la base de datos.")
    except Exception as err_kpi:
        st.error(f"Error al cargar las métricas: {err_kpi}")