import streamlit as st
import mysql.connector
import pandas as pd
from datetime import datetime, date

st.set_page_config(page_title="Sistema de Inventario — Farmacia", layout="wide")

# --- ESTILO VISUAL IDÉNTICO A LA APP DE ESCRITORIO DEL EQUIPO ---
st.markdown("""
<style>
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #0d1926 !important;
        color: #f1f5f9 !important;
    }
    h1, h2, h3, h4, h5, h6, p, span, label, div, .stMarkdown, [data-testid="stWidgetLabel"] p {
        color: #f1f5f9 !important;
    }
    .kpi-card {
        background-color: #142436;
        border: 1px solid #263d57;
        border-radius: 6px;
        padding: 12px 16px;
        margin-bottom: 10px;
    }
    .kpi-title {
        font-size: 11px;
        font-weight: 600;
        color: #94a3b8 !important;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        margin-bottom: 4px;
    }
    .kpi-val-cyan { font-size: 26px; font-weight: 800; color: #00e5ff !important; }
    .kpi-val-yellow { font-size: 26px; font-weight: 800; color: #facc15 !important; }
    .kpi-val-red { font-size: 26px; font-weight: 800; color: #f87171 !important; }
    .kpi-val-green { font-size: 26px; font-weight: 800; color: #34d399 !important; }

    input, textarea, [data-baseweb="input"] input, [data-baseweb="base-input"] {
        background-color: #16283d !important;
        color: #ffffff !important;
        border: 1px solid #2e4a6b !important;
        border-radius: 4px !important;
    }
    [data-baseweb="select"] > div {
        background-color: #16283d !important;
        color: #ffffff !important;
        border: 1px solid #2e4a6b !important;
    }
    [data-baseweb="popover"] ul, [data-baseweb="menu"] {
        background-color: #16283d !important;
    }
    [data-baseweb="menu"] li {
        color: #ffffff !important;
    }
    [data-baseweb="menu"] li:hover {
        background-color: #0284c7 !important;
    }
    [data-testid="stForm"] {
        background-color: #122133 !important;
        border: 1px solid #243b55 !important;
        border-radius: 6px !important;
        padding: 16px !important;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background-color: #0d1926;
        border-bottom: 1px solid #263d57;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #1b2e44 !important;
        color: #cbd5e1 !important;
        border-radius: 4px 4px 0 0 !important;
        padding: 8px 16px !important;
        font-weight: 600 !important;
    }
    .stTabs [aria-selected="true"] {
        background-color: #007bff !important;
        color: #ffffff !important;
    }
    .stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {
        background-color: #1e354f !important;
        color: #ffffff !important;
        border: 1px solid #35567a !important;
        font-weight: 600 !important;
        border-radius: 4px !important;
    }
    .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
        border-color: #00e5ff !important;
        background-color: #264363 !important;
    }
    button[kind="primary"], [data-testid="stFormSubmitButton"] > button[kind="primary"] {
        background-color: #007bff !important;
        border-color: #007bff !important;
        color: #ffffff !important;
    }
    [data-testid="stAlert"] {
        background-color: #2b2112 !important;
        border: 1px solid #f59e0b !important;
        color: #fef3c7 !important;
    }
    [data-testid="stAlert"] p, [data-testid="stAlert"] li, [data-testid="stAlert"] strong {
        color: #fef3c7 !important;
    }
</style>
""", unsafe_allow_html=True)

USUARIOS = {
    "admin_gerente": {"password": "AdminFarmacia2026!", "rol": "Administrador"},
    "inv_encargado": {"password": "InventarioPass2026!", "rol": "Encargado de Inventario"},
    "cajero_turno":  {"password": "CajaTurno2026!",     "rol": "Cajero"}
}

def conectar():
    return mysql.connector.connect(
        host="tramway.proxy.rlwy.net",
        port=21295,
        user="root",
        password="CitkKzHoypktbPKrHoyUFTwuWIJSXrWw",
        database="GestionFarmacia"
    )

# Caché en memoria para que filtrar y navegar sea instantáneo sin oscurecer la pantalla
@st.cache_data(ttl=60, show_spinner=False)
def cargar_todo_bd():
    conn = conectar()
    cur = conn.cursor()
    cur.execute("SHOW TABLES")
    tablas = [t[0] for t in cur.fetchall()]
    
    datos = {}
    for t in tablas:
        cur.execute(f"SELECT * FROM {t}")
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        datos[t] = (pd.DataFrame(rows, columns=cols), cols)
    cur.close()
    conn.close()
    return datos

def buscar_col(cols, candidatos):
    for cand in candidatos:
        for c in cols:
            if c.lower() == cand.lower():
                return c
    for cand in candidatos:
        for c in cols:
            if cand.lower() in c.lower():
                return c
    return None

# --- PANTALLA DE LOGIN ---
if "usuario" not in st.session_state:
    st.markdown("<br><br>", unsafe_allow_html=True)
    c1, col_centro, c3 = st.columns([1.2, 1.4, 1.2])
    with col_centro:
        st.markdown("<h2 style='text-align:center; color:#00e5ff !important; letter-spacing:1px;'>SISTEMA DE GESTIÓN DE FARMACIA</h2>", unsafe_allow_html=True)
        with st.form("login_form"):
            u_in = st.text_input("Usuario:")
            p_in = st.text_input("Contraseña:", type="password")
            st.markdown("<br>", unsafe_allow_html=True)
            if st.form_submit_button("INGRESAR", use_container_width=True, type="primary"):
                u_clean = u_in.strip()
                if u_clean in USUARIOS and USUARIOS[u_clean]["password"] == p_in:
                    st.session_state["usuario"] = u_clean
                    st.session_state["rol"] = USUARIOS[u_clean]["rol"]
                    st.session_state["mostrar_alerta"] = True
                    st.rerun()
                else:
                    st.error("Usuario o contraseña incorrectos")
    st.stop()

usuario = st.session_state["usuario"]
rol = st.session_state["rol"]

# --- CARGAR DATOS ---
try:
    datos_bd = cargar_todo_bd()
except Exception as e:
    st.error(f"Error al conectar con la base de datos en Railway: {e}")
    st.stop()

df_med, cols_med = datos_bd.get("Medicamentos", (pd.DataFrame(), []))
if df_med.empty and not cols_med:
    for k, v in datos_bd.items():
        if "medicamento" in k.lower():
            df_med, cols_med = v
            break

col_id = cols_med[0]
col_nombre = buscar_col(cols_med, ["nombreComercial", "nombre"])
col_cad = buscar_col(cols_med, ["caducidad", "fechaCaducidad"])
col_stock_act = buscar_col(cols_med, ["stockActual", "stock"])
col_stock_min = buscar_col(cols_med, ["stockMinimo"])

hoy = date.today()
caducados_lista = []
por_vencer_lista = []
ids_cad_vencer = []

if col_cad and not df_med.empty:
    for _, row in df_med.iterrows():
        val_cad = row[col_cad]
        if pd.notna(val_cad):
            try:
                fecha_c = pd.to_datetime(str(val_cad)).date()
                dias = (fecha_c - hoy).days
                nom = row[col_nombre] if col_nombre else f"ID {row[col_id]}"
                if dias < 0:
                    caducados_lista.append(f"• **{nom}** (caducó el {fecha_c}, hace {abs(dias)} días)")
                    ids_cad_vencer.append(row[col_id])
                elif dias <= 30:
                    por_vencer_lista.append(f"• **{nom}** (vence el {fecha_c}, en {dias} días)")
                    ids_cad_vencer.append(row[col_id])
            except Exception:
                pass

ids_stock_bajo = []
if col_stock_act and col_stock_min and not df_med.empty:
    for _, row in df_med.iterrows():
        try:
            if float(row[col_stock_act]) <= float(row[col_stock_min]):
                ids_stock_bajo.append(row[col_id])
        except Exception:
            pass

df_mov, cols_mov = pd.DataFrame(), []
df_mer, cols_mer = pd.DataFrame(), []
df_prov, cols_prov = pd.DataFrame(), []
tabla_mov_nombre, tabla_mer_nombre, tabla_prov_nombre = None, None, None

for t, (df_t, cols_t) in datos_bd.items():
    tl = t.lower()
    if "movimiento" in tl:
        tabla_mov_nombre, df_mov, cols_mov = t, df_t, cols_t
    elif "merma" in tl:
        tabla_mer_nombre, df_mer, cols_mer = t, df_t, cols_t
    elif "proveedor" in tl:
        tabla_prov_nombre, df_prov, cols_prov = t, df_t, cols_t

# --- ENCABEZADO ---
h1, h2, h3 = st.columns([4, 2.2, 1])
with h1:
    st.markdown("<h3 style='color:#00e5ff !important; margin:0; font-weight:800;'>SISTEMA DE INVENTARIO — FARMACIA</h3>", unsafe_allow_html=True)
with h2:
    st.markdown(f"<p style='text-align:right; color:#00e5ff !important; margin-top:8px; font-size:14px;'>Rol: <b>{rol}</b> | Usuario: <b>{usuario}</b></p>", unsafe_allow_html=True)
with h3:
    if st.button("Cerrar Sesión", use_container_width=True):
        del st.session_state["usuario"]
        st.rerun()

# --- TARJETAS KPI ---
k1, k2, k3, k4, k5 = st.columns(5)
with k1:
    st.markdown(f"<div class='kpi-card'><div class='kpi-title'>MEDICAMENTOS</div><div class='kpi-val-cyan'>{len(df_med)}</div></div>", unsafe_allow_html=True)
with k2:
    st.markdown(f"<div class='kpi-card'><div class='kpi-title'>CADUCADOS / POR VENCER (≤30D)</div><div class='kpi-val-yellow'>{len(caducados_lista) + len(por_vencer_lista)}</div></div>", unsafe_allow_html=True)
with k3:
    st.markdown(f"<div class='kpi-card'><div class='kpi-title'>STOCK BAJO / AGOTADO</div><div class='kpi-val-red'>{len(ids_stock_bajo)}</div></div>", unsafe_allow_html=True)
with k4:
    st.markdown(f"<div class='kpi-card'><div class='kpi-title'>MERMAS REGISTRADAS</div><div class='kpi-val-red'>{len(df_mer)}</div></div>", unsafe_allow_html=True)
with k5:
    st.markdown(f"<div class='kpi-card'><div class='kpi-title'>MOVIMIENTOS RECIENTES</div><div class='kpi-val-green'>{len(df_mov)}</div></div>", unsafe_allow_html=True)

# --- AVISO DE CADUCIDAD ---
if st.session_state.get("mostrar_alerta", False):
    with st.warning("⚠️ **Alerta de Caducidad en Farmacia**"):
        if caducados_lista:
            st.markdown("**MEDICAMENTOS CADUCADOS:**\n" + "\n".join(caducados_lista))
        if por_vencer_lista:
            st.markdown("**POR CADUCAR (≤ 30 días):**\n" + "\n".join(por_vencer_lista))
        if not caducados_lista and not por_vencer_lista:
            st.markdown("No hay medicamentos caducados ni próximos a vencer en los próximos 30 días.")
        if st.button("Aceptar"):
            st.session_state["mostrar_alerta"] = False
            st.rerun()

# --- BARRA DE BÚSQUEDA Y FILTROS ---
if "filtro_vista" not in st.session_state:
    st.session_state["filtro_vista"] = "todos"

b1, b2, b3, b4, b5, b6 = st.columns([3, 1, 1.2, 1.2, 1.5, 1.3])
with b1:
    texto_busqueda = st.text_input("Buscar:", label_visibility="collapsed", placeholder="Buscar por nombre comercial o SKU...")
with b2:
    if st.button("Ver Todos", use_container_width=True):
        st.session_state["filtro_vista"] = "todos"
        st.rerun()
with b3:
    if st.button("Por Caducar", use_container_width=True):
        st.session_state["filtro_vista"] = "caducar"
        st.rerun()
with b4:
    if st.button("Stock Bajo", use_container_width=True):
        st.session_state["filtro_vista"] = "stock_bajo"
        st.rerun()
with b5:
    if st.button("Alertas Caducidad", type="primary", use_container_width=True):
        st.session_state["mostrar_alerta"] = True
        st.rerun()
with b6:
    csv_data = df_med.to_csv(index=False).encode("utf-8")
    st.download_button("Exportar CSV", data=csv_data, file_name="inventario_farmacia.csv", mime="text/csv", use_container_width=True)

# --- TABLA DE DATOS ARRIBA PARA VER EL RESULTADO DE LOS BOTONES AL INSTANTE ---
t1, t2, t3, t4 = st.tabs(["Medicamentos", "Movimientos (Entradas / Salidas)", "Mermas", "Directorio de Proveedores"])

with t1:
    df_mostrar = df_med.copy()
    etiqueta_filtro = "Todos los medicamentos"
    if st.session_state["filtro_vista"] == "caducar":
        df_mostrar = df_mostrar[df_mostrar[col_id].isin(ids_cad_vencer)]
        etiqueta_filtro = "Filtro activo: Caducados o por vencer (≤ 30 días)"
    elif st.session_state["filtro_vista"] == "stock_bajo":
        df_mostrar = df_mostrar[df_mostrar[col_id].isin(ids_stock_bajo)]
        etiqueta_filtro = "Filtro activo: Stock bajo o agotado"
    if texto_busqueda.strip():
        mask = df_mostrar.astype(str).apply(lambda col: col.str.contains(texto_busqueda.strip(), case=False, na=False)).any(axis=1)
        df_mostrar = df_mostrar[mask]
        etiqueta_filtro += f" | Búsqueda: '{texto_busqueda.strip()}'"
        
    st.caption(f"{etiqueta_filtro} — Mostrando **{len(df_mostrar)}** registro(s)")
    st.dataframe(df_mostrar, use_container_width=True, hide_index=True)

with t2:
    if not df_mov.empty:
        st.dataframe(df_mov, use_container_width=True, hide_index=True)
    else:
        st.info("No hay movimientos registrados todavía en Railway.")

with t3:
    if not df_mer.empty:
        st.dataframe(df_mer, use_container_width=True, hide_index=True)
    else:
        st.info("No hay mermas registradas todavía en Railway.")

with t4:
    if not df_prov.empty:
        st.dataframe(df_prov, use_container_width=True, hide_index=True)
    else:
        st.info("Sin proveedores registrados en Railway.")
    if tabla_prov_nombre and usuario != "cajero_turno":
        with st.form("form_proveedor"):
            c_p_edit = cols_prov[1:]
            p_cols = st.columns(3)
            vals_p = {}
            for idx, cp in enumerate(c_p_edit):
                with p_cols[idx % 3]:
                    vals_p[cp] = st.text_input(cp)
            if st.form_submit_button("Agregar Proveedor", type="primary"):
                try:
                    conn = conectar()
                    cur = conn.cursor()
                    cur.execute(f"INSERT INTO {tabla_prov_nombre} ({', '.join(c_p_edit)}) VALUES ({', '.join(['%s']*len(c_p_edit))})",
                                [vals_p[c] if vals_p[c].strip() != "" else None for c in c_p_edit])
                    conn.commit()
                    cur.close()
                    conn.close()
                    st.cache_data.clear()
                    st.success("Proveedor guardado.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

# --- PANEL INFERIOR: DATOS DEL MEDICAMENTO + OPERACIONES RÁPIDAS ---
st.markdown("<br>", unsafe_allow_html=True)
col_izq, col_der = st.columns([2.2, 1])

with col_izq:
    st.markdown("<h4 style='color:#00e5ff !important; margin-bottom:6px;'>Datos del Medicamento</h4>", unsafe_allow_html=True)
    if usuario == "cajero_turno":
        st.info("Permisos de Cajero: puedes consultar inventario, usar filtros y registrar entradas o salidas.")
    else:
        opciones_crud = ["Guardar", "Modificar"] + (["Eliminar"] if usuario == "admin_gerente" else [])
        accion = st.radio("Acción:", opciones_crud, horizontal=True)
        cols_editables = [c for c in cols_med if c != col_id]
        
        with st.form("form_medicamento"):
            id_target = None
            if accion in ["Modificar", "Eliminar"]:
                id_target = st.number_input(f"ID ({col_id}):", min_value=1, step=1)
            
            valores_form = {}
            if accion != "Eliminar":
                fc1, fc2 = st.columns(2)
                for idx, cname in enumerate(cols_editables):
                    with (fc1 if idx % 2 == 0 else fc2):
                        valores_form[cname] = st.text_input(cname)
                        
            if st.form_submit_button(accion, type="primary"):
                try:
                    conn = conectar()
                    cur = conn.cursor()
                    if accion == "Guardar":
                        cols_str = ", ".join(cols_editables)
                        phs = ", ".join(["%s"] * len(cols_editables))
                        vals = [valores_form[c] if valores_form[c].strip() != "" else None for c in cols_editables]
                        cur.execute(f"INSERT INTO Medicamentos ({cols_str}) VALUES ({phs})", vals)
                        conn.commit()
                        st.cache_data.clear()
                        st.success("Medicamento guardado en la base de datos.")
                        st.rerun()
                    elif accion == "Modificar":
                        set_str = ", ".join([f"{c}=%s" for c in cols_editables])
                        vals = [valores_form[c] if valores_form[c].strip() != "" else None for c in cols_editables] + [id_target]
                        cur.execute(f"UPDATE Medicamentos SET {set_str} WHERE {col_id}=%s", vals)
                        conn.commit()
                        st.cache_data.clear()
                        st.success("Medicamento actualizado en la base de datos.")
                        st.rerun()
                    elif accion == "Eliminar" and usuario == "admin_gerente":
                        cur.execute(f"DELETE FROM Medicamentos WHERE {col_id}=%s", (id_target,))
                        conn.commit()
                        st.cache_data.clear()
                        st.success("Medicamento eliminado de la base de datos.")
                        st.rerun()
                    cur.close()
                    conn.close()
                except Exception as e:
                    st.error(f"Error en BD: {e}")

with col_der:
    tab_op1, tab_op2, tab_op3 = st.tabs(["Entradas / Salidas", "Inventario Rápido", "Mermas"])
    opciones_med = {f"{r[col_id]} - {r[col_nombre] if col_nombre else ''}": r[col_id] for _, r in df_med.iterrows()} if not df_med.empty else {}
    
    with tab_op1:
        with st.form("form_movimiento"):
            med_sel = st.selectbox("Medicamento:", list(opciones_med.keys()) if opciones_med else ["Sin medicamentos"])
            tipo_mov = st.selectbox("Tipo de Movimiento:", ["ENTRADA", "SALIDA"])
            cant_mov = st.number_input("Cantidad:", min_value=1, step=1)
            motivo_mov = st.text_input("Motivo / Observación:", value="Movimiento de inventario")
            if st.form_submit_button("Registrar Movimiento", use_container_width=True, type="primary") and opciones_med and col_stock_act:
                try:
                    id_m = opciones_med[med_sel]
                    op = "+" if tipo_mov == "ENTRADA" else "-"
                    conn = conectar()
                    cur = conn.cursor()
                    cur.execute(f"UPDATE Medicamentos SET {col_stock_act} = GREATEST(0, COALESCE({col_stock_act},0) {op} %s) WHERE {col_id}=%s", (cant_mov, id_m))
                    if tabla_mov_nombre and len(cols_mov) >= 5:
                        c_ins = cols_mov[1:]
                        vals_m = []
                        for cm in c_ins:
                            cml = cm.lower()
                            if "med" in cml: vals_m.append(id_m)
                            elif "tipo" in cml: vals_m.append(tipo_mov)
                            elif "cant" in cml: vals_m.append(cant_mov)
                            elif "motivo" in cml or "obs" in cml: vals_m.append(motivo_mov)
                            elif "usu" in cml: vals_m.append(usuario)
                            elif "fecha" in cml: vals_m.append(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                            else: vals_m.append(None)
                        cur.execute(f"INSERT INTO {tabla_mov_nombre} ({', '.join(c_ins)}) VALUES ({', '.join(['%s']*len(c_ins))})", vals_m)
                    conn.commit()
                    cur.close()
                    conn.close()
                    st.cache_data.clear()
                    st.success("Movimiento guardado en Railway.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    with tab_op2:
        with st.form("form_conteo"):
            med_c = st.selectbox("Medicamento:", list(opciones_med.keys()) if opciones_med else ["Sin medicamentos"])
            conteo_fisico = st.number_input("Conteo Físico Actual:", min_value=0, step=1)
            nota_inv = st.text_input("Nota de Inventario:", value="Conteo físico rápido")
            if st.form_submit_button("Aplicar Conteo Rápido", use_container_width=True, type="primary") and opciones_med and col_stock_act:
                try:
                    id_m = opciones_med[med_c]
                    conn = conectar()
                    cur = conn.cursor()
                    cur.execute(f"UPDATE Medicamentos SET {col_stock_act} = %s WHERE {col_id}=%s", (conteo_fisico, id_m))
                    conn.commit()
                    cur.close()
                    conn.close()
                    st.cache_data.clear()
                    st.success("Conteo aplicado en Railway.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    with tab_op3:
        with st.form("form_merma"):
            med_mer = st.selectbox("Medicamento:", list(opciones_med.keys()) if opciones_med else ["Sin medicamentos"])
            tipo_mer = st.selectbox("Tipo de Merma:", ["Caducidad vencida", "Daño / Rotura", "Extravío"])
            cant_mer = st.number_input("Unidades en Merma:", min_value=1, step=1)
            det_mer = st.text_input("Detalle / Motivo:", value="caducidad")
            if st.form_submit_button("Registrar Merma", use_container_width=True, type="primary") and opciones_med and col_stock_act:
                try:
                    id_m = opciones_med[med_mer]
                    conn = conectar()
                    cur = conn.cursor()
                    cur.execute(f"UPDATE Medicamentos SET {col_stock_act} = GREATEST(0, COALESCE({col_stock_act},0) - %s) WHERE {col_id}=%s", (cant_mer, id_m))
                    if tabla_mer_nombre and len(cols_mer) >= 5:
                        c_ins = cols_mer[1:]
                        vals_mr = []
                        for cm in c_ins:
                            cml = cm.lower()
                            if "med" in cml: vals_mr.append(id_m)
                            elif "tipo" in cml: vals_mr.append(tipo_mer)
                            elif "cant" in cml or "unid" in cml: vals_mr.append(cant_mer)
                            elif "motivo" in cml or "det" in cml: vals_mr.append(det_mer)
                            elif "usu" in cml: vals_mr.append(usuario)
                            elif "fecha" in cml: vals_mr.append(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                            else: vals_mr.append(None)
                        cur.execute(f"INSERT INTO {tabla_mer_nombre} ({', '.join(c_ins)}) VALUES ({', '.join(['%s']*len(c_ins))})", vals_mr)
                    conn.commit()
                    cur.close()
                    conn.close()
                    st.cache_data.clear()
                    st.success("Merma registrada en Railway.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")
