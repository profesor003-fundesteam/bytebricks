import streamlit as st

from src.comun import encabezado

st.set_page_config(page_title="Acerca de | ByteBricks", layout="wide")

encabezado("Metodologia", "Acerca de este proyecto", "Que es, de donde salen los datos y que limites tiene.")

st.header("Que es")
st.write(
    "Este dashboard analiza los accidentes de transito en Panama entre 2016 y 2025, "
    "con datos oficiales del INEC. En lugar de solo contar accidentes por provincia, "
    "compara las provincias de forma justa, tomando en cuenta cuanta gente vive en cada una."
)

st.header("De donde salen los datos")
st.markdown(
    "- [Accidentes por provincia, 2016-2025 (INEC, Cuadro 1)]"
    "(https://www.inec.gob.pa/archivos/P070554752026081013111101.xlsx.pdf)\n"
    "- [Accidentes por mes y clase, 2025 (INEC)]"
    "(https://www.inec.gob.pa/archivos/P070554752026081013114102.xlsx.pdf)\n"
    "- [Accidentes por mes, 2024 (INEC)]"
    "(https://www.inec.gob.pa/archivos/P070554752025092313213002.pdf)\n"
    "- [Portal de datos abiertos de Panama](https://www.datosabiertos.gob.pa)"
)
st.caption("Los datos del INEC vienen en PDF y se pasaron a CSV, verificados contra los totales publicados.")

st.header("Que es una tasa")
st.write(
    "Panama y Panama Oeste siempre tienen mas accidentes porque tienen mas habitantes. "
    "Una tasa divide los accidentes entre la poblacion (por cada 100 mil habitantes), "
    "y asi se pueden comparar provincias grandes y pequenas."
)

st.header("Limitaciones")
st.markdown(
    "- Son datos agregados por provincia y anio, no accidente por accidente.\n"
    "- Reflejan accidentes reportados, no necesariamente todos los ocurridos.\n"
    "- Las comarcas (Guna Yala, Embera y Ngabe Bugle) tienen cifras muy pequenas: "
    "los porcentajes pueden enganar y no se sacan conclusiones sin mas datos.\n"
    "- La tasa por vehiculo es solo una comparacion, porque el registro de placas la distorsiona."
)

st.header("Relacion con la UNESCO")
st.write(
    "Usamos como marco la Recomendacion de la UNESCO sobre la Etica de la Inteligencia Artificial."
)
st.markdown(
    "- **Diversidad e inclusion:** incluimos las comarcas indigenas y usamos tasas para que "
    "el conteo bruto no oculte a las zonas con menos poblacion.\n"
    "- **Supervision humana:** la IA no decide nada, solo explica numeros que ya calculo pandas.\n"
    "- **Transparencia:** cada dato tiene fuente y el dashboard lo verifica contra el INEC."
)

st.header("Equipo ByteBricks")
st.markdown(
    "- **Marian Barba:** lider del proyecto, estadistica y documentacion\n"
    "- **Jose Brown:** datos y tasas\n"
    "- **Mauro Gonzalez:** dashboard y diseno visual\n"
    "- **Artemio Rodriguez:** inteligencia artificial y video"
)
st.caption("Samsung Innovation Campus, Certificacion en Python e Inteligencia Artificial.")