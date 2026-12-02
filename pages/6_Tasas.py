import streamlit as st

from src import datos, graficos, tasas
from src.comun import encabezado, grafico
from src.nombres import para_mostrar, visible

st.set_page_config(page_title="Tasas | ByteBricks", layout="wide")


@st.cache_data
def cargar_tasas():
    return datos.unir_datos()


encabezado(
    "06 / Tasas",
    "Comparar de forma justa",
    "Panamá siempre tiene más accidentes porque tiene más gente. "
    "Dividir entre la población permite comparar provincias grandes y pequeñas.",
)

unidos = cargar_tasas()
anios = sorted(unidos["anio"].unique())
anio = st.select_slider("Año", options=anios, value=anios[-1], key="anio_tasas")

st.header("Accidentes por cada 100 000 habitantes")
por_habitante = tasas.tasa_por_100mil_habitantes(unidos[unidos["anio"] == anio])
primera = por_habitante.sort_values("tasa_100mil", ascending=False).iloc[0]
grafico(
    graficos.barras_tasa(por_habitante, subtitulo=f"Año {anio}"),
    f"En {anio}, {visible(primera['provincia'])} tuvo {primera['tasa_100mil']:,.0f} accidentes "
    "por cada 100 000 habitantes, la tasa más alta del país.",
)
nota_poblacion = " Desde 2024 la población es una proyección del INEC." if anio >= 2024 else ""
st.caption(
    "Las comarcas tienen cifras muy pequeñas: su tasa puede cambiar mucho con pocos casos."
    + nota_poblacion
)

st.header("¿Cambia el ranking?")
ranking = tasas.comparar_ranking(unidos, anio)
sube = ranking.sort_values("cambio_puesto", ascending=False).iloc[0]
if sube["cambio_puesto"] > 0:
    nota_ranking = (
        f"{visible(sube['provincia'])} es la que más sube: puesto {sube['puesto_conteo']} por conteo "
        f"y puesto {sube['puesto_tasa']} por tasa. Tiene pocos habitantes, pero muchos "
        "accidentes para su tamaño."
    )
else:
    nota_ranking = "En este año el orden por tasa es igual al orden por conteo."
grafico(graficos.pendiente_ranking(ranking), nota_ranking)

st.header("Qué provincias empeoraron desde 2019")
anio_final = max(anio, 2020)
cambio = tasas.cambio_tasa_desde(unidos, 2019, anio_final)
peor = cambio.iloc[0]
grafico(
    graficos.barras_cambio(cambio, 2019, anio_final),
    f"{visible(peor['provincia'])} es la que más empeoró: pasó de {peor['tasa_base']:,.0f} a "
    f"{peor['tasa_final']:,.0f} accidentes por 100 000 habitantes entre 2019 y {anio_final}.",
)
if anio_final != anio:
    st.caption("Para comparar contra 2019 se usa 2020 como año minimo.")

st.header("¿Y por cantidad de vehículos?")
por_vehiculo = tasas.tasa_por_mil_vehiculos(unidos)
anio_vehiculos = min(anio, por_vehiculo["anio"].max())
del_anio = por_vehiculo[por_vehiculo["anio"] == anio_vehiculos]
grafico(
    graficos.barras_tasa(
        del_anio, columna="tasa_mil_vehiculos",
        titulo="Accidentes por cada 1 000 vehículos", subtitulo=f"Año {anio_vehiculos}, sin comarcas",
        resaltar=False,
    ),
    "Solo sirve como comparación: los vehículos salen del registro de placas, que dice "
    "donde se matricula un carro y no donde circula.",
)
st.caption(
    "Panamá Oeste y Darién tienen pocos vehículos registrados y su tasa sale inflada. "
    + (f"El INEC aún no publica los vehículos de {anio}; se muestra {anio_vehiculos}."
       if anio_vehiculos != anio else "")
)

st.subheader("Los datos")
st.dataframe(
    para_mostrar(ranking.rename(columns={"tasa_100mil": "tasa por 100 000"}).round(1)),
    width="stretch",
    hide_index=True,
)
