import streamlit as st

from src import datos, estadistica, graficos
from src.comun import encabezado, grafico
from src.nombres import para_mostrar, visible

st.set_page_config(page_title="Estadística | ByteBricks", layout="wide")


@st.cache_data
def cargar_estadistica():
    return datos.cargar_accidentes_mes(), datos.cargar_accidentes_clase(), datos.cargar_lluvia()


encabezado(
    "05 / Estadística",
    "Meses, tipo de accidente y lluvia",
    "Tres preguntas con pruebas estadísticas. Todos los números salen de pandas y scipy.",
)

mes, clase, lluvia = cargar_estadistica()

st.header("Qué meses son los peores")
indice = estadistica.indice_estacional(mes)
if indice.empty:
    st.info("No hay datos mensuales para calcular la estacionalidad.")
else:
    peor = indice.loc[indice["indice"].idxmax()]
    mejor = indice.loc[indice["indice"].idxmin()]
    grafico(
        graficos.barras_estacionalidad(indice),
        f"{graficos.MESES[int(peor['mes']) - 1]} es el peor mes "
        f"(índice {peor['indice']:.2f}) y {graficos.MESES[int(mejor['mes']) - 1]} el más "
        f"tranquilo ({mejor['indice']:.2f}). Un índice de 1,10 significa 10 % más "
        "accidentes que un mes típico de su año.",
    )
    efecto = estadistica.efecto_anio_atipico(mes)
    st.caption(
        "No se incluye 2020 porque fue un año atípico por la pandemia: "
        f"incluirlo cambiaría el índice de algún mes hasta {efecto['diferencia'].abs().max():.3f}."
    )

st.header("¿El tipo de accidente depende de la provincia?")
proporcion = estadistica.proporcion_clase_por_provincia(clase)
chi = estadistica.chi_cuadrado_clase_provincia(clase)
grafico(graficos.barras_clases(proporcion), chi["interpretacion"])
mayor = chi["mayor_diferencia"]
st.caption(
    f"Mayor diferencia: {visible(mayor['clase'])} en {visible(mayor['provincia'])}. "
    "Las comarcas se dejan fuera porque sus cifras son muy pequeñas."
)

st.header("¿Hay relación entre la lluvia y los accidentes?")
correlacion = estadistica.correlacion_lluvia_accidentes(mes, lluvia)
resumen = estadistica.resumen_correlacion_lluvia(correlacion)
st.write(resumen["interpretacion"])
st.dataframe(para_mostrar(correlacion), width="stretch")
st.caption(
    "La lluvia es una estimación de NASA POWER, no de estaciones: el resultado es exploratorio. "
    "Una correlación no prueba una causa."
)
