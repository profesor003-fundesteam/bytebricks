import streamlit as st

from src import analisis, graficos
from src.comun import cargar, encabezado, filtros_laterales, grafico

st.set_page_config(page_title="Provincias | ByteBricks", layout="wide")

encabezado(
    "02 / Provincias",
    "Donde ocurren los accidentes",
    "Panama concentra la mayoria, pero el conteo bruto favorece a las provincias con mas gente.",
)

accidentes, totales_inec = cargar()
rango, filtrado = filtros_laterales(accidentes)
tabla = analisis.tabla_anio_provincia(filtrado)
resumen = analisis.resumen_provincias(filtrado)

primera = resumen.index[0]
porcentaje = resumen["total"].iloc[0] / resumen["total"].sum() * 100
grafico(
    graficos.barras_provincias(resumen),
    f"{primera} concentra {porcentaje:.0f} % de los accidentes del periodo seleccionado.",
)
grafico(
    graficos.mapa_calor(tabla),
    "Cada fila es una provincia y cada columna un anio. "
    "Un tono mas oscuro significa mas accidentes.",
)

st.subheader("Los datos")
st.dataframe(resumen, width="stretch")

if rango[0] != rango[1]:
    st.subheader(f"Crecimiento {rango[0]} a {rango[1]} (%)")
    st.caption("Se excluyen las provincias que parten de 0 accidentes.")
    st.dataframe(analisis.crecimiento_periodo(tabla, *rango), width="stretch")
    
