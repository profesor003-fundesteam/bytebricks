"""Partes que comparten todas las paginas del dashboard."""

import streamlit as st

from src import datos


@st.cache_data
def cargar() -> tuple:
    return datos.cargar_accidentes(), datos.cargar_totales_inec()


def filtros_laterales(accidentes):
    """Dibuja los filtros en la barra lateral y devuelve los datos filtrados."""
    anios = sorted(accidentes["anio"].unique())
    provincias = sorted(accidentes["provincia"].unique())

    with st.sidebar:
        st.header("Filtros")
        rango = st.slider(
            "Rango de anios", anios[0], anios[-1], (anios[0], anios[-1]), key="rango"
        )
        seleccion = st.multiselect(
            "Provincias y comarcas", provincias, default=provincias, key="seleccion"
        )

    if not seleccion:
        st.warning("Selecciona al menos una provincia o comarca.")
        st.stop()

    filtrado = accidentes[
        accidentes["anio"].between(*rango) & accidentes["provincia"].isin(seleccion)
    ]
    return rango, filtrado 