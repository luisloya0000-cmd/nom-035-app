import streamlit as st
import pandas as pd
import datetime
import os

# Configuración de la página
st.set_page_config(
    page_title="NOM-035-STPS-2018",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("📊 Aplicación NOM-035-STPS-2018")
st.write("Cuestionario para Identificar Factores de Riesgo Psicosocial")

# --- Configuración ---
CSV_PATH = "resultados_nom035.csv"
AREAS = ["Ventas", "Sistemas", "RH", "Operaciones", "Logística", "Administración", "Otro"]

OPCIONES = {
    "Nunca": 0,
    "Casi nunca": 1,
    "Algunas veces": 2,
    "Casi siempre": 3,
    "Siempre": 4
}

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

def get_risk_level(puntaje, max_puntaje):
    """Determina el nivel de riesgo según el puntaje."""
    porcentaje = (puntaje / max_puntaje) * 100
    
    if porcentaje < 25:
        return "🟢 Nulo o Despreciable", "green"
    elif porcentaje < 50:
        return "🔵 Bajo", "blue"
    elif porcentaje < 75:
        return "🟠 Medio", "orange"
    else:
        return "🔴 Muy Alto", "red"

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
    """Guarda la respuesta en CSV."""
    fecha = datetime.date.today().isoformat()
    
    nuevo_registro = {
        "Fecha": fecha,
        "Nombre": nombre,
        "Area": area,
        "Puntaje_Total": puntaje,
        "Riesgo": riesgo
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
        st.error(f"❌ Error al guardar: {e}")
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
    return sum(len(preguntas) for preguntas in PREGUNTAS_NOM035.values())

# --- Inicializar Session State ---
if "respuestas" not in st.session_state:
    st.session_state.respuestas = {}
if "nombre" not in st.session_state:
    st.session_state.nombre = ""
if "area" not in st.session_state:
    st.session_state.area = "Ventas"
if "submitted" not in st.session_state:
    st.session_state.submitted = False

# --- Barra Lateral ---
with st.sidebar:
    st.subheader("🏢 NOM-035-STPS-2018")
    st.write("Sistema de Evaluación de Riesgos Psicosociales")
    st.divider()
    
    modo = st.radio(
        "Selecciona:",
        ["📋 Cuestionario", "📊 Resultados"]
    )

# --- CUESTIONARIO ---
if modo == "📋 Cuestionario":
    st.subheader("📋 Cuestionario NOM-035-STPS-2018")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.session_state.nombre = st.text_input(
            "👤 Nombre Completo",
            value=st.session_state.nombre,
            disabled=st.session_state.submitted
        )
    
    with col2:
        st.session_state.area = st.selectbox(
            "🏢 Departamento",
            AREAS,
            index=AREAS.index(st.session_state.area),
            disabled=st.session_state.submitted
        )
    
    st.divider()
    
    total_preguntas = get_total_questions()
    pregunta_actual = 0
    
    for seccion, preguntas in PREGUNTAS_NOM035.items():
        with st.expander(f"**{seccion}** ({len(preguntas)} preguntas)"):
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
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        submit = st.button("✅ Enviar", use_container_width=True, disabled=st.session_state.submitted)
    
    with col2:
        reset = st.button("🔄 Limpiar", use_container_width=True)
    
    if reset:
        st.session_state.respuestas = {}
        st.session_state.nombre = ""
        st.session_state.submitted = False
        st.rerun()
    
    if submit:
        if not st.session_state.nombre.strip():
            st.error("❌ Ingresa tu nombre")
        elif len(st.session_state.respuestas) != total_preguntas:
            st.error(f"❌ Responde todas las {total_preguntas} preguntas")
        else:
            puntaje_total = sum(st.session_state.respuestas.values())
            puntaje_max = total_preguntas * 4
            nivel, color = get_risk_level(puntaje_total, puntaje_max)
            
            if save_response(st.session_state.nombre, st.session_state.area, 
                           st.session_state.respuestas, puntaje_total, nivel):
                st.session_state.submitted = True
                st.rerun()
    
    if st.session_state.submitted:
        st.divider()
        
        puntaje_total = sum(st.session_state.respuestas.values())
        puntaje_max = total_preguntas * 4
        porcentaje = (puntaje_total / puntaje_max) * 100
        nivel, color = get_risk_level(puntaje_total, puntaje_max)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("📊 Puntaje", f"{puntaje_total}/{puntaje_max}")
        
        with col2:
            st.metric("📈 Porcentaje", f"{porcentaje:.1f}%")
        
        with col3:
            st.metric("⚠️ Riesgo", nivel.split()[1])
        
        st.divider()
        
        st.subheader("💡 Recomendaciones")
        for rec in get_recommendations(nivel):
            st.write(rec)
        
        st.success("✅ Respuestas registradas")

# --- RESULTADOS ---
else:
    st.subheader("📊 Resultados")
    
    df_resultados = load_results()
    
    if df_resultados.empty:
        st.info("⚠️ Sin datos aún")
    else:
        # KPIs
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("📊 Total", len(df_resultados))
        
        with col2:
            st.metric("📈 Promedio", f"{df_resultados['Puntaje_Total'].mean():.1f}")
        
        with col3:
            st.metric("🔴 Máximo", df_resultados['Puntaje_Total'].max())
        
        with col4:
            st.metric("🟢 Mínimo", df_resultados['Puntaje_Total'].min())
        
        st.divider()
        
        # Tabla
        st.subheader("Evaluaciones")
        df_display = df_resultados.sort_values("Fecha", ascending=False)[
            ["Fecha", "Nombre", "Area", "Puntaje_Total", "Riesgo"]
        ].copy()
        df_display["Fecha"] = df_display["Fecha"].dt.strftime("%Y-%m-%d")
        
        st.dataframe(df_display, use_container_width=True, hide_index=True)
        
        # Descargar
        csv_buffer = df_resultados.to_csv(index=False)
        st.download_button(
            label="📥 Descargar CSV",
            data=csv_buffer,
            file_name=f"nom035_{datetime.date.today().isoformat()}.csv",
            mime="text/csv"
        )

st.divider()
st.caption("NOM-035-STPS-2018 | v1.0")
