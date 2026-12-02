import streamlit as st

from src import analisis, graficos
from src.comun import cargar, encabezado, filtros_laterales, grafico
from src.nombres import para_mostrar

st.set_page_config(page_title="Panamá y Panamá Oeste | ByteBricks", layout="wide")

encabezado(
    "03 / Zona metropolitana",
    "El peso de Panamá y Panamá Oeste",
    "Cuánto del total nacional ocurre en las dos provincias más pobladas.",
)

accidentes, totales_inec = cargar()
rango, filtrado = filtros_laterales(accidentes)
tabla = analisis.tabla_anio_provincia(filtrado)
peso = analisis.peso_zona_metropolitana(tabla)

nota = ""
if not peso.empty:
    nota = (
        f"En {peso.index[-1]}, Panamá y Panamá Oeste concentraron "
        f"{peso.iloc[-1]} % de los accidentes del país."
    )
grafico(graficos.barras_zonas(analisis.accidentes_por_zona(tabla)), nota)

st.subheader("Los datos")
st.write("Porcentaje del total que concentran Panamá y Panamá Oeste, por año:")
st.dataframe(para_mostrar(peso.rename("Peso (%)")), width="stretch")
