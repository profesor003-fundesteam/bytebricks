"""Dashboard de accidentes de transito en Panama (ByteBricks).

Ejecutar con: streamlit run app.py
"""

import streamlit as st

from src import analisis
from src.comun import cargar, filtros_laterales

st.set_page_config(page_title="ByteBricks | Accidentes en Panama", layout="wide")

accidentes, totales_inec = cargar()
rango, filtrado = filtros_laterales(accidentes)
total = analisis.total_por_anio(filtrado)
resumen = analisis.resumen_provincias(filtrado)

st.title("Accidentes de transito en Panama, 2016-2025")
st.caption(
    "Equipo ByteBricks. Samsung Innovation Campus, Certificacion en Python e Inteligencia Artificial. "
    "Fuente: INEC, con datos del Departamento de Operaciones del Transito de la Policia Nacional."
)

col1, col2, col3 = st.columns(3)
col1.metric(f"Accidentes en {rango[1]}", f"{total[rango[1]]:,}")
if rango[0] != rango[1]:
    variacion = analisis.variacion_anual(total).iloc[-1]
    col2.metric("Variacion frente al anio anterior", f"{variacion:.1f} %")
col3.metric("Provincia con mas accidentes", resumen.index[0])

st.info("Usa el menu de la izquierda para ver cada seccion del analisis.")