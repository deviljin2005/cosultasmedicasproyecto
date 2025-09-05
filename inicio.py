import streamlit as st
from usuario import Usuario
from GestorArchivos import GestorArchivos
from consulta import Consulta
import pandas as pd
from fpdf import FPDF
import io

def sugerir_especialidad(motivo):
    motivo = motivo.lower()
    if any(p in motivo for p in ["cabeza", "mareo", "migraña", "visión"]):
        return "Neurología"
    elif any(p in motivo for p in ["garganta", "tos", "resfriado", "gripa", "pulmones"]):
        return "Otorrinolaringología"
    elif any(p in motivo for p in ["piel", "erupción", "grano", "mancha"]):
        return "Dermatología"
    elif any(p in motivo for p in ["estómago", "digestión", "náusea", "diarrea"]):
        return "Gastroenterología"
    elif any(p in motivo for p in ["corazón", "pecho", "palpitaciones"]):
        return "Cardiología"
    else:
        return "Medicina General"

usuarios_archivo = GestorArchivos("usuarios.json")
consultas_archivo = GestorArchivos("consultas.json")
usuarios = usuarios_archivo.cargar()
consultas = consultas_archivo.cargar()

st.set_page_config(page_title="Consultas Médicas", layout="centered")
st.markdown("""
    <style>
    .main {
        background-color: #f9f9f9;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown("## 🩺 Sistema de Consultas Médicas")
st.markdown("---")

if 'usuario' not in st.session_state:
    st.session_state.usuario = None

if st.session_state.usuario is None:
    opcion = st.radio("Selecciona una opción:", ["🔐 Login", "🆕 Registro"], horizontal=True)

    if opcion == "🔐 Login":
        st.subheader("Iniciar sesión")
        username = st.text_input("👤 Usuario")
        password = st.text_input("🔒 Contraseña", type="password")
        if st.button("Ingresar", use_container_width=True):
            if not username.strip() or not password.strip():
                st.warning("⚠️ Debes ingresar usuario y contraseña.")
            else:
                usuario_encontrado = next((u for u in usuarios if u['username'] == username and u['password'] == password), None)
                if usuario_encontrado:
                    st.session_state.usuario = Usuario(username, password)
                    st.success("✅ ¡Login exitoso!")
                    st.rerun()
                else:
                    st.error("❌ Usuario o contraseña incorrectos")

    elif opcion == "🆕 Registro":
        st.subheader("Crear una cuenta nueva")
        new_user = st.text_input("👤 Nuevo Usuario")
        new_pass = st.text_input("🔒 Nueva Contraseña", type="password")
        if st.button("Registrar", use_container_width=True):
            if not new_user.strip() or not new_pass.strip():
                st.warning("⚠️ Todos los campos son obligatorios.")
            elif any(u['username'] == new_user for u in usuarios):
                st.error("🚫 El usuario ya existe. Intenta con otro nombre.")
            else:
                usuarios.append({"username": new_user, "password": new_pass})
                usuarios_archivo.guardar(usuarios)
                st.success("✅ Usuario registrado con éxito")

else:
    st.sidebar.title("📋 Menú Principal")
    opcion = st.sidebar.radio("Navegación", ["📄 Ver Consultas", "➕ Agregar Consulta", "✏️ Editar/Eliminar", "👤 Perfil", "🚪 Cerrar Sesión"])

    if opcion == "📄 Ver Consultas":
        st.subheader("📋 Listado de Consultas")
        st.markdown("---")
        if consultas:
            df = pd.DataFrame(consultas)
            df.columns = ["ID", "Paciente", "Fecha", "Motivo", "Médico"]
            st.dataframe(df, use_container_width=True)

            # Exportar a PDF #
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", size=12)
            pdf.cell(200, 10, "Listado de Consultas", ln=True, align="C")

            for c in consultas:
                linea = f"ID: {c['id']} - Paciente: {c['paciente']} - Fecha: {c['fecha']} - Motivo: {c['motivo']} - Médico: {c['medico']}"
                pdf.multi_cell(0, 10, linea)

            # Guardar el PDF en memoria #
            pdf_output = io.BytesIO()
            pdf_output.write(pdf.output(dest='S').encode('latin1'))

            st.download_button(
                label="🖨️ Descargar PDF",
                data=pdf_output.getvalue(),
                file_name="consultas.pdf",
                mime="application/pdf"
            )

        else:
            st.info("🔎 No hay consultas registradas.")

    elif opcion == "➕ Agregar Consulta":
        st.subheader("📝 Nueva Consulta")
        st.markdown("---")
        col1, col2 = st.columns(2)
        with col1:
            paciente = st.text_input("👤 Nombre del Paciente")
            motivo = st.text_input("📄 Motivo de la Consulta")
            if motivo.strip():
                sugerencia = sugerir_especialidad(motivo)
                st.info(f"🧠 Sugerencia de especialidad médica: **{sugerencia}**")
        with col2:
            fecha = st.date_input("📅 Fecha de la Consulta")
            medico = st.text_input("👨‍⚕️ Médico Responsable")

        if st.button("💾 Guardar Consulta", use_container_width=True):
            if not paciente.strip() or not motivo.strip() or not medico.strip():
                st.warning("⚠️ Todos los campos son obligatorios.")
            else:
                nueva = Consulta(len(consultas) + 1, paciente.strip(), str(fecha), motivo.strip(), medico.strip())
                consultas.append(nueva.to_dict())
                consultas_archivo.guardar(consultas)
                st.success("✅ Consulta guardada exitosamente")

    elif opcion == "✏️ Editar/Eliminar":
        st.subheader("✏️ Editar o Eliminar Consulta")
        st.markdown("---")
        id_editar = st.number_input("🆔 Ingrese ID de Consulta a modificar", min_value=1, step=1)
        consulta = next((c for c in consultas if c['id'] == id_editar), None)
        if consulta:
            paciente = st.text_input("👤 Paciente", value=consulta['paciente'])
            fecha = st.text_input("📅 Fecha", value=consulta['fecha'])
            motivo = st.text_input("📄 Motivo", value=consulta['motivo'])
            medico = st.text_input("👨‍⚕️ Médico", value=consulta['medico'])

            col1, col2 = st.columns(2)
            with col1:
                if st.button("💾 Actualizar"):
                    if not paciente.strip() or not fecha.strip() or not motivo.strip() or not medico.strip():
                        st.warning("⚠️ Todos los campos deben estar completos.")
                    else:
                        consulta.update({
                            "paciente": paciente.strip(),
                            "fecha": fecha.strip(),
                            "motivo": motivo.strip(),
                            "medico": medico.strip()
                        })
                        consultas_archivo.guardar(consultas)
                        st.success("✅ Consulta actualizada")

            with col2:
                if st.button("🗑️ Eliminar"):
                    consultas = [c for c in consultas if c['id'] != id_editar]
                    consultas_archivo.guardar(consultas)
                    st.success("🗑️ Consulta eliminada")
                    st.rerun()

        else:
            st.warning("⚠️ Consulta no encontrada")

    elif opcion == "👤 Perfil":
        st.subheader("👤 Perfil del Usuario")
        st.markdown("---")
        st.info(f"Estás conectado como: **{st.session_state.usuario.username}**")

    elif opcion == "🚪 Cerrar Sesión":
        st.session_state.usuario = None
        st.rerun()
