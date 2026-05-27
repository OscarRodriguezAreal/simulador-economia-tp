import streamlit as st
import numpy as np
import plotly.graph_objects as go

# --- CONFIGURACIÓN DE PÁGINA ---
# Cambiamos a un diseño colapsado para que el foco sea el centro de la pantalla
st.set_page_config(page_title="Laboratorio de Microeconomía", layout="wide", initial_sidebar_state="collapsed")

# --- FUNCIONES MATEMÁTICAS ---
def calcular_equilibrio(a, b, c, d):
    try:
        P_eq = (a - c) / (b + d)
        Q_eq = a - b * P_eq
    except ZeroDivisionError:
        P_eq, Q_eq = 0, 0
    return P_eq, Q_eq

def elasticidad_mankiw(p1, q1, p2, q2):
    if (q1 + q2) == 0 or (p1 + p2) == 0: return 0
    var_q = abs(q2 - q1) / ((q1 + q2) / 2)
    var_p = abs(p2 - p1) / ((p1 + p2) / 2)
    return var_q / var_p if var_p != 0 else 0

# --- ENCABEZADO ---
st.title("🏛️ Laboratorio Virtual de Microeconomía")
st.markdown("**UNSTA - Ingeniería Informática | Economía para Ingenieros**")

# --- SECCIÓN 1: ENTRADA DE DATOS (Expander superior) ---
with st.expander("📝 1. Definir Funciones del Mercado", expanded=True):
    metodo = st.radio("Método de construcción de curvas:", ["Ecuaciones Algebraicas", "A partir de dos puntos observados"], horizontal=True)
    
    col_d, col_o = st.columns(2)
    a, b, c, d = 0.0, 0.0, 0.0, 0.0
    
    if metodo == "Ecuaciones Algebraicas":
        with col_d:
            st.info("Curva de Demanda: $Q_d = a - bP$")
            a = st.number_input("Intercepto (a)", value=1000.0, step=50.0)
            b = st.number_input("Pendiente (b)", value=30.0, step=1.0)
        with col_o:
            st.warning("Curva de Oferta: $Q_o = c + dP$")
            c = st.number_input("Intercepto (c)", value=0.0, step=50.0)
            d = st.number_input("Pendiente (d)", value=20.0, step=1.0)
    else:
        with col_d:
            st.info("Puntos Observados de Demanda")
            col_d1, col_d2 = st.columns(2)
            p1_d = col_d1.number_input("P1 (Demanda)", value=20.0)
            q1_d = col_d2.number_input("Q1 (Demanda)", value=400.0)
            p2_d = col_d1.number_input("P2 (Demanda)", value=30.0)
            q2_d = col_d2.number_input("Q2 (Demanda)", value=100.0)
        with col_o:
            st.warning("Puntos Observados de Oferta")
            col_o1, col_o2 = st.columns(2)
            p1_o = col_o1.number_input("P1 (Oferta)", value=20.0)
            q1_o = col_o2.number_input("Q1 (Oferta)", value=400.0)
            p2_o = col_o1.number_input("P2 (Oferta)", value=30.0)
            q2_o = col_o2.number_input("Q2 (Oferta)", value=600.0)
        
        try:
            b = abs((q2_d - q1_d) / (p2_d - p1_d))
            a = q1_d + b * p1_d
            d = (q2_o - q1_o) / (p2_o - p1_o)
            c = q1_o - d * p1_o
            st.markdown(f"**Ecuaciones generadas automáticamente:** Demanda $\\rightarrow Q_d = {a:.1f} - {b:.1f}P$ | Oferta $\\rightarrow Q_o = {c:.1f} + {d:.1f}P$")
        except ZeroDivisionError:
            st.error("Los precios P1 y P2 deben ser diferentes para calcular la pendiente.")

# --- CÁLCULOS BASE ---
P_eq, Q_eq = calcular_equilibrio(a, b, c, d)
P_max_plot = max(P_eq * 2, 100) if P_eq > 0 else 100
precios = np.linspace(0, P_max_plot, 100)
qd_array = a - b * precios
qo_array = c + d * precios

st.markdown("---")

# --- SECCIÓN 2: SIMULADOR E INTERVENCIONES ---
st.markdown("### 🛠️ 2. Simulador e Intervenciones del Estado")
col_ctrl, col_graf = st.columns([1.2, 2.5], gap="large")

with col_ctrl:
    st.markdown("##### Tablero de Regulación")
    intervencion = st.selectbox("Aplicar política económica:", ["Mercado Libre", "Precio Máximo", "Precio Mínimo", "Impuesto a Vendedores", "Impuesto a Compradores", "Subsidio a Productores", "Cuota de Producción"])
    
    valor_int = 0.0
    if intervencion != "Mercado Libre":
        valor_default = float(P_eq * 0.8) if "Máximo" in intervencion else 10.0
        valor_int = st.number_input("Establecer monto/valor:", min_value=0.0, value=valor_default, step=1.0)
    
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("##### Resultados del Mercado")
    
    # Renderizado condicional de métricas
    if intervencion == "Mercado Libre":
        st.metric("Precio de Equilibrio (P*)", f"${P_eq:.2f}")
        st.metric("Cantidad Transada (Q*)", f"{Q_eq:.2f} u.")
        st.success("El mercado se encuentra en vaciado perfecto. No hay escasez ni excedentes.")

with col_graf:
    fig = go.Figure()
    # Estilo limpio y académico
    fig.add_trace(go.Scatter(x=qd_array, y=precios, name='Demanda', line=dict(color='teal', width=3)))
    fig.add_trace(go.Scatter(x=qo_array, y=precios, name='Oferta', line=dict(color='tomato', width=3)))
    fig.add_trace(go.Scatter(x=[Q_eq], y=[P_eq], mode='markers+text', name='Equilibrio Original', text=["E*"], textposition="top center", marker=dict(color='black', size=10)))

    # Lógica visual y analítica de intervenciones
    with col_ctrl: # Volvemos a la columna de control para imprimir resultados específicos
        if intervencion == "Precio Máximo":
            fig.add_hline(y=valor_int, line_dash="dash", line_color="purple", annotation_text="P. Max")
            if valor_int < P_eq:
                qd_int = a - b * valor_int
                qo_int = c + d * valor_int
                fig.add_trace(go.Scatter(x=[qo_int, qd_int], y=[valor_int, valor_int], mode='markers', name='Brecha', marker=dict(color='purple', size=8)))
                st.metric("Precio Oficial", f"${valor_int:.2f}")
                st.error(f"⚠️ **ESCASEZ GENERADA:** {qd_int - qo_int:.2f} unidades")
                st.caption(f"Ofrecidas: {qo_int:.2f} | Demandadas: {qd_int:.2f}")
            else:
                st.info("Regulación inofensiva: El precio máximo está por encima del equilibrio natural.")

        elif intervencion == "Precio Mínimo":
            fig.add_hline(y=valor_int, line_dash="dash", line_color="brown", annotation_text="P. Min")
            if valor_int > P_eq:
                qd_int = a - b * valor_int
                qo_int = c + d * valor_int
                fig.add_trace(go.Scatter(x=[qd_int, qo_int], y=[valor_int, valor_int], mode='markers', name='Brecha', marker=dict(color='brown', size=8)))
                st.metric("Precio Oficial", f"${valor_int:.2f}")
                st.error(f"⚠️ **EXCEDENTE GENERADO:** {qo_int - qd_int:.2f} unidades")
                st.caption(f"Demandadas: {qd_int:.2f} | Ofrecidas: {qo_int:.2f}")
            else:
                st.info("Regulación inofensiva: El precio mínimo está por debajo del equilibrio natural.")

        elif intervencion == "Impuesto a Vendedores":
            qo_impuesto = c + d * (precios - valor_int)
            fig.add_trace(go.Scatter(x=qo_impuesto, y=precios, mode='lines', name='Oferta Grabada', line=dict(color='darkred', dash='dash')))
            P_eq_imp = (a - c + d * valor_int) / (b + d)
            Q_eq_imp = a - b * P_eq_imp
            fig.add_trace(go.Scatter(x=[Q_eq_imp], y=[P_eq_imp], mode='markers', name='Nuevo Eq.', marker=dict(color='darkred', size=10)))
            
            st.metric("Nuevo Q* transado", f"{Q_eq_imp:.2f} u.")
            st.write(f"💸 **Comprador paga:** ${P_eq_imp:.2f}")
            st.write(f"💼 **Vendedor recibe:** ${P_eq_imp - valor_int:.2f}")
            st.success(f"🏛️ **Recaudación Estatal:** ${valor_int * Q_eq_imp:.2f}")

        elif intervencion == "Impuesto a Compradores":
            qd_impuesto = a - b * (precios + valor_int)
            fig.add_trace(go.Scatter(x=qd_impuesto, y=precios, mode='lines', name='Demanda Grabada', line=dict(color='darkblue', dash='dash')))
            P_eq_imp = (a - c - b * valor_int) / (b + d)
            Q_eq_imp = c + d * P_eq_imp
            fig.add_trace(go.Scatter(x=[Q_eq_imp], y=[P_eq_imp], mode='markers', name='Nuevo Eq.', marker=dict(color='darkblue', size=10)))
            
            st.metric("Nuevo Q* transado", f"{Q_eq_imp:.2f} u.")
            st.write(f"💸 **Comprador desembolsa:** ${P_eq_imp + valor_int:.2f}")
            st.write(f"💼 **Vendedor recibe:** ${P_eq_imp:.2f}")
            st.success(f"🏛️ **Recaudación Estatal:** ${valor_int * Q_eq_imp:.2f}")

        elif intervencion == "Subsidio a Productores":
            qo_sub = c + d * (precios + valor_int)
            fig.add_trace(go.Scatter(x=qo_sub, y=precios, mode='lines', name='Oferta Subsidiada', line=dict(color='olivedrab', dash='dash')))
            P_eq_sub = (a - c - d * valor_int) / (b + d)
            Q_eq_sub = a - b * P_eq_sub
            fig.add_trace(go.Scatter(x=[Q_eq_sub], y=[P_eq_sub], mode='markers', name='Nuevo Eq.', marker=dict(color='olivedrab', size=10)))
            
            st.metric("Nuevo Q* transado", f"{Q_eq_sub:.2f} u.")
            st.write(f"📉 **Comprador paga:** ${P_eq_sub:.2f}")
            st.write(f"📈 **Vendedor percibe:** ${P_eq_sub + valor_int:.2f}")
            st.warning(f"🏦 **Gasto del Estado:** ${valor_int * Q_eq_sub:.2f}")

        elif intervencion == "Cuota de Producción":
            fig.add_vline(x=valor_int, line_dash="dash", line_color="black", annotation_text="Límite Legal")
            if valor_int < Q_eq:
                P_d = (a - valor_int) / b
                P_o = (valor_int - c) / d
                fig.add_trace(go.Scatter(x=[valor_int, valor_int], y=[P_o, P_d], mode='lines+markers', name='Renta Unitaria', line=dict(color='black', width=4)))
                
                st.write(f"🛒 **Disposición a pagar:** ${P_d:.2f}")
                st.write(f"🏭 **Costo marginal:** ${P_o:.2f}")
                st.success(f"💰 **Renta por unidad:** ${P_d - P_o:.2f}")
            else:
                st.info("Cuota inofensiva: Permite producir más que el equilibrio natural.")

    fig.update_layout(template="plotly_white", margin=dict(l=0, r=0, t=30, b=0), legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
    fig.update_xaxes(range=[0, max(a, c + d * P_max_plot) * 1.1])
    fig.update_yaxes(range=[0, P_max_plot])
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# --- SECCIÓN 3: ELASTICIDAD ---
st.markdown("### 📐 3. Análisis de Sensibilidad (Elasticidad Punto Medio)")
col_e1, col_e2 = st.columns([1, 2], gap="large")

with col_e1:
    st.markdown("Seleccione el rango de precios en la curva de demanda:")
    el_p1 = st.slider("Precio A (Inicial)", 0.0, float(P_max_plot), float(P_eq*0.8), key="epa")
    el_p2 = st.slider("Precio B (Final)", 0.0, float(P_max_plot), float(P_eq*1.2), key="epb")
    
    el_q1 = a - b * el_p1
    el_q2 = a - b * el_p2
    elasticidad = elasticidad_mankiw(el_p1, el_q1, el_p2, el_q2)

with col_e2:
    e_col1, e_col2 = st.columns(2)
    e_col1.metric("Coeficiente de Elasticidad", f"{elasticidad:.2f}")
    
    if elasticidad > 1:
        e_col1.info("🔍 **Diagnóstico:** Demanda Elástica (Sensible al precio)")
    elif elasticidad < 1:
        e_col1.warning("🔍 **Diagnóstico:** Demanda Inelástica (Poco sensible)")
    else:
        e_col1.success("🔍 **Diagnóstico:** Elasticidad Unitaria")
        
    it1 = el_p1 * el_q1
    it2 = el_p2 * el_q2
    e_col2.metric("Ingreso Total en A", f"${it1:.2f}")
    e_col2.metric("Ingreso Total en B", f"${it2:.2f}", delta=f"${it2 - it1:.2f}")