import streamlit as st

from src import datos, estadistica, graficos
from src.comun import encabezado

st.set_page_config(page_title="Estadistica | ByteBricks", layout="wide")

CON_TILDE = {
    "Panama": "Panamá", "Panama Oeste": "Panamá Oeste", "Cocle": "Coclé",
    "Colon": "Colón", "Chiriqui": "Chiriquí", "Darien": "Darién",
    "Embera": "Emberá", "Ngabe Bugle": "Ngäbe-Buglé",
}


@st.cache_data
def cargar_estadistica():
    return datos.cargar_accidentes_mes(), datos.cargar_accidentes_clase(), datos.cargar_lluvia()


mes, clase, lluvia = cargar_estadistica()

encabezado("05 / Estadistica", "Meses, tipo de accidente y lluvia", "Tres preguntas con pruebas estadisticas. Todos los numeros salen de pandas y scipy.")

st.header("Que meses son los peores")
indice = estadistica.indice_estacional(mes)
if indice.empty:
    st.info("No hay datos mensuales para calcular la estacionalidad.")
else:
    st.pyplot(graficos.barras_estacionalidad(indice))
    peor = indice.loc[indice["indice"].idxmax()]
    mejor = indice.loc[indice["indice"].idxmin()]
    st.write(
        f"El mes con mas accidentes es {graficos.MESES[int(peor['mes']) - 1]} "
        f"(indice {peor['indice']:.2f}) y el de menos es "
        f"{graficos.MESES[int(mejor['mes']) - 1]} (indice {mejor['indice']:.2f}). "
        "Un indice de 1,10 significa 10 % mas accidentes que un mes tipico de su anio."
    )
    efecto = estadistica.efecto_anio_atipico(mes)
    st.caption(
        "No se incluye 2020 porque fue un anio atipico por la pandemia: "
        f"incluirlo cambiaria el indice de algun mes hasta {efecto['diferencia'].abs().max():.3f}."
    )

st.header("El tipo de accidente depende de la provincia?")
proporcion = estadistica.proporcion_clase_por_provincia(clase)
chi = estadistica.chi_cuadrado_clase_provincia(clase)
st.pyplot(graficos.barras_clases(proporcion))
st.write(chi["interpretacion"])
mayor = chi["mayor_diferencia"]
st.caption(
    f"Mayor diferencia: {mayor['clase']} en {CON_TILDE.get(mayor['provincia'], mayor['provincia'])}. "
    "Las comarcas se dejan fuera porque sus cifras son muy pequenas."
)

st.header("Hay relacion entre la lluvia y los accidentes?")
correlacion = estadistica.correlacion_lluvia_accidentes(mes, lluvia)
resumen = estadistica.resumen_correlacion_lluvia(correlacion)
st.write(resumen["interpretacion"])
st.dataframe(correlacion, width="stretch")
st.caption(
    "La lluvia es una estimacion de NASA POWER, no de estaciones: el resultado es exploratorio. "
    "Una correlacion no prueba una causa."
)