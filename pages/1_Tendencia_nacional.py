import streamlit as st

from src import analisis, graficos
from src.comun import cargar, encabezado, filtros_laterales

st.set_page_config(page_title="Tendencia nacional | ByteBricks", layout="wide")
encabezado("02 / Provincias", "Donde ocurren los accidentes", "Panama concentra la mayoria, pero el conteo bruto favorece a las provincias con mas gente.")

accidentes, totales_inec = cargar()
rango, filtrado = filtros_laterales(accidentes)
total = analisis.total_por_anio(filtrado)


st.pyplot(graficos.linea_total(total))

if {2019, 2020}.issubset(total.index):
    e = analisis.efecto_2020(total)
    st.write(
        f"En 2020 los accidentes cayeron {abs(e['caida_2020'])} % frente a 2019. "
        f"Hasta {e['ultimo_anio']} se recuperaron {e['recuperacion']} % y el total quedo "
        f"{e['ultimo_vs_2019']} % respecto a 2019."
    )

st.dataframe(
    {"Total": total, "Variacion anual (%)": analisis.variacion_anual(total)},
    width="stretch",
)