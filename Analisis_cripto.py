import streamlit as st
# --- PARTE 1: LAS HERRAMIENTAS ---
import yfinance as yf # Conecta con Yahoo Finance para datos en vivo
import pandas as pd # Organiza la información en tablas

# --- PARTE 2: DESCARGA DE DATOS (Elemento 1 del concurso) ---
# Descargamos Bitcoin en dólares desde inicios de 2026
moneda = "BTC-USD"

# --- PARTE 3: CÁLCULOS FINANCIEROS (Elemento 2 del concurso) ---
datos = yf.download(moneda, start="2026-01-01")
# Calculamos cuánto cambia el precio día tras día (Rendimientos)
datos['Rendimiento'] = datos['Close'].pct_change() # (pct_change):Se crea el (Gráfico de rendimientos).
#Es la base para que se pueda definir si el "fondo de inversión" es rentable o no.

# --- PARTE 4: RESULTADOS ---
print(f"--- Análisis de {moneda} ---")
# Muestra las primeras filas para verificar que todo está bien
print(datos.head()) # (datos.head()): Es tu control de calidad.
# Te asegura que la tabla tiene las columnas de fecha, apertura,
# cierre y el nuevo cálculo de rendimiento que hiciste.

# --- PARTE 5: MÉTRICAS DE RIESGO (Puntos 4 y 5 de la guía) ---
# 1. Volatilidad: Qué tanto "salta" el precio.
# Usamos la desviación estándar de los rendimientos.
volatilidad = datos['Rendimiento'].std()
print(f"Volatilidad diaria: {volatilidad:.4f}")

# 2. Maximum Drawdown (MDD): La caída más fuerte.
# Primero calculamos los picos (el valor más alto alcanzado hasta ese día)
picos = datos['Close'].cummax()
# Calculamos la caída desde ese pico
caidas = (datos['Close'] - picos) / picos
# Calculas el valor mínimo (esto genera una "lista" interna)
mdd_valor = caidas.min()
# EXTRAES EL NÚMERO (Esta es la línea que te falta)
mdd_final = mdd_valor.iloc[0] if hasattr(mdd_valor, 'iloc') else mdd_valor 
print(f"Máxima caída histórica (MDD): {mdd_final:.4f}")   

# --- PARTE 6: ELEMENTO PROPIO DEL MERCADO CRIPTO (Punto 9 de la guía) ---
# Una característica cripto es que el mercado no cierra los fines de semana.
# Vamos a ver cuántos días hubo pérdidas mayores al 3%
dias_caida_fuerte = datos[datos['Rendimiento'] < -0.03].shape[0]
print(f"Días con caídas mayores al 3%: {dias_caida_fuerte}")

# --- LIMPIEZA PARA EL GRÁFICO (Punto clave) ---
# Esta línea arregla los nombres de las columnas para que Plotly las encuentre
datos.columns = [col[0] if isinstance(col, tuple) else col for col in datos.columns]

# --- PARTE 7: VISUALIZACIÓN (Elemento 1 de la guía) ---
import plotly.express as px # Herramienta para gráficos profesionales

# Creamos el gráfico de precios de cierre
fig = px.line(datos, x=datos.index, y='Close', 
              title=f'Evolución del Precio Histórico de {moneda}')

# Mostramos el gráfico
# Guardamos el gráfico en un archivo real que puedes abrir en tu navegador
fig.write_html("grafico_bitcoin.html")

# 8. Tabla de datos (Para que vean la transparencia)
if st.checkbox("Mostrar tabla de datos crudos"):
    st.write(datos.tail(10))

# --- ESTRATEGIA DE TRADING (Elemento 7 de la guía) ---
# Calculamos un promedio móvil de 20 días para detectar tendencias
datos['SMA_20'] = datos['Close'].rolling(window=20).mean()

# Determinamos la señal actual
ultimo_precio = datos['Close'].iloc[-1]
ultimo_sma = datos['SMA_20'].iloc[-1]

if ultimo_precio > ultimo_sma:
    accion = "COMPRAR"
    color_alerta = "success" 
    emoji = "🚀"
else:
    accion = "VENDER"
    color_alerta = "error"   
    emoji = "⚠️"

# --- INTERFAZ DINÁMICA ---
st.markdown(f"### 🎯 Recomendación de Estrategia")

if ultimo_precio > ultimo_sma:
    # Usamos st.success para el color verde de IQ Option
    st.success(f"🚀 **SEÑAL DE COMPRA ACTIVADA** | Tendencia Alcista detectada")
else:
    # Usamos st.error para el color rojo de advertencia
    st.error(f"⚠️ **SEÑAL DE VENTA ACTIVADA** | Tendencia Bajista detectada")

# Muestra el valor exacto para darle credibilidad ante el jurado
st.info(f"Precio Actual: ${ultimo_precio:,.2f} | Promedio (SMA 20): ${ultimo_sma:,.2f}")