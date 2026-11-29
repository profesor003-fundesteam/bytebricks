import streamlit as st

from src import analisis, graficos
from src.comun import cargar, encabezado, filtros_laterales

st.set_page_config(page_title="Provincias | ByteBricks", layout="wide")
encabezado("Provincias", "Que provincias concentran mas accidentes")

accidentes, totales_inec = cargar()
rango, filtrado = filtros_laterales(accidentes)
tabla = analisis.tabla_anio_provincia(filtrado)
resumen = analisis.resumen_provincias(filtrado)


st.pyplot(graficos.barras_provincias(resumen))
st.pyplot(graficos.mapa_calor(tabla))
st.dataframe(resumen, width="stretch")

if rango[0] != rango[1]:
    st.subheader(f"Crecimiento {rango[0]} a {rango[1]} (%)")
    st.caption("Se excluyen las provincias que parten de 0 accidentes.")
    st.dataframe(analisis.crecimiento_periodo(tabla, *rango), width="stretch")