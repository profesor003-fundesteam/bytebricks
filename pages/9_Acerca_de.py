import streamlit as st

from src.comun import encabezado

st.set_page_config(page_title="Acerca de | ByteBricks", layout="wide")

encabezado("Metodologia", "Acerca de este proyecto", "Que es, de donde salen los datos y que limites tiene.")

st.header("Que es")
st.write(
    "Este dashboard analiza los accidentes de transito en Panama entre 2016 y 2025, "
    "con datos oficiales del INEC: la tendencia nacional, las provincias, el peso de "
    "la zona metropolitana, un analisis estadistico por mes, tipo de accidente y lluvia, "
    "y las tasas por habitante y por vehiculo."
)

st.header("De donde salen los datos")
st.markdown(
    "- [Accidentes por provincia, 2016-2025 (INEC, Cuadro 1)]"
    "(https://www.inec.gob.pa/archivos/P070554752026081013111101.xlsx.pdf)\n"
    "- [Accidentes por mes y por clase (INEC, publicacion anual)]"
    "(https://www.inec.gob.pa/publicaciones/Default2.aspx?ID_CATEGORIA=5&ID_SUBCATEGORIA=40)\n"
    "- [Poblacion por provincia y comarca (INEC, estimaciones basadas en el Censo 2023)]"
    "(https://www.inec.gob.pa/publicaciones/Default3.aspx?ID_PUBLICACION=1374&ID_CATEGORIA=3&ID_SUBCATEGORIA=80)\n"
    "- [Automoviles en circulacion (INEC, publicacion anual Transporte)]"
    "(https://www.inec.gob.pa/publicaciones/Default2.aspx?ID_CATEGORIA=4&ID_SUBCATEGORIA=22)\n"
    "- [Lluvia mensual (NASA POWER)](https://power.larc.nasa.gov/)\n"
    "- [Portal de datos abiertos de Panama](https://www.datosabiertos.gob.pa)"
)
st.caption("Los datos del INEC vienen en PDF y se pasaron a CSV, verificados contra los totales publicados.")

st.header("Que es una tasa")
st.write(
    "Panama y Panama Oeste siempre tienen mas accidentes porque tienen mas habitantes. "
    "Una tasa divide los accidentes entre la poblacion de cada provincia y los expresa "
    "por cada 100 000 habitantes. Asi se pueden comparar provincias grandes y pequenas: "
    "por ejemplo, en 2025 Herrera pasa del puesto 7 por conteo al puesto 4 por tasa."
)
st.caption(
    "La poblacion sale del INEC; desde 2024 es una proyeccion. "
    "La tasa por 1 000 vehiculos se muestra solo como comparacion."
)

st.header("Limitaciones")
st.markdown(
    "- Son datos agregados por provincia y anio, no accidente por accidente.\n"
    "- Reflejan accidentes reportados, no necesariamente todos los ocurridos.\n"
    "- Las comarcas (Guna Yala, Embera y Ngabe Bugle) tienen cifras muy pequenas: "
    "los porcentajes pueden enganar y no se sacan conclusiones sin mas datos.\n"
    "- La tasa por vehiculo usa el registro de placas, que dice donde se matricula un carro "
    "y no donde circula: Panama Oeste y Darien salen con tasas infladas.\n"
    "- La lluvia es una estimacion de NASA POWER, no de estaciones: su analisis es exploratorio."
)

st.header("Relacion con la UNESCO")
st.write(
    "Usamos como marco la Recomendacion de la UNESCO sobre la Etica de la Inteligencia Artificial."
)
st.markdown(
    "- **Diversidad e inclusion:** la base incluye las comarcas indigenas y usamos tasas "
    "por habitante para que el conteo bruto no oculte a las zonas con menos poblacion.\n"
    "- **Transparencia:** cada dato tiene fuente y el dashboard lo verifica contra el INEC.\n"
    "- **Privacidad:** solo usamos datos agregados y publicos, sin informacion de personas.\n"
    "- **Supervision humana:** los numeros los calcula pandas y las personas del equipo "
    "los interpretan; la IA, cuando se integre, solo redactara."
)

st.header("Sobre la inteligencia artificial")
st.write(
    "Este dashboard todavia no usa IA: todos los numeros y graficos salen de calculos con "
    "pandas sobre datos del INEC. Estamos desarrollando una funcion que explique los "
    "resultados en palabras sencillas. Su regla es que la IA solo redacta cifras ya calculadas, "
    "y un control rechaza cualquier numero que no este en los datos."
)

st.header("Equipo ByteBricks")
st.markdown(
    "- **Marian Barba:** lider del proyecto, estadistica y documentacion\n"
    "- **Jose Brown:** datos y tasas\n"
    "- **Mauro Gonzalez:** dashboard y diseno visual\n"
    "- **Artemio Rodriguez:** inteligencia artificial y video"
)
st.caption("Samsung Innovation Campus, Certificacion en Python e Inteligencia Artificial.")
