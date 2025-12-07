📉 **Auditoría de Rentabilidad y Fugas (Streamlit Dashboard)**
Este proyecto es una herramienta de Análisis Forense de Ventas construida con Python y Streamlit. Su objetivo principal es auditar transacciones comerciales para identificar "ventas tóxicas" (donde el costo supera al ingreso), detectar fugas de dinero por descuentos excesivos y evaluar la rentabilidad real de la fuerza de ventas.

👁️ **Vista Previa**

![demo del dashboard](auditview.gif)


📋 **Características Principales**
Detección de Pérdidas (Banderas Rojas): Identifica automáticamente transacciones con margen negativo.

KPIs Financieros: Calcula en tiempo real la pérdida neta, transacciones tóxicas y costo hundido.

La "Zona de la Muerte": Visualización interactiva (Scatter Plot) que relaciona Descuentos vs. Margen para detectar abusos en la política de precios.

Análisis de Fuerza de Ventas: Matriz de desempeño para diferenciar vendedores que generan valor real de aquellos que solo mueven volumen a costa de la rentabilidad.

Asistente de Decisión: Módulo interactivo que sugiere causas raíz y soluciones basadas en los datos seleccionados.

Filtrado Regional: Capacidad de auditar el negocio completo o regiones específicas.

🛠️ **Requisitos Previos**
Para ejecutar este dashboard, necesitas tener instalado Python (versión 3.8 o superior) y las siguientes librerías:

streamlit

pandas

plotly

Puedes instalarlas ejecutando:

Bash

pip install streamlit pandas plotly

📂 **Estructura de Datos Requerida (sales_data.csv)**
El script espera encontrar un archivo llamado sales_data.csv en el mismo directorio. Este archivo debe contener las siguientes columnas para que los cálculos financieros funcionen correctamente:

Nombre de Columna,Tipo de Dato,Descripción
Sale_Date,Fecha (String/Date),Fecha de la transacción.
Region,String,"Región geográfica de la venta (ej. Norte, Sur)."
Sales_Rep,String,Nombre del vendedor.
Product_ID,String/Int,Identificador único del producto.
Product_Category,String,"Categoría del producto (ej. Electrónica, Muebles)."
Quantity_Sold,Int,Cantidad de unidades vendidas.
Unit_Cost,Float,Costo unitario real del producto.
Sales_Amount,Float,Precio total de venta facturado.
Discount,Float,"Porcentaje de descuento aplicado (en decimal, ej. 0.15)."

Nota: Si el archivo sales_data.csv no se encuentra, la aplicación mostrará un mensaje de error solicitándolo.

🚀 **Instalación y Ejecución**
Clona este repositorio o descarga el archivo sales.py.

Asegúrate de tener tu archivo de datos sales_data.csv en la misma carpeta.

Abre tu terminal o línea de comandos.

Ejecuta la aplicación con Streamlit:

Bash

streamlit run sales.py
El dashboard se abrirá automáticamente en tu navegador predeterminado (usualmente en http://localhost:8501).

🧠 **Lógica de Negocio**
El sistema realiza los siguientes cálculos automáticos al cargar los datos:

Costo Real (COGS): Unit_Cost * Quantity_Sold

Margen Bruto: Sales_Amount - Total_Cost_Real

Clasificación de Severidad:

Crítica: Margen negativo inferior al -10%.

Leve: Margen negativo entre -10% y 0%.

Rentable: Margen positivo.

🎨 **Personalización**
El script incluye una sección de CSS Personalizado al inicio (st.markdown) que define los estilos de las tarjetas de métricas (.metric-card), cajas de solución (.solution-box) y cajas de análisis (.analysis-box). Puedes editar estos colores hexadecimales directamente en el código para adaptarlos a tu imagen corporativa.

📄 **Licencia**
Este proyecto es de uso libre para fines educativos y de auditoría interna.
_Desarrollado con Streamlit y Plotly_

Desarrollado con Streamlit y Plotly
