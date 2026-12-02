import pandas as pd
import streamlit as st

from src import analisis, graficos
from src.comun import cargar, encabezado, filtros_laterales, grafico
from src.nombres import para_mostrar

st.set_page_config(page_title="Tendencia nacional | ByteBricks", layout="wide")

encabezado(
    "01 / Tendencia",
    "Diez años de accidentes",
    "La pandemia cortó la serie en 2020; desde entonces el total sube cada año.",
)

accidentes, totales_inec = cargar()
rango, filtrado = filtros_laterales(accidentes)
total = analisis.total_por_anio(filtrado)

nota = ""
if {2019, 2020}.issubset(total.index):
    e = analisis.efecto_2020(total)
    nota = (
        f"En 2020 los accidentes cayeron {abs(e['caida_2020'])} % frente a 2019. "
        f"Hasta {e['ultimo_anio']} se recuperaron {e['recuperacion']} % y el total quedó "
        f"{e['ultimo_vs_2019']} % respecto a 2019."
    )
grafico(graficos.linea_total(total), nota)

st.subheader("Los datos")
st.dataframe(
    para_mostrar(pd.DataFrame({"Total": total, "Variación anual (%)": analisis.variacion_anual(total)})),
    width="stretch",
)
