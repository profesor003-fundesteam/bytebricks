import streamlit as st

from src import analisis, graficos
from src.comun import cargar, encabezado, filtros_laterales, grafico

st.set_page_config(page_title="Panama y Panama Oeste | ByteBricks", layout="wide")

encabezado(
    "03 / Zona metropolitana",
    "El peso de Panama y Panama Oeste",
    "Cuanto del total nacional ocurre en las dos provincias mas pobladas.",
)

accidentes, totales_inec = cargar()
rango, filtrado = filtros_laterales(accidentes)
tabla = analisis.tabla_anio_provincia(filtrado)
peso = analisis.peso_zona_metropolitana(tabla)

nota = ""
if not peso.empty:
    nota = (
        f"En {peso.index[-1]}, Panama y Panama Oeste concentraron "
        f"{peso.iloc[-1]} % de los accidentes del pais."
    )
grafico(graficos.barras_zonas(analisis.accidentes_por_zona(tabla)), nota)

st.subheader("Los datos")
st.write("Porcentaje del total que concentran Panama y Panama Oeste, por anio:")
st.dataframe(peso.rename("Peso (%)"), width="stretch")
