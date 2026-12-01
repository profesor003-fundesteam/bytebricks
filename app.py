"""Dashboard de accidentes de transito en Panama (ByteBricks).

Ejecutar con: streamlit run app.py
"""

import streamlit as st

from src import analisis
from src.comun import cargar, encabezado, filtros_laterales

st.set_page_config(page_title="ByteBricks | Accidentes en Panama", layout="wide")

SECCIONES = [
    ("01", "Tendencia", "Diez anios de accidentes y el efecto de la pandemia."),
    ("02", "Provincias", "Donde ocurren y cuanto crecio cada una."),
    ("03", "Zona metropolitana", "El peso de Panama y Panama Oeste."),
    ("04", "Verificacion", "Nuestra base comparada con el total del INEC."),
    ("05", "Estadistica", "Meses, tipo de accidente y lluvia."),
    ("06", "Tasas", "Comparar provincias por habitante y por vehiculo."),
]

encabezado(
    "Reporte de datos / INEC",
    "Accidentes de transito en Panama, 2016-2025",
    "Un dashboard del equipo ByteBricks para el Samsung Innovation Campus. "
    "Diez anios de accidentes con datos oficiales del INEC.",
)

accidentes, totales_inec = cargar()
rango, filtrado = filtros_laterales(accidentes)
total = analisis.total_por_anio(filtrado)
resumen = analisis.resumen_provincias(filtrado)

col1, col2, col3 = st.columns(3)
col1.metric(f"Accidentes en {rango[1]}", f"{total[rango[1]]:,}")
if rango[0] != rango[1]:
    variacion = analisis.variacion_anual(total).iloc[-1]
    col2.metric("Variacion frente al anio anterior", f"{variacion:.1f} %")
col3.metric("Provincia con mas accidentes", resumen.index[0])

for col, (numero, titulo, texto) in zip(st.columns(len(SECCIONES)), SECCIONES):
    col.markdown(
        f'<div class="indice"><span>{numero}</span><b>{titulo}</b><p>{texto}</p></div>',
        unsafe_allow_html=True,
    )
