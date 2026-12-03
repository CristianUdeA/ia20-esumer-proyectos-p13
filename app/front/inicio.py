"""Interfaz Streamlit local; todas las operaciones pasan por FastAPI."""

import hashlib

import httpx
import streamlit as st

from app.front.cliente_api import api_request


def show_api_error() -> None:
    st.error("La API local no está disponible; no se completó la operación.")


st.set_page_config(page_title="PQRS local", page_icon="📄", layout="wide")
st.title("Gestión local de PQRS")
st.caption(
    "Entorno académico: usa únicamente casos sintéticos. Los registros son "
    "volátiles y se eliminan al reiniciar FastAPI."
)

try:
    health_response = api_request("GET", "/salud")
    if health_response.is_success:
        health = health_response.json()
        st.sidebar.caption(f"API: {health['status']}")
        for component, state in health["components"].items():
            st.sidebar.write(f"{component}: {state}")
        if health["status"] != "ok":
            st.sidebar.warning("Servicio degradado: las acciones no disponibles requieren revisión.")
    else:
        st.sidebar.error("No fue posible verificar la salud de la API.")
except httpx.HTTPError:
    st.sidebar.error("API local no disponible.")

page = st.sidebar.radio("Módulo", ["Radicar", "Bandeja", "Revisión"])

if page == "Radicar":
    st.subheader("Radicar PQRS sintética")
    with st.form("radicar-pqrs"):
        texto = st.text_area("Texto de la PQRS", max_chars=50000)
        submitted = st.form_submit_button("Crear radicado")

    if submitted:
        if not texto.strip():
            st.warning("Ingrese un texto sintético para continuar.")
        else:
            try:
                response = api_request(
                    "POST", "/casos", json={"texto_pqrs": texto}
                )
                if response.is_success:
                    case = response.json()
                    st.success(f"Radicado: {case['radicado_id']}")
                    if case["revision_requerida"]:
                        st.warning("Requiere revisión humana.")
                    st.json(
                        {
                            "estado": case["estado"],
                            "tipo": case["tipo"],
                            "confianza": case["confianza"],
                        }
                    )
                elif response.status_code == 503:
                    st.error("El modelo local no está entrenado. Ejecute `uv run pqrs entrenar`.")
                else:
                    st.error("No se pudo radicar; la operación requiere revisión.")
            except httpx.HTTPError:
                show_api_error()

elif page == "Bandeja":
    st.subheader("Bandeja local")
    try:
        response = api_request("GET", "/casos")
        if response.is_success:
            cases = response.json()
            if cases:
                st.dataframe(
                    [
                        {
                            "Radicado": case["radicado_id"],
                            "Estado": case["estado"],
                            "Tipo": case["tipo"],
                            "Confianza": case["confianza"],
                            "Revisión": case["revision_requerida"],
                        }
                        for case in cases
                    ],
                    use_container_width=True,
                )
            else:
                st.info("No hay radicados en memoria.")
        else:
            st.error("No se pudo consultar la bandeja.")
    except httpx.HTTPError:
        show_api_error()

else:
    st.subheader("Revisión manual")
    try:
        response = api_request("GET", "/casos")
        if not response.is_success:
            st.error("No se pudo consultar la bandeja.")
        else:
            cases = response.json()
            if not cases:
                st.info("No hay casos para revisar.")
            else:
                ids = [case["radicado_id"] for case in cases]
                selected_id = st.selectbox("Radicado", ids)
                detail_response = api_request("GET", f"/casos/{selected_id}")
                if detail_response.is_success:
                    case = detail_response.json()
                    st.write("**Estado:**", case["estado"])
                    st.write("**Texto sintético:**", case["texto_pqrs"])
                    st.json(case["clasificacion"])
                    if case["borrador"] is None:
                        if st.button("Preparar borrador consultivo"):
                            draft_response = api_request(
                                "POST", f"/casos/{selected_id}/borrador"
                            )
                            if draft_response.is_success:
                                draft = draft_response.json()
                                if draft["estado"] == "sin fundamento":
                                    st.warning(
                                        "sin fundamento: no hay fuentes aprobadas. "
                                        "El borrador queda bloqueado."
                                    )
                                else:
                                    st.json(draft)
                            else:
                                st.error("No se pudo preparar el borrador.")
                    else:
                        draft = case["borrador"]
                        st.write("**Estado del borrador:**", draft["estado"])
                        if draft["texto_borrador"]:
                            final_text = st.text_area(
                                "Texto final revisado", value=draft["texto_borrador"]
                            )
                            reviewer = st.text_input("Persona revisora")
                            if st.button("Registrar aprobación local"):
                                digest = hashlib.sha256(
                                    final_text.encode("utf-8")
                                ).hexdigest()
                                approved = api_request(
                                    "POST",
                                    f"/casos/{selected_id}/borrador/aprobar",
                                    json={
                                        "aprobado_por": reviewer,
                                        "texto_final": final_text,
                                        "texto_final_hash": digest,
                                    },
                                )
                                if approved.is_success:
                                    st.success("Aprobación local registrada; no se envió.")
                                else:
                                    st.error(
                                        "Aprobación bloqueada: debe existir fundamento "
                                        "verificable."
                                    )
                        else:
                            st.warning(
                                "No hay texto fundado disponible; requiere revisión "
                                "manual. No existe envío desde esta aplicación."
                            )
                else:
                    st.error("No se pudo abrir el caso.")
    except httpx.HTTPError:
        show_api_error()
