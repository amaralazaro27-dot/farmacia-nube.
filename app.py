import streamlit as st
import mysql.connector
import pandas as pd
from datetime import datetime, date

st.set_page_config(page_title="Sistema de Inventario — Farmacia", layout="wide")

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
        background-color: #132336;
        border: 1px solid #263d57;
        border-radius: 6px;
        padding: 10px 14px;
        margin-bottom: 8px;
    }
    .kpi-title {
        font-size: 11px;
        font-weight: 700;
        color: #94a3b8 !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .kpi-val-cyan { font-size: 24px; font-weight: 800; color: #00e5ff !important; }
    .kpi-val-yellow { font-size: 24px; font-weight: 800; color: #facc15 !important; }
    .kpi-val-red { font-size: 24px; font-weight: 800; color: #f87171 !important; }
    .kpi-val-green { font-size: 24px; font-weight: 800; color: #34d399 !important; }

    .banner-caducados {
        background-color: #3b151e;
        border: 1px solid #f87171;
        border-left: 5px solid #ef4444;
        border-radius: 6px;
        padding: 12px 16px;
        margin: 8px 0 12px 0;
        color: #fee2e2 !important;
    }
    .banner-caducados strong {
        color: #fca5a5 !important;
    }

    .ventana-variantes {
        background-color: #112236;
        border: 2px solid #00e5ff;
        border-radius: 8px;
        padding: 14px 18px;
        margin: 10px 0 14px 0;
        box-shadow: 0 4px 18px rgba(0, 229, 255, 0.15);
    }
    .variante-item {
        background-color: #182e47;
        border-left: 4px solid #34d399;
        border-radius: 5px;
        padding: 8px 12px;
        margin-bottom: 6px;
    }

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
    [data-baseweb="popover"], [data-baseweb="popover"] > div, [data-baseweb="menu"], ul[role="listbox"] {
        background-color: #16283d !important;
        border: 1px solid #38bdf8 !important;
    }
    ul[role="listbox"] li, [data-baseweb="menu"] li, [role="option"] {
        background-color: #16283d !important;
        color: #ffffff !important;
    }
    ul[role="listbox"] li:hover, [data-baseweb="menu"] li:hover, [role="option"]:hover {
        background-color: #007bff !important;
        color: #ffffff !important;
    }

    [data-testid="stForm"] {
        background-color: #122133 !important;
        border: 1px solid #263d57 !important;
        border-radius: 6px !important;
        padding: 14px !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 3px;
        background-color: #0d1926;
        border-bottom: 1px solid #263d57;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #1b2e44 !important;
        color: #e2e8f0 !important;
        border-radius: 4px 4px 0 0 !important;
        padding: 7px 14px !important;
        font-weight: 600 !important;
    }
    .stTabs [aria-selected="true"] {
        background-color: #007bff !important;
        color: #ffffff !important;
    }

    div[data-testid="stHorizontalBlock"] > div:nth-child(2) .stButton > button {
        background-color: #007bff !important; border-color: #007bff !important; color: #fff !important;
    }
    div[data-testid="stHorizontalBlock"] > div:nth-child(3) .stButton > button {
        background-color: #2c3e50 !important; border-color: #46627f !important; color: #fff !important;
    }
    div[data-testid="stHorizontalBlock"] > div:nth-child(4) .stButton > button {
        background-color: #d97706 !important; border-color: #d97706 !important; color: #fff !important;
    }
    div[data-testid="stHorizontalBlock"] > div:nth-child(5) .stButton > button {
        background-color: #dc3545 !important; border-color: #dc3545 !important; color: #fff !important;
    }
    div[data-testid="stHorizontalBlock"] > div:nth-child(6) .stButton > button {
        background-color: #e11d48 !important; border-color: #e11d48 !important; color: #fff !important;
    }
    .stDownloadButton > button {
        background-color: #059669 !important; border-color: #059669 !important; color: #fff !important;
    }
    button[kind="primary"], [data-testid="stFormSubmitButton"] > button[kind="primary"] {
        background-color: #007bff !important; border-color: #007bff !important; color: #ffffff !important;
    }

    [data-testid="stAlert"] {
        background-color: #2b2112 !important;
        border: 1px solid #f59e0b !important;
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

def limpiar_busqueda():
    st.session_state["input_busqueda"] = ""

def ver_todos_reset():
    st.session_state["filtro_vista"] = "todos"
    st.session_state["input_busqueda"] = ""

if "usuario" not in st.session_state:
    st.markdown("<br><br>", unsafe_allow_html=True)
    c1, col_centro, c3 = st.columns([1.2, 1.4, 1.2])
    with col_centro:
        st.markdown("<h2 style='text-align:center; color:#00e5ff !important;'>SISTEMA DE GESTIÓN DE FARMACIA</h2>", unsafe_allow_html=True)
        with st.form("login_form"):
            u_in = st.text_input("Usuario:")
            p_in = st.text_input("Contraseña:", type="password")
            if st.form_submit_button("INGRESAR", use_container_width=True, type="primary"):
                u_clean = u_in.strip()
                if u_clean in USUARIOS and USUARIOS[u_clean]["password"] == p_in:
                    st.session_state["usuario"] = u_clean
                    st.session_state["rol"] = USUARIOS[u_clean]["rol"]
                    st.session_state["mostrar_alerta"] = True
                    st.rerun()
                else:
                    st.error("Credenciales incorrectas.")
    st.stop()

usuario = st.session_state["usuario"]
rol = st.session_state["rol"]

try:
    datos_bd = cargar_todo_bd()
except Exception as e:
    st.error(f"Error de conexión: {e}")
    st.stop()

df_med, cols_med = datos_bd.get("Medicamentos", (pd.DataFrame(), []))
if df_med.empty and not cols_med:
    for k, v in datos_bd.items():
        if "medicamento" in k.lower():
            df_med, cols_med = v
            break

col_id = cols_med[0]
col_nombre = buscar_col(cols_med, ["nombreComercial", "nombre"])
col_generico = buscar_col(cols_med, ["nombreGenerico", "generico"])
col_conc = buscar_col(cols_med, ["concentracion", "dosis"])
col_pres = buscar_col(cols_med, ["presentacion"])
col_precio = buscar_col(cols_med, ["precioUnitario", "precio"])
col_cad = buscar_col(cols_med, ["caducidad", "fechaCaducidad"])
col_stock_min = buscar_col(cols_med, ["stockMinimo"])

hoy = date.today()
caducados_lista = []
por_vencer_lista = []
ids_caducados = []
ids_por_vencer = []

if col_cad and not df_med.empty:
    for _, row in df_med.iterrows():
        val_cad = row[col_cad]
        if pd.notna(val_cad):
            try:
                fecha_c = pd.to_datetime(str(val_cad)).date()
                dias = (fecha_c - hoy).days
                nom = row[col_nombre] if col_nombre else f"ID {row[col_id]}"
                if dias < 0:
                    caducados_lista.append(f"• **{nom}** (caducó el {fecha_c})")
                    ids_caducados.append(row[col_id])
                elif dias <= 30:
                    por_vencer_lista.append(f"• **{nom}** (vence el {fecha_c})")
                    ids_por_vencer.append(row[col_id])
            except Exception:
                pass

ids_stock_bajo = []
if col_stock_min and not df_med.empty:
    for _, row in df_med.iterrows():
        try:
            if float(row[col_stock_min]) <= 5:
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

h1, h2, h3 = st.columns([3.5, 2.7, 1])
with h1:
    st.markdown("<h3 style='color:#00e5ff !important; margin:0; font-weight:800;'>SISTEMA DE INVENTARIO — FARMACIA</h3>", unsafe_allow_html=True)
with h2:
    fecha_hoy_str = hoy.strftime("%d/%m/%Y")
    st.markdown(f"<p style='text-align:right; color:#00e5ff !important; margin-top:8px; font-size:14px;'>📅 <b>{fecha_hoy_str}</b> | Rol: <b>{rol}</b> | Usuario: <b>{usuario}</b></p>", unsafe_allow_html=True)
with h3:
    if st.button("Cerrar Sesión", use_container_width=True):
        del st.session_state["usuario"]
        st.rerun()

k1, k2, k3, k4, k5 = st.columns(5)
with k1:
    st.markdown(f"<div class='kpi-card'><div class='kpi-title'>MEDICAMENTOS</div><div class='kpi-val-cyan'>{len(df_med)}</div></div>", unsafe_allow_html=True)
with k2:
    st.markdown(f"<div class='kpi-card'><div class='kpi-title'>CADUCADOS</div><div class='kpi-val-red'>{len(ids_caducados)}</div></div>", unsafe_allow_html=True)
with k3:
    st.markdown(f"<div class='kpi-card'><div class='kpi-title'>POR CADUCAR (≤30D)</div><div class='kpi-val-yellow'>{len(ids_por_vencer)}</div></div>", unsafe_allow_html=True)
with k4:
    st.markdown(f"<div class='kpi-card'><div class='kpi-title'>STOCK MÍNIMO CRÍTICO (≤5)</div><div class='kpi-val-red'>{len(ids_stock_bajo)}</div></div>", unsafe_allow_html=True)
with k5:
    st.markdown(f"<div class='kpi-card'><div class='kpi-title'>MERMAS / MOVIMIENTOS</div><div class='kpi-val-green'>{len(df_mer)} / {len(df_mov)}</div></div>", unsafe_allow_html=True)

if ids_caducados:
    items_html = "<br>".join([c.replace("**", "<b>", 1).replace("**", "</b>", 1) for c in caducados_lista])
    st.markdown(
        f"<div class='banner-caducados'>"
        f"🚨 <strong>Aviso de Productos Caducados ({len(ids_caducados)}):</strong> Tienes medicamentos vencidos en inventario. Retíralos y regístralos en <strong>Mermas</strong>.<br>"
        f"{items_html}"
        f"</div>",
        unsafe_allow_html=True
    )

if st.session_state.get("mostrar_alerta", False):
    with st.warning("⚠️ **Próximos a Caducar (≤ 30 días)**"):
        if por_vencer_lista:
            st.markdown("\n".join(por_vencer_lista))
        else:
            st.markdown("Sin medicamentos próximos a caducar en los siguientes 30 días.")
        if st.button("Aceptar"):
            st.session_state["mostrar_alerta"] = False
            st.rerun()

if "filtro_vista" not in st.session_state:
    st.session_state["filtro_vista"] = "todos"
if "input_busqueda" not in st.session_state:
    st.session_state["input_busqueda"] = ""

b1, b2, b3, b4, b5, b6, b7 = st.columns([2.6, 0.9, 1, 1.1, 1.1, 1.4, 1.2])
with b1:
    st.text_input(
        "Buscar:",
        key="input_busqueda",
        label_visibility="collapsed",
        placeholder="Buscar medicamento, compuesto o gramaje..."
    )
with b2:
    st.button("Buscar", use_container_width=True)
with b3:
    st.button("Ver Todos", on_click=ver_todos_reset, use_container_width=True)
with b4:
    if st.button("Por Caducar", use_container_width=True):
        st.session_state["filtro_vista"] = "por_caducar"
        st.rerun()
with b5:
    if st.button("Stock Bajo", use_container_width=True):
        st.session_state["filtro_vista"] = "stock_bajo"
        st.rerun()
with b6:
    if st.button("Alertas Caducidad", use_container_width=True):
        st.session_state["filtro_vista"] = "caducados"
        st.rerun()
with b7:
    csv_data = df_med.to_csv(index=False).encode("utf-8")
    st.download_button("Exportar CSV", data=csv_data, file_name="inventario_farmacia.csv", mime="text/csv", use_container_width=True)

busq_actual = st.session_state["input_busqueda"].strip()

if busq_actual and not df_med.empty:
    cols_busqueda = [c for c in [col_nombre, col_generico, col_conc, col_pres] if c]
    if not cols_busqueda:
        cols_busqueda = cols_med
    mask_var = df_med[cols_busqueda].astype(str).apply(
        lambda col: col.str.contains(busq_actual, case=False, na=False)
    ).any(axis=1)
    df_variantes = df_med[mask_var]

    st.markdown("<div class='ventana-variantes'>", unsafe_allow_html=True)
    v_col1, v_col2 = st.columns([5, 1])
    with v_col1:
        st.markdown(f"<h4 style='color:#00e5ff !important; margin:0;'>Resultados para «{busq_actual}» ({len(df_variantes)})</h4>", unsafe_allow_html=True)
    with v_col2:
        st.button("Cerrar ✖", on_click=limpiar_busqueda, use_container_width=True)

    for _, vr in df_variantes.iterrows():
        vid = vr[col_id]
        vnom = vr[col_nombre] if col_nombre else ""
        vgen = vr[col_generico] if col_generico else ""
        vconc = vr[col_conc] if col_conc else ""
        vpres = vr[col_pres] if col_pres else ""
        vprec = f"${float(vr[col_precio]):.2f}" if (col_precio and pd.notna(vr[col_precio])) else "N/D"
        vsmin = vr[col_stock_min] if (col_stock_min and pd.notna(vr[col_stock_min])) else "N/D"
        vcad = vr[col_cad] if (col_cad and pd.notna(vr[col_cad])) else "Sin fecha"
        st.markdown(
            f"<div class='variante-item'>"
            f"<b>[ID {vid}] {vnom}</b> — {vgen} | "
            f"Concentración: <b>{vconc}</b> | Presentación: {vpres} | "
            f"Precio: <span style='color:#34d399; font-weight:bold;'>{vprec}</span> | "
            f"Stock Mínimo: <b>{vsmin}</b> | Caducidad: <b>{vcad}</b>"
            f"</div>",
            unsafe_allow_html=True
        )
    st.markdown("</div>", unsafe_allow_html=True)

col_izq, col_der = st.columns([2.2, 1])

with col_izq:
    st.markdown("<h4 style='color:#00e5ff !important; margin-bottom:4px;'>Datos del Medicamento</h4>", unsafe_allow_html=True)
    if usuario == "cajero_turno":
        st.info("Modo consulta — Cajero de mostrador (solo lectura de catálogo).")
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
                        ayuda = "AAAA-MM-DD" if "cad" in cname.lower() else ""
                        valores_form[cname] = st.text_input(cname, placeholder=ayuda)
                        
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
                        st.success("Registro guardado.")
                        st.rerun()
                    elif accion == "Modificar":
                        set_str = ", ".join([f"{c}=%s" for c in cols_editables])
                        vals = [valores_form[c] if valores_form[c].strip() != "" else None for c in cols_editables] + [id_target]
                        cur.execute(f"UPDATE Medicamentos SET {set_str} WHERE {col_id}=%s", vals)
                        conn.commit()
                        st.cache_data.clear()
                        st.success("Registro actualizado.")
                        st.rerun()
                    elif accion == "Eliminar" and usuario == "admin_gerente":
                        cur.execute(f"DELETE FROM Medicamentos WHERE {col_id}=%s", (id_target,))
                        conn.commit()
                        st.cache_data.clear()
                        st.success("Registro eliminado.")
                        st.rerun()
                    cur.close()
                    conn.close()
                except Exception as e:
                    st.error(f"Error: {e}")

with col_der:
    opciones_med = {f"{r[col_id]} - {r[col_nombre] if col_nombre else ''} ({r[col_conc] if col_conc else ''})": r[col_id] for _, r in df_med.iterrows()} if not df_med.empty else {}

    def render_form_movimiento(tipos_permitidos, etiqueta_titulo, placeholder_motivo):
        with st.form("form_movimiento"):
            st.caption(etiqueta_titulo)
            med_sel = st.selectbox("Medicamento:", list(opciones_med.keys()) if opciones_med else ["Sin registros"])
            tipo_mov = st.selectbox("Tipo de Movimiento:", tipos_permitidos)
            cant_mov = st.number_input("Cantidad:", min_value=1, step=1)
            motivo_mov = st.text_input("Motivo:", placeholder=placeholder_motivo)
            if st.form_submit_button("Registrar Movimiento", use_container_width=True, type="primary") and opciones_med and col_stock_min:
                try:
                    id_m = opciones_med[med_sel]
                    op = "+" if tipo_mov == "ENTRADA" else "-"
                    conn = conectar()
                    cur = conn.cursor()
                    cur.execute(f"UPDATE Medicamentos SET {col_stock_min} = GREATEST(0, COALESCE({col_stock_min},0) {op} %s) WHERE {col_id}=%s", (cant_mov, id_m))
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
                    st.success(f"{tipo_mov} registrada correctamente.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    def render_form_inventario_rapido():
        with st.form("form_conteo"):
            st.caption("Ajuste directo según conteo físico en anaquel.")
            med_c = st.selectbox("Medicamento:", list(opciones_med.keys()) if opciones_med else ["Sin registros"])
            conteo_fisico = st.number_input("Existencia física real:", min_value=0, step=1)
            nota_inv = st.text_input("Nota de auditoría:", placeholder="Ej. Conteo físico semanal")
            if st.form_submit_button("Aplicar Conteo", use_container_width=True, type="primary") and opciones_med and col_stock_min:
                try:
                    id_m = opciones_med[med_c]
                    conn = conectar()
                    cur = conn.cursor()
                    cur.execute(f"UPDATE Medicamentos SET {col_stock_min} = %s WHERE {col_id}=%s", (conteo_fisico, id_m))
                    conn.commit()
                    cur.close()
                    conn.close()
                    st.cache_data.clear()
                    st.success("Conteo actualizado.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    def render_form_mermas():
        with st.form("form_merma"):
            st.caption("Baja por pérdida (caducidad, daño o extravío).")
            med_mer = st.selectbox("Medicamento:", list(opciones_med.keys()) if opciones_med else ["Sin registros"])
            tipo_mer = st.selectbox("Motivo:", ["Caducidad", "Daño / Rotura", "Extravío"])
            cant_mer = st.number_input("Cantidad:", min_value=1, step=1)
            det_mer = st.text_input("Detalle:", placeholder="Ej. Lote vencido retirado")
            if st.form_submit_button("Registrar Merma", use_container_width=True, type="primary") and opciones_med and col_stock_min:
                try:
                    id_m = opciones_med[med_mer]
                    conn = conectar()
                    cur = conn.cursor()
                    cur.execute(f"UPDATE Medicamentos SET {col_stock_min} = GREATEST(0, COALESCE({col_stock_min},0) - %s) WHERE {col_id}=%s", (cant_mer, id_m))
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
                    st.success("Merma registrada.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    if usuario == "cajero_turno":
        (tab_sal,) = st.tabs(["Salidas (Ventas)"])
        with tab_sal:
            render_form_movimiento(["SALIDA"], "Descuento de stock por venta en mostrador.", "Ej. Venta ticket #104")
    elif usuario == "inv_encargado":
        tab_ent, tab_inv, tab_mer = st.tabs(["Entradas (Surtido)", "Inventario Rápido", "Mermas"])
        with tab_ent:
            render_form_movimiento(["ENTRADA"], "Ingreso de mercancía recibida de proveedor.", "Ej. Factura proveedor #502")
        with tab_inv:
            render_form_inventario_rapido()
        with tab_mer:
            render_form_mermas()
    else:
        tab_op1, tab_op2, tab_op3 = st.tabs(["Entradas / Salidas", "Inventario Rápido", "Mermas"])
        with tab_op1:
            render_form_movimiento(["ENTRADA", "SALIDA"], "Control total de entradas y salidas.", "Ej. Surtido o ajuste")
        with tab_op2:
            render_form_inventario_rapido()
        with tab_op3:
            render_form_mermas()

st.markdown("<br>", unsafe_allow_html=True)
t1, t2, t3, t4 = st.tabs(["Medicamentos", "Movimientos", "Mermas", "Proveedores"])

def resaltar_filas_caducidad(row):
    if col_id in row:
        rid = row[col_id]
        if rid in ids_caducados:
            return ["background-color: #4a1c24; color: #fecaca;"] * len(row)
        elif rid in ids_por_vencer:
            return ["background-color: #3d3115; color: #fef08a;"] * len(row)
    return [""] * len(row)

with t1:
    df_mostrar = df_med.copy()
    titulo_vista = "Todos los medicamentos"
    if st.session_state["filtro_vista"] == "por_caducar":
        df_mostrar = df_mostrar[df_mostrar[col_id].isin(ids_por_vencer)]
        titulo_vista = "Por caducar (próximos 30 días)"
    elif st.session_state["filtro_vista"] == "caducados":
        df_mostrar = df_mostrar[df_mostrar[col_id].isin(ids_caducados)]
        titulo_vista = "Productos ya caducados"
    elif st.session_state["filtro_vista"] == "stock_bajo":
        df_mostrar = df_mostrar[df_mostrar[col_id].isin(ids_stock_bajo)]
        titulo_vista = "Stock mínimo crítico (≤ 5)"
    if busq_actual:
        mask = df_mostrar.astype(str).apply(lambda col: col.str.contains(busq_actual, case=False, na=False)).any(axis=1)
        df_mostrar = df_mostrar[mask]
        
    st.caption(f"{titulo_vista} — Registros mostrados: **{len(df_mostrar)}**")
    st.dataframe(
        df_mostrar.style.apply(resaltar_filas_caducidad, axis=1),
        use_container_width=True,
        hide_index=True
    )

with t2:
    if not df_mov.empty:
        st.dataframe(df_mov, use_container_width=True, hide_index=True)
    else:
        st.info("Sin movimientos registrados.")

with t3:
    if not df_mer.empty:
        st.dataframe(df_mer, use_container_width=True, hide_index=True)
    else:
        st.info("Sin mermas registradas.")

with t4:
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
                    st.success("Proveedor agregado.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")
    if not df_prov.empty:
        st.dataframe(df_prov, use_container_width=True, hide_index=True)
    else:
        st.info("Sin proveedores registrados.")
