import streamlit as st
import pandas as pd
import numpy as np
import datetime
import os
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go

# Configuración de la página
st.set_page_config(
    page_title="NOM-035-STPS-2018",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "Aplicación NOM-035-STPS-2018 v1.0"
    }
)

# --- Estilos CSS Personalizados ---
st.markdown("""
    <style>
    .metric-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .risk-high {
        background-color: #ffcccc;
        border-left: 5px solid #ff0000;
    }
    .risk-medium {
        background-color: #ffe6cc;
        border-left: 5px solid #ff9900;
    }
    .risk-low {
        background-color: #ccf2ff;
        border-left: 5px solid #0099ff;
    }
    .risk-null {
        background-color: #ccffcc;
        border-left: 5px solid #00cc00;
    }
    </style>
""", unsafe_allow_html=True)

# --- Configuración de Constantes ---
CSV_PATH = "resultados_nom035.csv"

# Áreas de la Organización
AREAS = ["Ventas", "Sistemas", "RH", "Operaciones", "Logística", "Administración", "Otro"]

# Opciones de Respuesta (Escala Likert)
OPCIONES = {
    "Nunca": 0,
    "Casi nunca": 1,
    "Algunas veces": 2,
    "Casi siempre": 3,
    "Siempre": 4
}

# PREGUNTAS COMPLETAS NOM-035 (Guía II - 46 preguntas resumidas)
PREGUNTAS_NOM035 = {
    "Exigencias de la Jornada de Trabajo": [
        "1. Mi trabajo me exige mucho esfuerzo físico",
        "2. Mi trabajo requiere que esté muy atento",
        "3. Mi trabajo me exige tomar decisiones rápidamente",
        "4. Mi trabajo requiere que aprenda cosas nuevas",
        "5. En mi trabajo debo trabajar con rapidez"
    ],
    "Control sobre el Trabajo": [
        "6. En mi trabajo puedo aplicar mis habilidades y conocimientos",
        "7. En mi trabajo tengo influencia sobre las decisiones que afectan mi desempeño",
        "8. En mi trabajo participo en la toma de decisiones del equipo",
        "9. En mi trabajo puedo distribuir el tiempo como considero necesario",
        "10. En mi trabajo tengo libertad para elegir cómo realizar mis tareas"
    ],
    "Relaciones en el Trabajo": [
        "11. Mis compañeros de trabajo colaboran conmigo",
        "12. Me siento integrado en mi equipo de trabajo",
        "13. Recibo apoyo de mis compañeros cuando tengo dificultades",
        "14. En mi trabajo existe compañerismo y solidaridad",
        "15. Mi jefe me proporciona retroalimentación constructiva"
    ],
    "Garantía de Estabilidad Laboral": [
        "16. Mi trabajo es seguro",
        "17. Tengo claridad sobre mis funciones y responsabilidades",
        "18. Sé cuáles son mis oportunidades de ascenso en la empresa",
        "19. Mi salario es adecuado por el trabajo que realizo",
        "20. Tengo acceso a prestaciones y beneficios"
    ],
    "Jornada de Trabajo": [
        "21. Mi jornada de trabajo respeta los límites legales",
        "22. Tengo tiempo suficiente para realizar mis tareas",
        "23. Puedo ausentarme del trabajo cuando lo necesito",
        "24. Mi horario de trabajo es predecible",
        "25. Puedo conciliar mi vida laboral con la personal"
    ],
    "Conflicto Trabajo-Familia": [
        "26. Las demandas de mi trabajo interfieren con mi vida personal",
        "27. Tengo dificultad para desconectarme del trabajo",
        "28. Mi trabajo afecta mi relación con mi familia",
        "29. Puedo atender responsabilidades personales sin preocuparme por el trabajo",
        "30. Mi trabajo me permite participar en actividades familiares"
    ],
    "Liderazgo y Relación con Superiores": [
        "31. Mi jefe valora mi trabajo",
        "32. Mi jefe me proporciona orientación cuando la necesito",
        "33. Mi jefe me trata con respeto",
        "34. Mi jefe reconoce mi esfuerzo y logros",
        "35. Tengo confianza en mi jefe"
    ],
    "Acoso Laboral": [
        "36. He experimentado críticas constantes sobre mi trabajo",
        "37. He sido ignorado o excluido por mis compañeros",
        "38. He recibido amenazas o insultos de compañeros",
        "39. He experimentado discriminación en mi trabajo",
        "40. He sufrido hostigamiento sexual en el trabajo"
    ],
    "Violencia Laboral": [
        "41. He experimentado agresiones físicas en el trabajo",
        "42. He recibido amenazas de violencia en el trabajo",
        "43. He sido víctima de actos violentos durante mi jornada",
        "44. He presenciado actos violentos en mi lugar de trabajo",
        "45. Me siento seguro en mi ambiente de trabajo"
    ],
    "Factores Adicionales": [
        "46. Tengo claridad sobre la visión y misión de la empresa",
        "47. Mi trabajo contribuye a los objetivos organizacionales",
        "48. Cuento con recursos adecuados para realizar mi trabajo"
    ]
}

# --- Funciones Auxiliares ---
def get_risk_level(puntaje, max_puntaje):
    """Determina el nivel de riesgo según el puntaje normalizado."""
    porcentaje = (puntaje / max_puntaje) * 100
    
    if porcentaje < 25:
        return "🟢 Nulo o Despreciable", "green", "#00cc00"
    elif porcentaje < 50:
        return "🔵 Bajo", "blue", "#0099ff"
    elif porcentaje < 75:
        return "🟠 Medio", "orange", "#ff9900"
    else:
        return "🔴 Muy Alto", "red", "#ff0000"

def get_recommendations(nivel_riesgo):
    """Proporciona recomendaciones según el nivel de riesgo."""
    recomendaciones = {
        "🟢 Nulo o Despreciable": [
            "✅ Mantener las condiciones actuales de trabajo",
            "✅ Continuar con el programa de bienestar existente",
            "✅ Realizar evaluaciones periódicas trimestrales"
        ],
        "🔵 Bajo": [
            "⚠️ Implementar mejoras en comunicación interna",
            "⚠️ Fortalecer el programa de capacitación",
            "⚠️ Realizar evaluaciones semestrales"
        ],
        "🟠 Medio": [
            "🔴 Intervención recomendada: revisar jornada laboral",
            "🔴 Mejorar relaciones interpersonales y liderazgo",
            "🔴 Evaluaciones trimestrales obligatorias",
            "🔴 Programa de bienestar ocupacional"
        ],
        "🔴 Muy Alto": [
            "🚨 INTERVENCIÓN INMEDIATA requerida",
            "🚨 Revisión exhaustiva de condiciones de trabajo",
            "🚨 Implementar medidas de protección urgentes",
            "🚨 Evaluaciones mensuales obligatorias",
            "🚨 Apoyo psicológico para empleados afectados"
        ]
    }
    return recomendaciones.get(nivel_riesgo, [])

def save_response(nombre, area, respuestas, puntaje, riesgo):
    """Guarda la respuesta en CSV de forma segura."""
    fecha = datetime.date.today().isoformat()
    
    nuevo_registro = {
        "Fecha": fecha,
        "Nombre": nombre,
        "Area": area,
        "Total_Respuestas": len(respuestas),
        "Puntaje_Total": puntaje,
        "Riesgo": riesgo.split()[0] + " " + riesgo.split()[1]  # Ej: 🟢 Nulo
    }
    
    df_nuevo = pd.DataFrame([nuevo_registro])
    
    try:
        if os.path.exists(CSV_PATH):
            df_existente = pd.read_csv(CSV_PATH)
            df_combinado = pd.concat([df_existente, df_nuevo], ignore_index=True)
        else:
            df_combinado = df_nuevo
        
        df_combinado.to_csv(CSV_PATH, index=False)
        return True
    except Exception as e:
        st.error(f"❌ Error al guardar datos: {e}")
        return False

def load_results():
    """Carga los resultados del CSV."""
    if os.path.exists(CSV_PATH):
        df = pd.read_csv(CSV_PATH)
        df["Fecha"] = pd.to_datetime(df["Fecha"])
        return df
    return pd.DataFrame()

def get_total_questions():
    """Retorna el total de preguntas."""
    total = sum(len(preguntas) for preguntas in PREGUNTAS_NOM035.values())
    return total

# --- Inicializar Session State ---
if "respuestas" not in st.session_state:
    st.session_state.respuestas = {}
if "nombre" not in st.session_state:
    st.session_state.nombre = ""
if "area" not in st.session_state:
    st.session_state.area = "Ventas"
if "submitted" not in st.session_state:
    st.session_state.submitted = False
if "current_tab" not in st.session_state:
    st.session_state.current_tab = "Cuestionario"

# --- Barra Lateral ---
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/dashboard.png", width=50)
    st.title("🏢 NOM-035-STPS-2018")
    st.write("**Sistema de Evaluación de Riesgos Psicosociales**")
    st.divider()
    
    mode = st.radio(
        "Selecciona una opción:",
        ["📋 Cuestionario", "📊 Dashboard Ejecutivo", "📈 Análisis Detallado"],
        key="navigation"
    )
    
    st.divider()
    
    # Información general
    st.subheader("ℹ️ Información")
    st.info("""
    Esta aplicación implementa la **NOM-035-STPS-2018** para identificar 
    factores de riesgo psicosocial en el trabajo.
    
    **Versión**: 1.0  
    **Preguntas**: 48  
    **Escala**: Likert 0-4
    """)

# --- PESTAÑA 1: CUESTIONARIO ---
if mode == "📋 Cuestionario":
    st.title("📋 Cuestionario NOM-035-STPS-2018")
    st.write("Complete el cuestionario considerando las condiciones de las **últimas 4 semanas**")
    st.divider()
    
    # Datos del Colaborador
    col1, col2 = st.columns(2)
    
    with col1:
        st.session_state.nombre = st.text_input(
            "👤 Nombre Completo",
            value=st.session_state.nombre,
            disabled=st.session_state.submitted
        )
    
    with col2:
        st.session_state.area = st.selectbox(
            "🏢 Área/Departamento",
            AREAS,
            index=AREAS.index(st.session_state.area),
            disabled=st.session_state.submitted
        )
    
    st.divider()
    
    # Preguntas por sección
    total_preguntas = get_total_questions()
    progress_bar = st.progress(0)
    
    pregunta_actual = 0
    
    for seccion, preguntas in PREGUNTAS_NOM035.items():
        with st.expander(f"**{seccion}** ({len(preguntas)} preguntas)", expanded=False):
            for i, pregunta in enumerate(preguntas):
                res = st.radio(
                    pregunta,
                    list(OPCIONES.keys()),
                    key=f"pregunta_{pregunta_actual}",
                    horizontal=True,
                    disabled=st.session_state.submitted
                )
                st.session_state.respuestas[pregunta_actual] = OPCIONES[res]
                pregunta_actual += 1
                
                # Actualizar barra de progreso
                progress = (pregunta_actual / total_preguntas)
                progress_bar.progress(progress)
    
    st.divider()
    
    # Botones de Acción
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        submit = st.button("✅ Enviar Cuestionario", use_container_width=True, disabled=st.session_state.submitted)
    
    with col2:
        reset = st.button("🔄 Limpiar", use_container_width=True)
    
    # Lógica de Botones
    if reset:
        st.session_state.respuestas = {}
        st.session_state.nombre = ""
        st.session_state.submitted = False
        st.rerun()
    
    if submit:
        # Validar campos completos
        if not st.session_state.nombre.strip():
            st.error("❌ Por favor, ingresa tu nombre completo.")
        elif len(st.session_state.respuestas) != total_preguntas:
            st.error(f"❌ Por favor, responde todas las {total_preguntas} preguntas.")
        else:
            puntaje_total = sum(st.session_state.respuestas.values())
            puntaje_max = total_preguntas * 4
            nivel, color, hex_color = get_risk_level(puntaje_total, puntaje_max)
            
            # Guardar respuestas
            if save_response(st.session_state.nombre, st.session_state.area, 
                           st.session_state.respuestas, puntaje_total, nivel):
                st.session_state.submitted = True
                st.rerun()
    
    # Mostrar resultado si fue enviado
    if st.session_state.submitted:
        st.divider()
        
        puntaje_total = sum(st.session_state.respuestas.values())
        puntaje_max = total_preguntas * 4
        porcentaje = (puntaje_total / puntaje_max) * 100
        nivel, color, hex_color = get_risk_level(puntaje_total, puntaje_max)
        
        # Resultado destacado
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("📊 Puntaje Total", f"{puntaje_total}/{puntaje_max}", f"{porcentaje:.1f}%")
        
        with col2:
            st.metric("⚠️ Nivel de Riesgo", nivel.split()[1], delta=None)
        
        with col3:
            porcentaje_riesgo = porcentaje
            st.metric("📈 Porcentaje de Riesgo", f"{porcentaje_riesgo:.1f}%")
        
        st.divider()
        
        # Recomendaciones
        st.subheader("💡 Recomendaciones")
        recomendaciones = get_recommendations(nivel)
        for rec in recomendaciones:
            st.write(rec)
        
        st.success("✅ Tus respuestas han sido registradas correctamente.")

# --- PESTAÑA 2: DASHBOARD EJECUTIVO ---
elif mode == "📊 Dashboard Ejecutivo":
    st.title("📊 Dashboard Ejecutivo - NOM-035")
    
    df_resultados = load_results()
    
    if df_resultados.empty:
        st.warning("⚠️ No hay datos registrados aún. Complete el cuestionario primero.")
    else:
        # KPIs Principales
        st.subheader("📈 Indicadores Clave de Desempeño (KPIs)")
        
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            total_eval = len(df_resultados)
            st.metric("📊 Total de Evaluaciones", total_eval)
        
        with col2:
            prom_puntaje = df_resultados["Puntaje_Total"].mean()
            st.metric("📈 Puntaje Promedio", f"{prom_puntaje:.1f}")
        
        with col3:
            max_puntaje = df_resultados["Puntaje_Total"].max()
            st.metric("🔴 Puntaje Máximo", max_puntaje)
        
        with col4:
            min_puntaje = df_resultados["Puntaje_Total"].min()
            st.metric("🟢 Puntaje Mínimo", min_puntaje)
        
        with col5:
            riesgo_alto = len(df_resultados[df_resultados["Puntaje_Total"] >= 144])  # 75% de 192
            st.metric("🚨 Riesgo Muy Alto", riesgo_alto)
        
        st.divider()
        
        # Gráficas principales
        col1, col2 = st.columns(2)
        
        with col1:
            # Distribución de Riesgo
            st.subheader("Distribución de Niveles de Riesgo")
            riesgo_counts = df_resultados["Riesgo"].value_counts()
            fig_riesgo = px.pie(
                values=riesgo_counts.values,
                names=riesgo_counts.index,
                hole=0.3,
                color_discrete_map={
                    "🟢 Nulo": "#00cc00",
                    "🔵 Bajo": "#0099ff",
                    "🟠 Medio": "#ff9900",
                    "🔴 Muy": "#ff0000"
                }
            )
            st.plotly_chart(fig_riesgo, use_container_width=True)
        
        with col2:
            # Puntaje promedio por área
            st.subheader("Puntaje Promedio por Departamento")
            area_prom = df_resultados.groupby("Area")["Puntaje_Total"].mean().sort_values(ascending=False)
            fig_area = px.bar(
                x=area_prom.index,
                y=area_prom.values,
                color=area_prom.values,
                color_continuous_scale="RdYlGn_r",
                labels={"x": "Departamento", "y": "Puntaje Promedio"}
            )
            st.plotly_chart(fig_area, use_container_width=True)
        
        st.divider()
        
        # Tabla de evaluaciones recientes
        st.subheader("📋 Evaluaciones Recientes")
        
        df_sorted = df_resultados.sort_values("Fecha", ascending=False).head(10)
        df_display = df_sorted[["Fecha", "Nombre", "Area", "Puntaje_Total", "Riesgo"]].copy()
        df_display["Fecha"] = df_display["Fecha"].dt.strftime("%Y-%m-%d")
        
        st.dataframe(df_display, use_container_width=True, hide_index=True)
        
        # Descarga de datos
        csv_buffer = df_resultados.to_csv(index=False)
        st.download_button(
            label="📥 Descargar Todos los Resultados (CSV)",
            data=csv_buffer,
            file_name=f"nom035_resultados_{datetime.date.today().isoformat()}.csv",
            mime="text/csv"
        )

# --- PESTAÑA 3: ANÁLISIS DETALLADO ---
elif mode == "📈 Análisis Detallado":
    st.title("📈 Análisis Detallado - NOM-035")
    
    df_resultados = load_results()
    
    if df_resultados.empty:
        st.warning("⚠️ No hay datos registrados aún. Complete el cuestionario primero.")
    else:
        # Filtros avanzados
        st.subheader("🔍 Filtros de Búsqueda")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            area_filter = st.multiselect(
                "Filtrar por Departamento",
                df_resultados["Area"].unique(),
                default=df_resultados["Area"].unique()
            )
        
        with col2:
            riesgo_filter = st.multiselect(
                "Filtrar por Nivel de Riesgo",
                df_resultados["Riesgo"].unique(),
                default=df_resultados["Riesgo"].unique()
            )
        
        with col3:
            fecha_min = st.date_input("Desde", value=df_resultados["Fecha"].min())
            fecha_max = st.date_input("Hasta", value=df_resultados["Fecha"].max())
        
        # Aplicar filtros
        df_filtrado = df_resultados[
            (df_resultados["Area"].isin(area_filter)) &
            (df_resultados["Riesgo"].isin(riesgo_filter)) &
            (df_resultados["Fecha"].dt.date >= fecha_min) &
            (df_resultados["Fecha"].dt.date <= fecha_max)
        ]
        
        st.divider()
        
        # Análisis de Tendencias
        st.subheader("📊 Análisis de Tendencias")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Tendencia de puntajes en el tiempo
            df_tiempo = df_filtrado.groupby(df_filtrado["Fecha"].dt.date)["Puntaje_Total"].agg(['mean', 'count'])
            fig_tendencia = px.line(
                df_tiempo,
                y='mean',
                title="Tendencia de Puntaje Promedio",
                markers=True,
                labels={"index": "Fecha", "mean": "Puntaje Promedio"}
            )
            st.plotly_chart(fig_tendencia, use_container_width=True)
        
        with col2:
            # Distribución de puntajes
            fig_dist = px.histogram(
                df_filtrado,
                x="Puntaje_Total",
                nbins=20,
                title="Distribución de Puntajes",
                color_discrete_sequence=["#667eea"]
            )
            st.plotly_chart(fig_dist, use_container_width=True)
        
        st.divider()
        
        # Tabla detallada
        st.subheader("📋 Detalle de Evaluaciones Filtradas")
        
        df_display = df_filtrado.sort_values("Fecha", ascending=False)[
            ["Fecha", "Nombre", "Area", "Puntaje_Total", "Riesgo"]
        ].copy()
        df_display["Fecha"] = df_display["Fecha"].dt.strftime("%Y-%m-%d")
        
        st.dataframe(df_display, use_container_width=True, hide_index=True)
        
        # Estadísticas por área
        st.subheader("📊 Estadísticas por Departamento")
        
        stats_area = df_filtrado.groupby("Area").agg({
            "Puntaje_Total": ["count", "mean", "min", "max", "std"]
        }).round(2)
        
        stats_area.columns = ["Evaluaciones", "Promedio", "Mínimo", "Máximo", "Desv. Estándar"]
        st.dataframe(stats_area, use_container_width=True)
        
        # Exportar análisis filtrado
        csv_filtrado = df_filtrado.to_csv(index=False)
        st.download_button(
            label="📥 Descargar Análisis Filtrado (CSV)",
            data=csv_filtrado,
            file_name=f"nom035_analisis_{datetime.date.today().isoformat()}.csv",
            mime="text/csv"
        )

# --- Footer ---
st.divider()
st.markdown("""
---
**NOM-035-STPS-2018** | Sistema de Evaluación de Riesgos Psicosociales  
*Última actualización: Abril 2026 | v1.0*
""")
