"""Partes que comparten todas las paginas del dashboard."""

import streamlit as st

from src import datos

ESTILO = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,500;6..72,600&display=swap');

.seccion {
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #1428A0;
    margin-bottom: 0.4rem;
}
.titular {
    font-family: 'Newsreader', Georgia, serif;
    font-size: 2.6rem;
    font-weight: 600;
    line-height: 1.1;
    color: #0C1B28;
    margin: 0;
}
.bajada {
    font-size: 1.05rem;
    color: #5A6573;
    max-width: 46rem;
    margin: 0.6rem 0 0 0;
}
.regla {
    height: 3px;
    width: 72px;
    background: #1428A0;
    margin: 1.2rem 0 1.6rem 0;
}
.stApp h2, .stApp h3 {
    font-family: 'Newsreader', Georgia, serif;
    font-weight: 600;
    color: #0C1B28;
}
[data-testid="stMetric"] {
    border-top: 1px solid #D5DCE6;
    padding-top: 0.7rem;
}
[data-testid="stMetricLabel"] p {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #5A6573;
}
[data-testid="stMetricValue"] {
    font-family: 'Newsreader', Georgia, serif;
    font-size: 2.8rem;
    font-weight: 500;
    font-variant-numeric: tabular-nums;
    color: #0C1B28;
    margin-top: 0.35rem;
}
.marca {
    font-size: 0.72rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #5A6573;
    border-bottom: 1px solid #D5DCE6;
    padding-bottom: 0.8rem;
    margin-bottom: 0.4rem;
}
.marca b { color: #1428A0; }
.indice {
    border-top: 1px solid #D5DCE6;
    padding-top: 0.8rem;
    margin-top: 2.2rem;
}
.indice span {
    font-family: 'Newsreader', Georgia, serif;
    font-size: 1.8rem;
    color: #1428A0;
    display: block;
    line-height: 1;
}
.indice b {
    display: block;
    color: #0C1B28;
    margin: 0.5rem 0 0.2rem 0;
}
.indice p {
    font-size: 0.88rem;
    color: #5A6573;
    margin: 0;
}
</style>
"""


@st.cache_data
def cargar() -> tuple:
    return datos.cargar_accidentes(), datos.cargar_totales_inec()


def encabezado(seccion: str, titulo: str, bajada: str = "") -> None:
    """Encabezado de cada pagina: seccion en azul, titular y una frase de contexto."""
    st.markdown(ESTILO, unsafe_allow_html=True)
    st.sidebar.markdown(
        '<div class="marca"><b>ByteBricks</b><br>Accidentes de transito<br>Panama 2016-2025</div>',
        unsafe_allow_html=True,
    )
    texto_bajada = f'<p class="bajada">{bajada}</p>' if bajada else ""
    st.markdown(
        f'<div class="seccion">{seccion}</div>'
        f'<div class="titular">{titulo}</div>'
        f"{texto_bajada}"
        '<div class="regla"></div>',
        unsafe_allow_html=True,
    )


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