import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd
from urllib.parse import urljoin
from datetime import datetime
import io

# Configuración de la página
st.set_page_config(page_title="News Scraper Web", page_icon="🍷")

# Estilo personalizado (Color Vino)
st.markdown("""
    <style>
    .main { background-color: #f5f5f5; }
    h1 { color: #800000; }
    .stButton>button { background-color: #800000; color: white; border-radius: 5px; }
    </style>
    """, unsafe_allow_html=True)

st.title("🍷 Monitor de Noticias Pro")
st.markdown("Extrae todas las noticias y resalta lo que te interesa en segundos.")

# --- SIDEBAR (Entradas del usuario) ---
st.sidebar.header("Configuración")
urls_input = st.sidebar.text_area("1. Enlaces (uno por línea):", 
    "https://www.bbc.com/mundo\nhttps://elpais.com/mexico/", height=150)

keywords_input = st.sidebar.text_input("2. Palabras clave (comas):", "tecnología, educación, IA")

# --- LÓGICA DEL SCRAPER ---
def ejecutar_scraper(urls, keywords):
    resultados = []
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    for url in urls:
        try:
            r = requests.get(url, headers=headers, timeout=10)
            r.encoding = 'utf-8'
            soup = BeautifulSoup(r.text, "html.parser")
            
            for a in soup.find_all("a", href=True):
                titulo = a.get_text().strip()
                if len(titulo) < 25: continue
                
                interes = "NO"
                for palabra in keywords:
                    if palabra.lower() in titulo.lower():
                        interes = "SÍ"
                        break
                
                resultados.append({
                    "Interés": interes,
                    "Fuente": url,
                    "Noticia": titulo,
                    "Enlace": urljoin(url, a["href"])
                })
        except Exception as e:
            st.error(f"Error en {url}: {e}")
            
    return pd.DataFrame(resultados).drop_duplicates(subset=['Noticia'])

# --- INTERFAZ PRINCIPAL ---
if st.sidebar.button("🚀 Iniciar Escaneo"):
    urls = [u.strip() for u in urls_input.split('\n') if u.strip()]
    keywords = [k.strip() for k in keywords_input.split(',') if k.strip()]
    
    if not urls:
        st.warning("Por favor, añade al menos una URL.")
    else:
        with st.spinner('Escaneando sitios...'):
            df = ejecutar_scraper(urls, keywords)
            
            if not df.empty:
                # Ordenar para que el interés aparezca primero
                df = df.sort_values(by="Interés", ascending=False)
                
                # Resaltado visual en la web
                def highlight_si(val):
                    color = '#c6efce' if val == 'SÍ' else 'white'
                    return f'background-color: {color}'

                st.success(f"¡Listo! Se encontraron {len(df)} noticias.")
                
                # Mostrar tabla con estilo
                st.dataframe(df.style.applymap(highlight_si, subset=['Interés']), use_container_width=True)

                # --- BOTONES DE DESCARGA ---
                col1, col2 = st.columns(2)
                
                # Preparar Excel en memoria
                buffer = io.BytesIO()
                with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                    df.to_excel(writer, index=False, sheet_name='Noticias')
                
                col1.download_button(
                    label="📊 Descargar Excel",
                    data=buffer.getvalue(),
                    file_name=f"Reporte_{datetime.now().strftime('%Y%m%d')}.xlsx",
                    mime="application/vnd.ms-excel"
                )

                # Preparar HTML en memoria
                html_data = df.to_html(render_links=True, index=False, escape=False)
                col2.download_button(
                    label="🌐 Descargar Reporte HTML",
                    data=html_data,
                    file_name="reporte.html",
                    mime="text/html"
                )
            else:
                st.info("No se encontraron noticias.")