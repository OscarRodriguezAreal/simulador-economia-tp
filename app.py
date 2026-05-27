import streamlit as st
import numpy as np
import plotly.graph_objects as go

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="Simulador de Mercado", layout="wide")

# --- FUNCIONES MATEMÁTICAS ---
def calcular_equilibrio(a, b, c, d):
    # Condición de equilibrio: Qd = Qo => a - bP = c + dP
    try:
        P_eq = (a - c) / (b + d)
        Q_eq = a - b * P_eq
    except ZeroDivisionError:
        P_eq, Q_eq = 0, 0
    return P_eq, Q_eq

def elasticidad_mankiw(p1, q1, p2, q2):
    if (q1 + q2) == 0 or (p1 + p2) == 0:
        return 0
    var_q = abs(q2 - q1) / ((q1 + q2) / 2)
    var_p = abs(p2 - p1) / ((p1 + p2) / 2)
    return var_q / var_p if var_p != 0 else 0

# --- BARRA LATERAL (SIDEBAR) ---
st.sidebar.title("⚙️ Configuración de Funciones")
metodo_ingreso = st.sidebar.radio(
    "Método de ingreso de datos:",
    ("Opción A: Forma Algebraica", "Opción B: A partir de dos puntos")
)

st.sidebar.markdown("---")

# Variables globales para el modelo
a, b, c, d = 0.0, 0.0, 0.0, 0.0

if metodo_ingreso == "Opción A: Forma Algebraica":
    st.sidebar.markdown("**Demanda:** $Q_d = a - bP$")
    a = st.sidebar.number_input("Intercepto Demanda (a)", value=1000.0, step=10.0)
    b = st.sidebar.number_input("Pendiente Demanda (b)", value=30.0, step=1.0)
    
    st.sidebar.markdown("**Oferta:** $Q_o = c + dP$")
    c = st.sidebar.number_input("Intercepto Oferta (c)", value=0.0, step=10.0)
    d = st.sidebar.number_input("Pendiente Oferta (d)", value=20.0, step=1.0)

else:
    st.sidebar.markdown("**Puntos de Demanda**")
    p1_d = st.sidebar.number_input("P1 (Demanda)", value=20.0)
    q1_d = st.sidebar.number_input("Q1 (Demanda)", value=400.0)
    p2_d = st.sidebar.number_input("P2 (Demanda)", value=30.0)
    q2_d = st.sidebar.number_input("Q2 (Demanda)", value=100.0)
    
    st.sidebar.markdown("**Puntos de Oferta**")
    p1_o = st.sidebar.number_input("P1 (Oferta)", value=20.0)
    q1_o = st.sidebar.number_input("Q1 (Oferta)", value=400.0)
    p2_o = st.sidebar.number_input("P2 (Oferta)", value=30.0)
    q2_o = st.sidebar.number_input("Q2 (Oferta)", value=600.0)
    
    # Cálculo algebraico desde puntos
    try:
        b = abs((q2_d - q1_d) / (p2_d - p1_d))
        a = q1_d + b * p1_d
        d = (q2_o - q1_o) / (p2_o - p1_o)
        c = q1_o - d * p1_o
        st.sidebar.success(f"Ecuaciones deducidas:\nQd = {a:.1f} - {b:.1f}P\nQo = {c:.1f} + {d:.1f}P")
    except ZeroDivisionError:
        st.sidebar.error("Los precios P1 y P2 no pueden ser iguales.")

# --- ÁREA PRINCIPAL ---
st.title("📊 Simulador de Mercado e Intervenciones")
st.markdown("Materia: Economía para Ingenieros | Carrera: Ingeniería Informática - UNSTA")

# Dividir en pestañas
tab1, tab2 = st.tabs(["Mercado Competitivo & Elasticidad", "Intervenciones del Estado"])

P_eq, Q_eq = calcular_equilibrio(a, b, c, d)
P_max_plot = max(P_eq * 2, 100) if P_eq > 0 else 100
precios = np.linspace(0, P_max_plot, 100)
qd_array = a - b * precios
qo_array = c + d * precios

# --- PESTAÑA 1: EQUILIBRIO Y ELASTICIDAD ---
with tab1:
    st.header("Módulo 1 & 2: Equilibrio y Elasticidad del Punto Medio")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.metric(label="Precio de Equilibrio (P*)", value=f"${P_eq:.2f}")
        st.metric(label="Cantidad de Equilibrio (Q*)", value=f"{Q_eq:.2f} u.")
        
        st.markdown("---")
        st.subheader("📈 Cálculo de Elasticidad (Mankiw)")
        st.write("Selecciona dos precios para medir la elasticidad:")
        el_p1 = st.slider("Precio Punto A", 0.0, float(P_max_plot), float(P_eq*0.8))
        el_p2 = st.slider("Precio Punto B", 0.0, float(P_max_plot), float(P_eq*1.2))
        
        el_q1 = a - b * el_p1
        el_q2 = a - b * el_p2
        elasticidad = elasticidad_mankiw(el_p1, el_q1, el_p2, el_q2)
        
        st.metric("Elasticidad-Precio", f"{elasticidad:.2f}")
        if elasticidad > 1:
            st.info("Clasificación: Demanda **Elástica**")
        elif elasticidad < 1:
            st.warning("Clasificación: Demanda **Inelástica**")
        else:
            st.success("Clasificación: Demanda **Unitaria**")
            
        it1 = el_p1 * el_q1
        it2 = el_p2 * el_q2
        st.write(f"Ingreso Total en A: ${it1:.2f} | Ingreso Total en B: ${it2:.2f}")

    with col2:
        fig1 = go.Figure()
        
        # Curvas principales
        fig1.add_trace(go.Scatter(x=qd_array, y=precios, mode='lines', name='Demanda', line=dict(color='blue', width=3)))
        fig1.add_trace(go.Scatter(x=qo_array, y=precios, mode='lines', name='Oferta', line=dict(color='orange', width=3)))
        
        # Punto de equilibrio
        fig1.add_trace(go.Scatter(x=[Q_eq], y=[P_eq], mode='markers+text', name='Equilibrio', text=["Eq"], textposition="top right", marker=dict(color='green', size=12)))
        
        # NUEVO: Marcadores de los puntos base (Solo si es Opción B)
        if metodo_ingreso == "Opción B: A partir de dos puntos":
            fig1.add_trace(go.Scatter(x=[q1_d, q2_d], y=[p1_d, p2_d], mode='markers', name='Puntos Base Demanda', marker=dict(color='cyan', size=10, symbol='diamond')))
            fig1.add_trace(go.Scatter(x=[q1_o, q2_o], y=[p1_o, p2_o], mode='markers', name='Puntos Base Oferta', marker=dict(color='yellow', size=10, symbol='diamond')))

        # NUEVO: Marcadores de Elasticidad (Punto A y B)
        fig1.add_trace(go.Scatter(x=[el_q1, el_q2], y=[el_p1, el_p2], mode='markers+text', name='Puntos Elasticidad', text=['A', 'B'], textposition='bottom left', marker=dict(color='white', size=10)))

        fig1.update_layout(title="Mercado Competitivo Simple", xaxis_title="Cantidad (Q)", yaxis_title="Precio (P)", template="plotly_dark")
        fig1.update_xaxes(range=[0, max(a, c + d * P_max_plot) * 1.1])
        fig1.update_yaxes(range=[0, P_max_plot])
        st.plotly_chart(fig1, use_container_width=True)

# --- PESTAÑA 2: INTERVENCIONES DEL ESTADO ---
with tab2:
    st.header("Módulo 3: Simulador de Intervenciones Gubernamentales")
    
    tipo_intervencion = st.selectbox(
        "Seleccione el Tipo de Intervención:",
        ["Ninguna", "Precio Máximo", "Precio Mínimo", "Impuestos", "Subsidios", "Cuotas de Producción"]
    )
    
    valor_int = st.number_input("Establecer valor de la intervención:", min_value=0.0, value=10.0, step=1.0)
    
    col3, col4 = st.columns([1, 2])
    
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=qd_array, y=precios, mode='lines', name='Demanda', line=dict(color='blue', width=2)))
    fig2.add_trace(go.Scatter(x=qo_array, y=precios, mode='lines', name='Oferta', line=dict(color='orange', width=2)))
    fig2.add_trace(go.Scatter(x=[Q_eq], y=[P_eq], mode='markers', name='Equilibrio Inicial', marker=dict(color='green', size=10)))

    with col3:
        st.subheader("📋 Panel de Resultados")
        if tipo_intervencion == "Precio Máximo":
            fig2.add_hline(y=valor_int, line_dash="dash", line_color="purple", annotation_text="Precio Máximo")
            if valor_int < P_eq:
                qd_int = a - b * valor_int
                qo_int = c + d * valor_int
                st.error(f"**ESCASEZ** de {qd_int - qo_int:.2f} u.")
                st.write(f"Cantidad Ofrecida: {qo_int:.2f}")
                st.write(f"Cantidad Demandada: {qd_int:.2f}")
                # Marcar los puntos de la escasez
                fig2.add_trace(go.Scatter(x=[qo_int, qd_int], y=[valor_int, valor_int], mode='markers', name='Escasez', marker=dict(color='purple', size=8)))
            else:
                st.info("Intervención no efectiva (P_max >= P*)")
                
        elif tipo_intervencion == "Precio Mínimo":
            fig2.add_hline(y=valor_int, line_dash="dash", line_color="red", annotation_text="Precio Mínimo")
            if valor_int > P_eq:
                qd_int = a - b * valor_int
                qo_int = c + d * valor_int
                st.error(f"**EXCEDENTE** de {qo_int - qd_int:.2f} u.")
                st.write(f"Cantidad Ofrecida: {qo_int:.2f}")
                st.write(f"Cantidad Demandada: {qd_int:.2f}")
                # Marcar los puntos del excedente
                fig2.add_trace(go.Scatter(x=[qd_int, qo_int], y=[valor_int, valor_int], mode='markers', name='Excedente', marker=dict(color='red', size=8)))
            else:
                st.info("Intervención no efectiva (P_min <= P*)")
                
        elif tipo_intervencion == "Impuestos":
            st.write("Impuesto aplicado a vendedores.")
            qo_impuesto = c + d * (precios - valor_int)
            fig2.add_trace(go.Scatter(x=qo_impuesto, y=precios, mode='lines', name='Oferta + Impuesto', line=dict(color='red', dash='dash')))
            
            P_eq_imp = (a - c + d * valor_int) / (b + d)
            Q_eq_imp = a - b * P_eq_imp
            P_vend = P_eq_imp - valor_int
            
            # Marcar nuevo equilibrio
            fig2.add_trace(go.Scatter(x=[Q_eq_imp], y=[P_eq_imp], mode='markers+text', name='Nuevo Eq.', text=['Eq2'], textposition='top right', marker=dict(color='red', size=10)))
            
            st.write(f"**Nuevo P* (paga comprador):** ${P_eq_imp:.2f}")
            st.write(f"**Precio recibe vendedor:** ${P_vend:.2f}")
            st.write(f"**Nuevo Q*:** {Q_eq_imp:.2f} u.")
            st.success(f"**Recaudación Total:** ${valor_int * Q_eq_imp:.2f}")
            
        elif tipo_intervencion == "Subsidios":
            st.write("Subsidio aplicado a productores.")
            qo_sub = c + d * (precios + valor_int)
            fig2.add_trace(go.Scatter(x=qo_sub, y=precios, mode='lines', name='Oferta + Subsidio', line=dict(color='green', dash='dash')))
            
            P_eq_sub = (a - c - d * valor_int) / (b + d)
            Q_eq_sub = a - b * P_eq_sub
            P_vend = P_eq_sub + valor_int
            
            # Marcar nuevo equilibrio
            fig2.add_trace(go.Scatter(x=[Q_eq_sub], y=[P_eq_sub], mode='markers+text', name='Nuevo Eq.', text=['Eq2'], textposition='top right', marker=dict(color='green', size=10)))
            
            st.write(f"**Nuevo P* (paga comprador):** ${P_eq_sub:.2f}")
            st.write(f"**Precio recibe vendedor:** ${P_vend:.2f}")
            st.write(f"**Nuevo Q*:** {Q_eq_sub:.2f} u.")
            st.warning(f"**Costo para el Estado:** ${valor_int * Q_eq_sub:.2f}")

        elif tipo_intervencion == "Cuotas de Producción":
            fig2.add_vline(x=valor_int, line_dash="dash", line_color="brown", annotation_text="Cuota Máxima")
            if valor_int < Q_eq:
                P_demanda_cuota = (a - valor_int) / b
                P_oferta_cuota = (valor_int - c) / d
                
                # Marcar la brecha de la cuota
                fig2.add_trace(go.Scatter(x=[valor_int, valor_int], y=[P_oferta_cuota, P_demanda_cuota], mode='markers', name='Renta', marker=dict(color='brown', size=8)))
                
                st.write(f"**Precio pagan compradores:** ${P_demanda_cuota:.2f}")
                st.write(f"**Costo marginal vendedores:** ${P_oferta_cuota:.2f}")
                st.success(f"**Renta generada por unidad:** ${P_demanda_cuota - P_oferta_cuota:.2f}")
            else:
                st.info("Cuota no efectiva (Mayor a Q*)")

    with col4:
        fig2.update_layout(title="Visualización de Efectos", xaxis_title="Cantidad (Q)", yaxis_title="Precio (P)", template="plotly_dark")
        fig2.update_xaxes(range=[0, max(a, c + d * P_max_plot) * 1.1])
        fig2.update_yaxes(range=[0, P_max_plot])
        st.plotly_chart(fig2, use_container_width=True)