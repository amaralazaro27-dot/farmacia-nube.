import streamlit as st
import mysql.connector
import pandas as pd

st.set_page_config(page_title="Sistema de Gestión de Farmacia", layout="wide")

# Usuarios y contraseñas exactos de tu equipo (ocultos en la interfaz)
USUARIOS = {
    "admin_gerente": {"password": "AdminFarmacia2026!", "rol": "Administrador / Gerente"},
    "inv_encargado": {"password": "InventarioPass2026!", "rol": "Encargado de Inventario"},
    "cajero_turno":  {"password": "CajaTurno2026!",     "rol": "Cajero de Turno"}
}

def conectar():
    return mysql.connector.connect(
        host="tramway.proxy.rlwy.net",
        port=21295,
        user="root",
        password="CitkKzHoypktbPKrHoyUFTwuWIJSXrWw",
        database="GestionFarmacia"
    )

# --- PANTALLA DE INICIO DE SESIÓN (LIMPIA, SIN CONTRASEÑAS VISIBLES) ---
if "usuario" not in st.session_state:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("## SISTEMA DE GESTIÓN DE FARMACIA")
        with st.form("login_form"):
            user_input = st.text_input("Usuario:")
            pass_input = st.text_input("Contraseña:", type="password")
            submit = st.form_submit_button("INGRESAR", use_container_width=True, type="primary")
            
            if submit:
                if user_input.strip() in USUARIOS and USUARIOS[user_input.strip()]["password"] == pass_input:
                    st.session_state["usuario"] = user_input.strip()
                    st.session_state["rol"] = USUARIOS[user_input.strip()]["rol"]
                    st.rerun()
                else:
                    st.error("Usuario o contraseña incorrectos")
    st.stop()

# --- APLICACIÓN PRINCIPAL ---
usuario = st.session_state["usuario"]
rol = st.session_state["rol"]

col_head1, col_head2 = st.columns([4, 1])
with col_head1:
    st.title("SISTEMA DE INVENTARIO — FARMACIA")
    st.caption(f"Usuario: **{usuario}** | Rol: **{rol}**")
with col_head2:
    if st.button("Cerrar Sesión", use_container_width=True):
        del st.session_state["usuario"]
        st.rerun()

# --- BÚSQUEDA Y TABLA ---
st.subheader("Lista de Medicamentos")
busqueda = st.text_input("Buscar por Nombre Comercial o SKU:")

try:
    conn = conectar()
    cur = conn.cursor()
    query = """
        SELECT idMedicamento, nombreComercial, nombreGenerico, categoria, 
               presentacion, precioUnitario, stockMinimo, stockActual, 
               estatus, caducidad, dosisGramaje, sku, lote, marca, laboratorio 
        FROM Medicamentos
    """
    if busqueda.strip():
        query += " WHERE nombreComercial LIKE %s OR sku LIKE %s ORDER BY idMedicamento"
        cur.execute(query, (f"%{busqueda}%", f"%{busqueda}%"))
    else:
        query += " ORDER BY idMedicamento"
        cur.execute(query)
        
    columnas = ["ID", "NombreCom", "NombreGen", "Categoria", "Presentacion", "Precio", 
                "StockMin", "StockAct", "Estatus", "Caducidad", "Dosis", "SKU", "Lote", "Marca", "Laboratorio"]
    df = pd.DataFrame(cur.fetchall(), columns=columnas)
    st.dataframe(df, use_container_width=True, hide_index=True)
    cur.close()
    conn.close()
except Exception as e:
    st.error(f"Error de conexión a la base de datos: {e}")

# --- FORMULARIO CRUD SEGÚN PERMISOS ---
if usuario == "cajero_turno":
    st.info("Permisos de Cajero: modo solo lectura.")
else:
    st.divider()
    st.subheader("Datos del Medicamento")
    
    opciones = ["Guardar Nuevo", "Modificar"] + (["Eliminar"] if usuario == "admin_gerente" else [])
    accion = st.radio("Acción:", opciones, horizontal=True)
    
    with st.form("form_medicamento"):
        id_med = None
        if accion in ["Modificar", "Eliminar"]:
            id_med = st.number_input("ID del Medicamento:", min_value=1, step=1)
            
        if accion != "Eliminar":
            c1, c2 = st.columns(2)
            with c1:
                nombre_com = st.text_input("Nombre Comercial *")
                categoria = st.selectbox("Categoría", ["1", "2", "3", "4"])
                precio = st.number_input("Precio Unitario *", min_value=0.0, format="%.2f")
                stock_act = st.number_input("Stock Actual", min_value=0, step=1)
                caducidad = st.text_input("Caducidad (AAAA-MM-DD)", value="2026-12-31")
                sku = st.text_input("SKU")
                marca = st.text_input("Marca")
            with c2:
                nombre_gen = st.text_input("Nombre Genérico")
                presentacion = st.selectbox("Presentación", ["Tabletas", "Cápsula", "Crema", "Suspensión", "Gotas", "Inyectable"])
                stock_min = st.number_input("Stock Mínimo", min_value=0, step=1)
                estatus = st.selectbox("Estatus", ["Activo", "Por caducar", "Agotado", "Inactivo"])
                dosis = st.text_input("Dosis")
                lote = st.text_input("Lote")
                lab = st.text_input("Laboratorio")
                
        enviado = st.form_submit_button("Ejecutar", type="primary")
        
        if enviado:
            try:
                conn = conectar()
                cur = conn.cursor()
                if accion == "Guardar Nuevo":
                    if not nombre_com.strip():
                        st.warning("El Nombre Comercial es obligatorio.")
                    else:
                        sql = """INSERT INTO Medicamentos 
                                 (nombreComercial, nombreGenerico, categoria, presentacion, precioUnitario, 
                                  stockMinimo, stockActual, estatus, caducidad, dosisGramaje, sku, lote, marca, laboratorio)
                                 VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
                        vals = (nombre_com, nombre_gen, categoria, presentacion, precio, stock_min, stock_act, estatus, caducidad, dosis, sku, lote, marca, lab)
                        cur.execute(sql, vals)
                        conn.commit()
                        st.success("Medicamento guardado correctamente.")
                        st.rerun()
                elif accion == "Modificar":
                    sql = """UPDATE Medicamentos SET 
                             nombreComercial=%s, nombreGenerico=%s, categoria=%s, presentacion=%s, precioUnitario=%s,
                             stockMinimo=%s, stockActual=%s, estatus=%s, caducidad=%s, dosisGramaje=%s, sku=%s, lote=%s, marca=%s, laboratorio=%s
                             WHERE idMedicamento=%s"""
                    vals = (nombre_com, nombre_gen, categoria, presentacion, precio, stock_min, stock_act, estatus, caducidad, dosis, sku, lote, marca, lab, id_med)
                    cur.execute(sql, vals)
                    conn.commit()
                    st.success("Medicamento modificado correctamente.")
                    st.rerun()
                elif accion == "Eliminar" and usuario == "admin_gerente":
                    cur.execute("DELETE FROM Medicamentos WHERE idMedicamento=%s", (id_med,))
                    conn.commit()
                    st.success("Medicamento eliminado correctamente.")
                    st.rerun()
                cur.close()
                conn.close()
            except Exception as e:
                st.error(f"Error: {e}")