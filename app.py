import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path
from datetime import datetime
import base64
import unicodedata
import requests

# Configuracion de pagina sin emojis
st.set_page_config(page_title="Proyecto Plantae - Agroecologia y Regeneracion", layout="wide")

# CSS personalizado para un diseño moderno, siempre en Light Mode
css = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;700&family=Playfair+Display:wght@700&display=swap');

    /* Forzar Light Mode con Paleta Nature Premium */
    :root {
        --primary-color: #3d5a35;
        --background-color: #fcf9f2;
        --secondary-background-color: #ffffff;
        --text-color: #263221;
        --accent-color: #a4ac86;
    }

    .stApp {
        background-color: #fcf9f2;
        color: #263221;
        font-family: 'Outfit', sans-serif;
    }
    
    /* Encabezados modernos */
    h1, h2, h3 {
        color: #1b2e1b !important;
        font-family: 'Playfair Display', serif;
        font-weight: 700;
        letter-spacing: -0.5px;
    }

    /* Tabs Elegantes */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background-color: #f0f2e8;
        padding: 6px;
        border-radius: 12px;
        margin-bottom: 20px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 40px;
        background-color: transparent;
        border-radius: 8px;
        padding: 0px 20px;
        color: #5a6a4e;
        font-weight: 400;
        border: none;
        transition: all 0.2s ease-in-out;
    }
    .stTabs [aria-selected="true"] {
        background-color: #ffffff !important;
        color: #3d5a35 !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 10px rgba(0,0,0,0.05);
    }
    .stTabs [data-baseweb="tab"]:hover {
        background-color: rgba(255,255,255,0.5);
        color: #3d5a35;
    }

    /* Tarjetas de plantas mejoradas */
    .plant-card {
        background-color: #ffffff;
        border-radius: 15px;
        padding: 24px;
        box-shadow: 0 10px 25px rgba(0,0,0,0.05);
        border: 1px solid #e1e8dc;
        margin-bottom: 25px;
    }
    .plant-title {
        font-size: 1.8rem;
        color: #1b2e1b;
        margin-bottom: 5px;
    }
    .plant-scientific {
        font-size: 1.1rem;
        color: #6b8e23;
        font-style: italic;
        margin-bottom: 20px;
    }

    /* Banner con Texto Superpuesto */
    .banner-overlay {
        position: relative;
        width: 100%;
        min-height: 150px;
        background-size: cover;
        background-position: center;
        border-radius: 15px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 25px;
        overflow: hidden;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    .banner-overlay::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0; bottom: 0;
        background: rgba(0, 0, 0, 0.25); /* Capa oscura para legibilidad */
    }
    .banner-title {
        position: relative;
        color: white !important;
        font-family: 'Playfair Display', serif;
        font-weight: bold;
        text-align: center;
        padding: 20px;
        text-shadow: 2px 2px 10px rgba(0,0,0,0.7);
        font-size: calc(1.4rem + 1.8vw); /* Tipografia fluida */
        line-height: 1.1;
        margin: 0;
    }

    /* Detalles de planta */
    .plant-detail {
        margin-bottom: 8px;
        line-height: 1.5;
    }
    .plant-detail strong {
        color: #1b2e1b;
    }

    /* Footer Moderno */
    .footer {
        text-align: center;
        padding: 40px 20px;
        margin-top: 60px;
        border-top: 1px solid #e1e8dc;
        color: #556b2f;
        font-size: 0.95rem;
    }
    .footer a {
        color: #4a6345;
        text-decoration: none;
        font-weight: bold;
    }

    /* Contenedores de colaboracion */
    .collab-container {
        background-color: #ffffff;
        border: 1.5px solid #d1d9cc;
        border-left: 6px solid #4a6345;
        padding: 30px;
        border-radius: 12px;
        margin: 20px 0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.03);
    }
    .collab-title {
        font-size: 1.3rem;
        font-weight: bold;
        color: #384a34;
        margin-bottom: 10px;
    }
    .collab-text {
        font-size: 1.1rem;
        color: #2c3e2e;
        line-height: 1.6;
    }
</style>
"""
st.markdown(css, unsafe_allow_html=True)

DB_PATH = "db/base_plantas_agroecologia.sqlite"

def get_connection():
    return sqlite3.connect(DB_PATH)

def render_header():
    banner_path = Path("images/banner_horizontal.png")
    logo_path = Path("images/logo_livlin.png")
    
    if banner_path.exists():
        with open(banner_path, "rb") as f:
            data = f.read()
            encoded = base64.b64encode(data).decode()
        
        st.markdown(f"""
            <div class="banner-overlay" style="background-image: url('data:image/png;base64,{encoded}');">
                <h1 class="banner-title">Proyecto Plantae</h1>
            </div>
        """, unsafe_allow_html=True)
        
    # Introduccion
    with st.expander("Sobre Proyecto Plantae"):
        st.markdown("""
        **Proyecto Plantae** es una herramienta de consulta avanzada diseñada para centralizar y democratizar el acceso a conocimientos criticos sobre **agroecologia, regeneracion y agroforesteria**. Al integrar multiples bases de datos confiables —desde registros cientificos y manuales de salud hasta sabidurias comunitarias locales— permitimos que agricultores, huerteros y regeneradores tomen decisiones informadas basadas en evidencia y tradicion.
        
        **¿Como sacarle el maximo provecho a Proyecto Plantae?**
        - **Buscador Inteligente**: No te limites a buscar nombres. Prueba buscando por **funciones o sintomas** (ej: *'heridas'*, *'nitrogeno'*, *'sombra'*, *'insectos'*). El sistema rastreara esa caracteristica en todas nuestras bases de datos para sugerirte la planta adecuada.
        - **Exploracion por Categorias**: Navega por las pestañas inferiores para obtener listados tecnicos sobre calendarios de siembra, plantas medicinales certificadas, fijadores de nutrientes y sistemas de proteccion de cultivos.
        - **Fichas Detalladas**: Al seleccionar una planta, podras ver toda la informacion consolidada de diferentes fuentes y acceder a una busqueda directa en Wikipedia para profundizar en su botanica.
        """)
        
        st.markdown("""
        <div class="collab-container">
            <div class="collab-title">¡Proyecto Abierto a Colaboracion!</div>
            <div class="collab-text">
                Este es un proyecto vivo que crece gracias al aporte de personas y organizaciones que comparten sus conocimientos y experiencias. 
                Invitamos formalmente a comunidades y expertos a enriquecer esta base de datos.<br><br>
                Si deseas colaborar, escribenos a traves de <a href="https://www.livlin.cl" target="_blank">www.livlin.cl</a>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if logo_path.exists():
            st.image(str(logo_path), width=80)
    st.markdown("---")

def get_wikipedia_image(title):
    """Obtiene la URL de la imagen original de un articulo de Wikipedia (ES o EN)."""
    if not title or title == "Desconocido": return None
    
    for lang in ["es", "en"]:
        url = f"https://{lang}.wikipedia.org/w/api.php"
        params = {
            "action": "query",
            "prop": "pageimages",
            "format": "json",
            "piprop": "original",
            "titles": title,
            "redirects": 1
        }
        try:
            response = requests.get(url, params=params, timeout=5).json()
            pages = response.get("query", {}).get("pages", {})
            for pg in pages.values():
                if "original" in pg:
                    return pg["original"]["source"]
        except Exception:
            continue
    return None

def normalize_string(s):
    if not s: return ""
    s = str(s).lower().strip()
    # Eliminar acentos
    s = ''.join(c for c in unicodedata.normalize('NFD', s)
                if unicodedata.category(c) != 'Mn')
    return s

def get_plant_ficha(id_planta):
    conn = get_connection()
    tablas = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()
    tablas = [t[0] for t in tablas]
    
    ficha = {}
    for tabla in tablas:
        try:
            columnas = [col[1] for col in conn.execute(f"PRAGMA table_info(\"{tabla}\")")]
            if "id_planta" in columnas:
                query = f"SELECT * FROM \"{tabla}\" WHERE id_planta = ?"
                rows = conn.execute(query, (id_planta,)).fetchall()
                if rows:
                    ficha[tabla] = [dict(zip(columnas, row)) for row in rows]
        except Exception:
            continue
    conn.close()
    return ficha

def search_plants(query_text):
    query_norm = normalize_string(query_text)
    if not query_norm: return []
    
    conn = get_connection()
    tablas = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()
    tablas = [t[0] for t in tablas]

    coincidencias = {}
    for tabla in tablas:
        try:
            columnas = [col[1] for col in conn.execute(f"PRAGMA table_info(\"{tabla}\")")]
            if "id_planta" in columnas:
                # Traemos todos los datos de la tabla para buscar en todas las columnas
                q = f"SELECT * FROM \"{tabla}\""
                df_tabla = pd.read_sql_query(q, conn)
                
                # Buscamos en todas las columnas
                for idx, row in df_tabla.iterrows():
                    match_found = False
                    # Revisar cada celda de la fila
                    for col in df_tabla.columns:
                        val_norm = normalize_string(row[col])
                        if query_norm in val_norm:
                            match_found = True
                            break
                    
                    if match_found:
                        cid = str(row["id_planta"])
                        # Intentamos obtener nombres para mostrar en el buscador
                        nom_com = row.get("nombre_comun", "Planta")
                        nom_cie = row.get("nombre_cientifico", "Desconocido")
                        
                        if cid not in coincidencias:
                            coincidencias[cid] = {
                                "nombre_comun": nom_com,
                                "nombre_cientifico": nom_cie,
                                "id_planta": cid
                            }
        except Exception:
            continue
    conn.close()
    
    # Ordenar resultados: exactos en nombre primero, luego por nombre
    res_list = list(coincidencias.values())
    res_list.sort(key=lambda x: (normalize_string(x['nombre_comun']) != query_norm, x['nombre_comun']))
    
    return res_list

# --- Fuentes de Informacion (Snippets) ---
FUENTES_TEXTOS = {
    "medicinales": "**Fuente:** *103 hierbas medicinales reconocidas por el Ministerio de Salud de Chile.* Recopila especies certificadas (DS N°3/2010). [Mas info](https://fucoa.cl/publicaciones/hierbas_medicinales/)",
    "siembra": "**Fuente:** *Calendario de siembra para diversos cultivos en Chile.* Informacion sobre epocas, metodos y distancias. [Mas info](https://es.scribd.com/document/529720345/CALENDARIO-DE-SIEMBRAS-EN-CHILE)",
    "bosquimanxs": "**Fuente:** *Bosquimanxs: una guia para la regeneracion de los tejidos de la Tierra.* Regeneracion y ayuda mutua. [Mas info](https://es.scribd.com/document/452579274/Bosquimanxs-una-guia-para-la-regeneracion-de-los-tejidos-de-la-Tierra)",
    "comunitarias": "**Fuente:** *Bases de datos Aucca y MAU.* Proyecto Casa de Semillas 2025. Nombres comunes y variabilidad local."
}

def show_plant_ficha_ui(id_planta):
    ficha = get_plant_ficha(id_planta)
    if not ficha:
        st.warning("No se encontraron detalles para esta planta.")
        return

    base_info = None
    if "plantas_base" in ficha and len(ficha["plantas_base"]) > 0:
        base_info = ficha["plantas_base"][0]
    
    nom_comun = "Desconocido"
    nom_cien = base_info["nombre_cientifico"] if base_info and "nombre_cientifico" in base_info else "Desconocido"
    
    for t, rows in ficha.items():
        if rows and "nombre_comun" in rows[0] and rows[0]["nombre_comun"]:
            nom_comun = rows[0]["nombre_comun"]
            break
            
    # Intentar obtener imagen de Wikipedia
    img_url = get_wikipedia_image(nom_cien)
    if not img_url:
        img_url = get_wikipedia_image(nom_comun)

    st.markdown(f"""
    <div class="plant-card">
        <div class="plant-title">{nom_comun}</div>
        <div class="plant-scientific">{nom_cien}</div>
    </div>
    """, unsafe_allow_html=True)

    if img_url:
        st.image(img_url, use_container_width=True)
        st.markdown(f"<p style='font-size: 0.85rem; color: #5a6a4e; margin-top: -10px; margin-bottom: 25px;'><i>Imagen via <a href='https://es.wikipedia.org/wiki/{nom_cien.replace(' ', '_')}' target='_blank'>Wikipedia</a></i></p>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    fuentes_detectadas = set()
    
    for tabla, filas in ficha.items():
        if tabla == "plantas_base": continue
        
        # Detectar fuente para el pie de pagina
        if "medicinales" in tabla: fuentes_detectadas.add(FUENTES_TEXTOS["medicinales"])
        elif "calendario" in tabla: fuentes_detectadas.add(FUENTES_TEXTOS["siembra"])
        elif "bosquimanxs" in tabla: fuentes_detectadas.add(FUENTES_TEXTOS["bosquimanxs"])
        elif "aucca" in tabla or "mau" in tabla: fuentes_detectadas.add(FUENTES_TEXTOS["comunitarias"])
        
        nombre_tabla_limpio = tabla.replace("tablas_bosquimanxs__", "").replace("103_plantas_medicinales__plantas", "Uso Medicinal").replace("calendario_siembra_completo_zona_central__calendario", "Calendario de Siembra").replace("__", " ").replace("_", " ").title()
            
        with st.expander(nombre_tabla_limpio, expanded=True):
            for i, fila in enumerate(filas):
                for k, v in fila.items():
                    if k not in ["id_planta", "fuente", "nombre_comun", "nombre_cientifico", "codigo", "index"] and v and str(v).strip() != "" and str(v).strip().lower() != "nan":
                        key_clean = k.replace("_", " ").title()
                        st.markdown(f"<div class='plant-detail'><strong>{key_clean}:</strong> {v}</div>", unsafe_allow_html=True)
                if i < len(filas) - 1:
                    st.markdown("<hr>", unsafe_allow_html=True)
    
    # Fuentes al final de la ficha
    if fuentes_detectadas:
        st.markdown("---")
        st.markdown("#### Fuentes de esta informacion:")
        for f in fuentes_detectadas:
            st.markdown(f"- {f}", unsafe_allow_html=True)
    
    # Boton de Wikipedia al final
    if nom_cien and nom_cien != "Desconocido":
        st.markdown("---")
        st.markdown("### ¿Quieres saber mas?")
        wiki_url = f"https://es.wikipedia.org/wiki/Special:Search?search={nom_cien.replace(' ', '+')}"
        st.link_button(f"Buscar {nom_cien} en Wikipedia", wiki_url, use_container_width=True)

def fetch_table_data(table_name):
    conn = get_connection()
    try:
        df = pd.read_sql_query(f"SELECT * FROM \"{table_name}\"", conn)
        # Limpiar columnas no utiles
        cols_to_drop = [c for c in ["fuente", "codigo", "index"] if c in df.columns]
        df = df.drop(columns=cols_to_drop)
        return df
    except Exception as e:
        st.error(f"Error cargando tabla {table_name}: {e}")
        return pd.DataFrame()
    finally:
        conn.close()

def main():
    render_header()
    
    opciones_menu = [
        "Buscador",
        "Medicinales",
        "Siembra",
        "Nitrogeno",
        "Frutales",
        "Cobertura",
        "Acumuladores",
        "Fauna",
        "Pestes",
        "Fuentes y Colaboracion"
    ]
    
    # Navegacion por pestañas en el area principal
    tabs = st.tabs(opciones_menu)
    
    with tabs[0]:
        st.subheader("Buscador Global Inteligente")
        st.markdown("Busca por nombre, funcion, uso medicinal o cualquier caracteristica (ej: *'heridas'*, *'nitrogeno'*, *'romero'*).")
        nombre_global = st.text_input("Ingresa tu busqueda aqui:", key="global_search_input")
        
        if nombre_global:
            resultados = search_plants(nombre_global)
            if resultados:
                if len(resultados) > 1:
                    st.markdown(f"Se encontraron **{len(resultados)}** coincidencias:")
                    df_res = pd.DataFrame(resultados).drop(columns=["id_planta"])
                    df_res.columns = ["Nombre Comun", "Nombre Cientifico"]
                    st.dataframe(df_res, use_container_width=True)
                
                opciones = [f"{d['nombre_comun']} (Cientifico: {d['nombre_cientifico']}) | ID: {d['id_planta']}" for d in resultados]
                planta_seleccionada = st.selectbox("Selecciona la planta especifica para ver su ficha completa:", opciones, index=0, key="global_search_select")
                
                id_planta = planta_seleccionada.split("ID: ")[-1].strip()
                st.markdown("---")
                show_plant_ficha_ui(id_planta)
            else:
                st.info("No se encontraron coincidencias en el buscador global.")

    with tabs[1]:
        st.subheader("Plantas Medicinales")
        with st.expander("¿Por que es importante?"):
            st.markdown("El uso de hierbas medicinales es patrimonio cultural y sanitario de Chile.")
        st.markdown(FUENTES_TEXTOS["medicinales"])
        df = fetch_table_data("103_plantas_medicinales__plantas")
        if not df.empty:
            med_search = st.text_input("Filtrar por nombre o efecto:", key="med_filter")
            if med_search:
                s_norm = normalize_string(med_search)
                mask = df.astype(str).apply(lambda x: x.map(normalize_string).str.contains(s_norm, na=False)).any(axis=1)
                df = df[mask]
            st.dataframe(df, use_container_width=True)
            
            opciones = [f"{r.get('nombre_comun', 'Planta')} ({r.get('nombre_cientifico', 'N/A')}) | ID: {r.get('id_planta', '')}" for _, r in df.iterrows()]
            if opciones:
                sel = st.selectbox("Ver ficha detallada:", ["---"] + opciones, key="med_select")
                if sel != "---":
                    show_plant_ficha_ui(sel.split("ID: ")[-1].strip())
            
    with tabs[2]:
        st.subheader("Calendario de Siembra")
        with st.expander("¿Como usar este calendario?"):
            st.markdown("Planifica segun el clima de la zona central de Chile.")
        st.markdown(FUENTES_TEXTOS["siembra"])
        df_siembra = fetch_table_data("calendario_siembra_completo_zona_central__calendario")
        if not df_siembra.empty:
            # Filtro de Mes
            meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre", "Todo el año"]
            mes_actual = meses[datetime.now().month - 1]
            mes_sel = st.selectbox("Selecciona un mes para sembrar:", meses, index=meses.index(mes_actual), key="siembra_mes_in")
            
            # Aplicar filtros
            filtered_df = df_siembra.copy()
            
            # 1. Filtro por Mes (si no es Todo el año)
            if mes_sel != "Todo el año":
                mes_norm = normalize_string(mes_sel)
                if "mes siembra" in filtered_df.columns:
                    # Buscamos el mes o 'todo el año' en la columna mes siembra
                    filtered_df = filtered_df[
                        filtered_df["mes siembra"].astype(str).apply(normalize_string).str.contains(mes_norm, na=False) |
                        filtered_df["mes siembra"].astype(str).apply(normalize_string).str.contains("todo el a", na=False)
                    ]
                
            st.dataframe(filtered_df, use_container_width=True)
            
            # Seleccion para ficha
            opciones = [f"{r.get('nombre_comun', 'Cultivo')} ({r.get('nombre_cientifico', 'N/A')}) | ID: {r.get('id_planta', '')}" for _, r in filtered_df.iterrows()]
            if opciones:
                sel = st.selectbox("Ver ficha detallada:", ["---"] + opciones, key="siembra_select_in")
                if sel != "---":
                    show_plant_ficha_ui(sel.split("ID: ")[-1].strip())
            elif not df_siembra.empty:
                st.info("No hay resultados para esta combinacion de mes y busqueda.")
                
    with tabs[3]:
        st.subheader("Fijadoras de Nitrogeno")
        with st.expander("¿Que es un fijador?"):
            st.markdown("Capturan nitrogeno del aire para fertilizar el suelo naturalmente.")
        st.markdown(FUENTES_TEXTOS["bosquimanxs"])
        df = fetch_table_data("tablas_bosquimanxs__fijadores_nitrogeno")
        if not df.empty:
            s_search = st.text_input("Filtrar fijadores:", key="n_filter")
            if s_search:
                s_norm = normalize_string(s_search)
                mask = df.astype(str).apply(lambda x: x.map(normalize_string).str.contains(s_norm, na=False)).any(axis=1)
                df = df[mask]
            st.dataframe(df, use_container_width=True)
            
            opciones = [f"{r.get('nombre_comun', 'Planta')} ({r.get('nombre_cientifico', 'N/A')}) | ID: {r.get('id_planta', '')}" for _, r in df.iterrows()]
            if opciones:
                sel = st.selectbox("Ver ficha detallada:", ["---"] + opciones, key="n_select")
                if sel != "---":
                    show_plant_ficha_ui(sel.split("ID: ")[-1].strip())
            
    with tabs[4]:
        st.subheader("Frutales")
        with st.expander("Agroforesteria"):
            st.markdown("Arboles y arbustos para alimento y microclimas.")
        st.markdown(FUENTES_TEXTOS["bosquimanxs"])
        df = fetch_table_data("tablas_bosquimanxs__frutales")
        if not df.empty:
            s_search = st.text_input("Filtrar frutales:", key="f_filter")
            if s_search:
                s_norm = normalize_string(s_search)
                mask = df.astype(str).apply(lambda x: x.map(normalize_string).str.contains(s_norm, na=False)).any(axis=1)
                df = df[mask]
            st.dataframe(df, use_container_width=True)
            
            opciones = [f"{r.get('nombre_comun', 'Frutal')} ({r.get('nombre_cientifico', 'N/A')}) | ID: {r.get('id_planta', '')}" for _, r in df.iterrows()]
            if opciones:
                sel = st.selectbox("Ver ficha detallada:", ["---"] + opciones, key="f_select")
                if sel != "---":
                    show_plant_ficha_ui(sel.split("ID: ")[-1].strip())
            
    with tabs[5]:
        st.subheader("Cobertura de Suelo")
        with st.expander("Piel del suelo"):
            st.markdown("Proteccion contra erosion y humedad.")
        st.markdown(FUENTES_TEXTOS["bosquimanxs"])
        df = fetch_table_data("tablas_bosquimanxs__cobertura_suelo")
        if not df.empty:
            s_search = st.text_input("Filtrar coberturas:", key="c_filter")
            if s_search:
                s_norm = normalize_string(s_search)
                mask = df.astype(str).apply(lambda x: x.map(normalize_string).str.contains(s_norm, na=False)).any(axis=1)
                df = df[mask]
            st.dataframe(df, use_container_width=True)
            
            opciones = [f"{r.get('nombre_comun', 'Planta')} ({r.get('nombre_cientifico', 'N/A')}) | ID: {r.get('id_planta', '')}" for _, r in df.iterrows()]
            if opciones:
                sel = st.selectbox("Ver ficha detallada:", ["---"] + opciones, key="c_select")
                if sel != "---":
                    show_plant_ficha_ui(sel.split("ID: ")[-1].strip())
            
    with tabs[6]:
        st.subheader("Acumuladores Dinamicos")
        with st.expander("Bomba de fertilidad"):
            st.markdown("Mina nutrientes de las capas profundas.")
        st.markdown(FUENTES_TEXTOS["bosquimanxs"])
        df = fetch_table_data("tablas_bosquimanxs__acumulador_dinamico")
        if not df.empty:
            s_search = st.text_input("Filtrar acumuladores:", key="a_filter")
            if s_search:
                s_norm = normalize_string(s_search)
                mask = df.astype(str).apply(lambda x: x.map(normalize_string).str.contains(s_norm, na=False)).any(axis=1)
                df = df[mask]
            st.dataframe(df, use_container_width=True)
            
            opciones = [f"{r.get('nombre_comun', 'Planta')} ({r.get('nombre_cientifico', 'N/A')}) | ID: {r.get('id_planta', '')}" for _, r in df.iterrows()]
            if opciones:
                sel = st.selectbox("Ver ficha detallada:", ["---"] + opciones, key="a_select")
                if sel != "---":
                    show_plant_ficha_ui(sel.split("ID: ")[-1].strip())
            
    with tabs[7]:
        st.subheader("Biodiversidad")
        with st.expander("Equilibrio"):
            st.markdown("Habitat para polinizadores y controladores biologicos.")
        st.markdown(FUENTES_TEXTOS["bosquimanxs"])
        df = fetch_table_data("tablas_bosquimanxs__comida_refugio")
        if not df.empty:
            s_search = st.text_input("Filtrar especies:", key="b_filter")
            if s_search:
                s_norm = normalize_string(s_search)
                mask = df.astype(str).apply(lambda x: x.map(normalize_string).str.contains(s_norm, na=False)).any(axis=1)
                df = df[mask]
            st.dataframe(df, use_container_width=True)
            
            opciones = [f"{r.get('nombre_comun', 'Especie')} ({r.get('nombre_cientifico', 'N/A')}) | ID: {r.get('id_planta', '')}" for _, r in df.iterrows()]
            if opciones:
                sel = st.selectbox("Ver ficha detallada:", ["---"] + opciones, key="b_select")
                if sel != "---":
                    show_plant_ficha_ui(sel.split("ID: ")[-1].strip())
            
    with tabs[8]:
        st.subheader("Plantas Confusoras de Pestes")
        with st.expander("¿Como funcionan las confusoras?"):
            st.markdown("""
            Estas plantas emiten olores fuertes o tienen colores que desorientan a los insectos dañinos, protegiendo a los cultivos principales. 
            Es una tecnica de manejo biologico que evita el uso de pesticidas toxicos.
            """)
        st.markdown(FUENTES_TEXTOS["bosquimanxs"])
        df = fetch_table_data("tablas_bosquimanxs__plantas_confusoras_pestes")
        if not df.empty:
            s_filter = st.text_input("Filtrar confusoras:", key="p_filter")
            if s_filter:
                s_norm = normalize_string(s_filter)
                mask = df.astype(str).apply(lambda x: x.map(normalize_string).str.contains(s_norm, na=False)).any(axis=1)
                df = df[mask]
            st.dataframe(df, use_container_width=True)
            
            opciones = [f"{r.get('nombre_comun', 'Planta')} ({r.get('nombre_cientifico', 'N/A')}) | ID: {r.get('id_planta', '')}" for _, r in df.iterrows()]
            if opciones:
                sel = st.selectbox("Ver ficha detallada:", ["---"] + opciones, key="p_select")
                if sel != "---":
                    show_plant_ficha_ui(sel.split("ID: ")[-1].strip())

    with tabs[9]:
        st.subheader("Fuentes de Informacion y Colaboracion")
        
        st.markdown("""
        ### Nuestros Valores
        El valor fundamental de este proyecto es brindar **claridad sobre la informacion agroecologica disponible**, consolidando fuentes confiables en una sola herramienta de acceso rapido. Creemos en el conocimiento abierto y en la colaboracion para regenerar nuestros ecosistemas.
        
        ---
        
        ### Fuentes de Datos
        
        **1. Plantas Medicinales**
        *103 hierbas medicinales reconocidas por el Ministerio de Salud de Chile.* Este compendio recopila especies certificadas (DS N°3/2010) con sus usos tradicionales, efectos y precauciones. Editado por FUCOA como patrimonio cultural y sanitario.
        - [Enlace a la publicacion original](https://fucoa.cl/publicaciones/hierbas_medicinales/)
        
        **2. Regeneracion y Guia Bosquimanxs**
        *Bosquimanxs: una guia para la regeneracion de los tejidos de la Tierra.* Un documento que promueve la regeneracion de la tierra, la interconexion de todas las formas de vida y practicas inspiradas en la ayuda mutua y el respeto por el territorio.
        - [Enlace en Scribd](https://es.scribd.com/document/452579274/Bosquimanxs-una-guia-para-la-regeneracion-de-los-tejidos-de-la-Tierra)
        
        **3. Calendario de Siembra en Chile**
        Informacion clave sobre epocas, metodos, profundidad y distancias para mas de 30 cultivos comunes en el territorio nacional.
        - [Enlace en Scribd](https://es.scribd.com/document/529720345/CALENDARIO-DE-SIEMBRAS-EN-CHILE)
        
        **4. Registros Comunitarios (Aucca y MAU)**
        Bases de datos de *Aucca Centro Ecopedagogico (Cuaderno del Chalo)* y *MAU (Movimiento Agricultura Urbana)*, Proyecto Casa de Semillas 2025.
        Estas fuentes son invaluables por su riqueza en **nombres comunes**, agregando variabilidad y sabiduria local a las busquedas.
        
        ---
        
        <div class="collab-container">
            <div class="collab-title">¡Sumate a compartir tus conocimientos!</div>
            <div class="collab-text">
                Este proyecto busca centralizar informacion de fuentes confiables para un acceso rapido y comunitario. 
                Es un <strong>espacio abierto</strong> a ser mejorado a traves de la colaboracion de personas y organizaciones 
                que quieran aportar sus saberes y experiencias para fortalecer esta red.<br><br>
                Si tienes intencion de participar, comunicate con el equipo de <strong>livlin</strong> manifestando tu propuesta a traves de nuestro sitio web:<br>
                <a href="https://www.livlin.cl" target="_blank" style="font-weight: bold; color: #4a6345; font-size: 1.2rem;">www.livlin.cl</a>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Render Footer
    st.markdown(f"""
    <div class="footer">
        servicios para una vida regenerativa.<br>
        <a href="https://www.livlin.cl" target="_blank">www.livlin.cl</a><br>
        <span style="font-size: 0.7rem; opacity: 0.5;">v2.0 - Actualizado: {datetime.now().strftime('%H:%M')}</span>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
