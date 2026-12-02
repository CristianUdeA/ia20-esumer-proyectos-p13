"""Interfaz Streamlit inicial; las reglas permanecen en FastAPI."""

import os

import httpx
import streamlit as st


API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(page_title="PQRS local", page_icon="📄")
st.title("Gestión local de PQRS")
st.caption("Use únicamente casos sintéticos mientras no exista una política aprobada.")

with st.form("clasificar-pqrs"):
    texto = st.text_area("Texto sintético de PQRS", max_chars=50000)
    submitted = st.form_submit_button("Clasificar")

if submitted:
    if not texto.strip():
        st.warning("Ingrese texto sintético para continuar.")
    else:
        try:
            response = httpx.post(
                f"{API_URL}/clasificar",
                json={"texto_pqrs": texto},
                timeout=30,
            )
            if response.is_success:
                st.json(response.json())
            else:
                st.error("La API no pudo procesar la solicitud; requiere revisión.")
        except httpx.HTTPError:
            st.error("La API local no está disponible; no se completó la operación.")
