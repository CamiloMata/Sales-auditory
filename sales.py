import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="Auditoría de Rentabilidad y Fugas", layout="wide", page_icon="📉")

# --- ESTILOS CSS PERSONALIZADOS ---
st.markdown("""
    <style>
    .metric-card {background-color: #f0f2f6; border-left: 5px solid #ff4b4b; padding: 15px; border-radius: 5px;}
    .solution-box {background-color: #e8f5e9; padding: 15px; border-radius: 5px; border-left: 5px solid #2e7d32; margin-bottom: 10px;}
    .analysis-box {background-color: #e3f2fd; padding: 15px; border-radius: 5px; border-left: 5px solid #1565c0; margin-bottom: 10px;}
    </style>
""", unsafe_allow_html=True)

# --- CARGA Y LÓGICA FINANCIERA ---
@st.cache_data
def load_and_process_data():
    try:
        # Cargar el archivo CSV
        df = pd.read_csv('sales_data.csv')
        df['Sale_Date'] = pd.to_datetime(df['Sale_Date'])
        
        # 1. CÁLCULO DEL COSTO REAL (COGS)
        # Asumiendo que Unit_Cost es el costo por unidad
        df['Total_Cost_Real'] = df['Unit_Cost'] * df['Quantity_Sold']
        
        # 2. CÁLCULO DE RESULTADOS FINANCIEROS
        df['Gross_Profit'] = df['Sales_Amount'] - df['Total_Cost_Real']
        df['Margin_Pct'] = (df['Gross_Profit'] / df['Sales_Amount']) * 100
        
        # 3. IDENTIFICACIÓN DE PÉRDIDAS (BANDERAS ROJAS)
        df['Is_Loss'] = df['Gross_Profit'] < 0
        df['Loss_Severity'] = df.apply(lambda x: 'Crítica' if x['Margin_Pct'] < -10 else ('Leve' if x['Margin_Pct'] < 0 else 'Rentable'), axis=1)
        
        return df
    except FileNotFoundError:
        return pd.DataFrame()

# Cargar datos iniciales
df = load_and_process_data()

# --- INTERFAZ PRINCIPAL ---

if df.empty:
    st.error("⚠️ No se encontró 'sales_data.csv'. Por favor asegúrate de que el archivo esté en la misma carpeta.")
else:
    # Título y Contexto
    st.title("📉 Análisis Forense de Pérdidas y Rentabilidad")
    st.markdown("""
    Este dashboard audita las transacciones para identificar **dónde el ingreso real es menor al costo real**,
    exponiendo fugas de dinero por descuentos excesivos o problemas de precios.
    """)
    st.markdown("---")
    
    # --- FILTRO ÚNICO: REGIÓN ---
    st.sidebar.header("🔍 Configuración de Análisis")
    
    # 1. Obtener lista única de regiones y ordenarla
    region_options = sorted(df['Region'].unique().tolist())
    # 2. Insertar la opción 'Todos' al principio
    region_options.insert(0, "Todos")
    
    # 3. Crear el selector
    selected_region = st.sidebar.selectbox("Seleccionar Región a Auditar:", region_options)
    
    # 4. LÓGICA DE FILTRADO DEL DATASET
    if selected_region == "Todos":
        df_filtered = df.copy() # Copia completa si es 'Todos'
        region_label = "Todas las Regiones"
    else:
        df_filtered = df[df['Region'] == selected_region].copy() # Filtrado específico
        region_label = f"Región {selected_region}"
    
    # Dataset auxiliar solo con pérdidas para análisis de causas raíz
    df_losses = df_filtered[df_filtered['Is_Loss'] == True]

    # --- SECCIÓN 1: RESUMEN DE IMPACTO (KPIs) ---
    st.subheader(f"1. Diagnóstico de Impacto Financiero: {region_label}")
    
    col1, col2, col3, col4 = st.columns(4)
    
    # Cálculos de métricas
    total_loss_amount = df_losses['Gross_Profit'].sum() # Valor negativo
    total_loss_tx = df_losses.shape[0]
    total_tx = df_filtered.shape[0]
    pct_loss_tx = (total_loss_tx / total_tx * 100) if total_tx > 0 else 0
    avg_discount_on_loss = df_losses['Discount'].mean() * 100 if not df_losses.empty else 0
    sunk_cost = df_losses['Total_Cost_Real'].sum()
    
    col1.metric("Pérdida Neta Identificada", f"${total_loss_amount:,.2f}", delta="Fuga de Capital", delta_color="inverse")
    col2.metric("Transacciones Tóxicas", f"{total_loss_tx}", f"{pct_loss_tx:.1f}% del volumen")
    col3.metric("Desc. Promedio en Pérdidas", f"{avg_discount_on_loss:.1f}%")
    col4.metric("Costo Hundido (Inversión)", f"${sunk_cost:,.0f}")
    
    st.markdown("---")

    # --- SECCIÓN 2: ANÁLISIS VISUAL Y SOLUCIONES ---
    
    # GRÁFICO 1: MATRIZ DE RENTABILIDAD
    st.subheader("2. La 'Zona de la Muerte': Relación Descuento vs. Margen")
    
    fig_scatter = px.scatter(
        df_filtered, 
        x="Discount", 
        y="Margin_Pct", 
        color="Loss_Severity",
        size="Sales_Amount",
        color_discrete_map={'Rentable': 'lightgrey', 'Leve': '#FFA726', 'Crítica': '#D32F2F'},
        hover_data=['Product_Category', 'Sales_Rep', 'Sale_Date'],
        title=f"Impacto del Descuento en {region_label} (Burbuja = Tamaño de Venta)"
    )
    # Línea de equilibrio (Break-even)
    fig_scatter.add_hline(y=0, line_dash="dash", line_color="black", annotation_text="Punto de Equilibrio (0%)")
    st.plotly_chart(fig_scatter, use_container_width=True)
    
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="analysis-box"><b>📊 Análisis:</b> Los puntos debajo de la línea punteada representan ventas donde perdiste dinero. Si ves muchas burbujas rojas a la derecha, significa que se están aprobando descuentos agresivos (superiores al 15-20%) sin considerar el costo del producto.</div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="solution-box"><b>💡 Solución para {region_label}:</b> Establecer un límite técnico en el sistema de facturación. Si el margen proyectado es menor al 0%, requerir aprobación de un gerente superior. Revisar los casos críticos (rojos) individualmente.</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # GRÁFICO 2: PÉRDIDAS POR CATEGORÍA
    st.subheader("3. Fugas por Categoría de Producto")
    
    if not df_losses.empty:
        # Agrupar pérdidas por categoría
        loss_by_cat = df_losses.groupby('Product_Category')['Gross_Profit'].sum().reset_index().sort_values('Gross_Profit', ascending=True)
        
        fig_bar = px.bar(
            loss_by_cat, 
            x='Product_Category', 
            y='Gross_Profit',
            text='Gross_Profit',
            color='Gross_Profit',
            color_continuous_scale='Reds_r', # Escala de rojos invertida (más rojo = más negativo)
            title=f"Total Dinero Perdido por Categoría en {region_label}"
        )
        fig_bar.update_traces(texttemplate='$%{text:,.0f}', textposition='outside')
        st.plotly_chart(fig_bar, use_container_width=True)

        c3, c4 = st.columns(2)
        with c3:
            worst_cat = loss_by_cat.iloc[0]['Product_Category']
            st.markdown(f'<div class="analysis-box"><b>📊 Análisis:</b> La categoría <b>{worst_cat}</b> está liderando las pérdidas en esta vista. Esto indica que el precio de venta promedio no está cubriendo los costos operativos o de adquisición para estos productos específicos.</div>', unsafe_allow_html=True)
        with c4:
            st.markdown('<div class="solution-box"><b>💡 Solución:</b> 1. Renegociar costos con proveedores para esa categoría. 2. Aumentar el precio base (Unit Price). 3. Si son productos "gancho", limitar la cantidad máxima por cliente para evitar canibalización del inventario.</div>', unsafe_allow_html=True)
    else:
        st.success("✅ No hay pérdidas registradas en esta región con los filtros actuales.")

    st.markdown("<br>", unsafe_allow_html=True)

    # GRÁFICO 3: ANÁLISIS DE VENDEDORES
    st.subheader("4. Eficiencia de la Fuerza de Ventas")
    
    # Agrupación por Vendedor
    rep_stats = df_filtered.groupby('Sales_Rep').agg(
        Ventas_Totales=('Sales_Amount', 'sum'),
        Beneficio_Neto=('Gross_Profit', 'sum'),
        Descuento_Promedio=('Discount', 'mean')
    ).reset_index()
    
    fig_rep = px.scatter(
        rep_stats,
        x='Ventas_Totales',
        y='Beneficio_Neto',
        text='Sales_Rep',
        color='Beneficio_Neto',
        size='Ventas_Totales',
        color_continuous_scale='RdYlGn', # Rojo a Verde
        title=f"Matriz de Desempeño: Ventas vs. Beneficio Real en {region_label}"
    )
    # Línea de referencia 0
    fig_rep.add_hline(y=0, line_color="red", line_width=1)
    st.plotly_chart(fig_rep, use_container_width=True)

    c5, c6 = st.columns(2)
    with c5:
        st.markdown('<div class="analysis-box"><b>📊 Análisis:</b> Busca vendedores en la zona inferior derecha: Generan mucho volumen (eje X) pero poca o negativa ganancia (eje Y). Suelen ser quienes abusan de los descuentos para llegar a cuotas de venta bruta.</div>', unsafe_allow_html=True)
    with c6:
        st.markdown('<div class="solution-box"><b>💡 Solución:</b> Modificar esquema de incentivos. Cambiar la comisión de "% sobre Venta Total" a "% sobre Margen Bruto". Esto alineará automáticamente al equipo comercial para defender el precio y cuidar la rentabilidad.</div>', unsafe_allow_html=True)

    st.markdown("---")

    # --- SECCIÓN INTERACTIVA: PREGUNTAS CLAVE ---
    st.subheader("🤖 Asistente de Decisión")
    
    # Pregunta dinámica basada en la selección
    if selected_region == "Todos":
        scope_text = "todo el negocio"
    else:
        scope_text = f"la región {selected_region}"

    user_question = st.selectbox(
        f"Pregunta al sistema sobre {scope_text}:",
        [
            "¿Cuál es la causa raíz principal de las pérdidas?",
            "¿Cuánto dinero recuperaría si elimino las ventas tóxicas?",
            "¿Qué producto específico debo revisar hoy?"
        ]
    )
    
    if user_question == "¿Cuál es la causa raíz principal de las pérdidas?":
        if not df_losses.empty:
            high_discount_losses = df_losses[df_losses['Discount'] > 0.15].shape[0]
            pct_high_disc = (high_discount_losses / df_losses.shape[0]) * 100
            st.info(f"🔎 **Diagnóstico:** El {pct_high_disc:.1f}% de las transacciones con pérdida tuvieron descuentos superiores al 15%. La causa raíz es una política de precios laxa que permite erosionar el margen excesivamente.")
        else:
            st.success("No hay suficientes datos de pérdidas para determinar una causa raíz.")

    elif user_question == "¿Cuánto dinero recuperaría si elimino las ventas tóxicas?":
        recovery = abs(total_loss_amount)
        st.success(f"💰 **Oportunidad:** Si hubieras evitado estas transacciones (o corregido su precio), tu balance final sería **${recovery:,.2f}** más alto en este periodo.")

    elif user_question == "¿Qué producto específico debo revisar hoy?":
        if not df_losses.empty:
            # Buscar el producto específico (no categoría) con más pérdidas
            df_losses['Product_ID_Str'] = df_losses['Product_ID'].astype(str) # Asegurar string para visualización
            worst_prod = df_losses.groupby('Product_ID_Str')['Gross_Profit'].sum().idxmin()
            prod_loss = df_losses.groupby('Product_ID_Str')['Gross_Profit'].sum().min()
            st.warning(f"⚠️ **Alerta:** Revisa urgentemente el **Producto ID: {worst_prod}**. Es el ítem individual que más dinero ha perdido (${prod_loss:,.2f}) en {scope_text}.")
        else:
            st.success("Todos los productos en esta selección son rentables.")