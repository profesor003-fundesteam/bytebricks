import streamlit as st

from src.comun import encabezado

st.set_page_config(page_title="Acerca de | ByteBricks", layout="wide")

encabezado("Metodología", "Acerca de este proyecto", "Qué es, de dónde salen los datos y qué límites tiene.")

st.header("Qué es")
st.write(
    "Este dashboard analiza los accidentes de tránsito en Panamá entre 2016 y 2025, "
    "con datos oficiales del INEC: la tendencia nacional, las provincias, el peso de "
    "la zona metropolitana, un análisis estadístico por mes, tipo de accidente y lluvia, "
    "y las tasas por habitante y por vehículo."
)

st.header("De dónde salen los datos")
st.markdown(
    "- [Accidentes por provincia, 2016-2025 (INEC, Cuadro 1)]"
    "(https://www.inec.gob.pa/archivos/P070554752026081013111101.xlsx.pdf)\n"
    "- [Accidentes por mes y por clase (INEC, publicación anual)]"
    "(https://www.inec.gob.pa/publicaciones/Default2.aspx?ID_CATEGORIA=5&ID_SUBCATEGORIA=40)\n"
    "- [Población por provincia y comarca (INEC, estimaciones basadas en el Censo 2023)]"
    "(https://www.inec.gob.pa/publicaciones/Default3.aspx?ID_PUBLICACION=1374&ID_CATEGORIA=3&ID_SUBCATEGORIA=80)\n"
    "- [Automóviles en circulación (INEC, publicación anual Transporte)]"
    "(https://www.inec.gob.pa/publicaciones/Default2.aspx?ID_CATEGORIA=4&ID_SUBCATEGORIA=22)\n"
    "- [Lluvia mensual (NASA POWER)](https://power.larc.nasa.gov/)\n"
    "- [Portal de datos abiertos de Panamá](https://www.datosabiertos.gob.pa)"
)
st.caption("Los datos del INEC vienen en PDF y se pasaron a CSV, verificados contra los totales publicados.")

st.header("Qué es una tasa")
st.write(
    "Panamá y Panamá Oeste siempre tienen más accidentes porque tienen más habitantes. "
    "Una tasa divide los accidentes entre la población de cada provincia y los expresa "
    "por cada 100 000 habitantes. Así se pueden comparar provincias grandes y pequeñas: "
    "por ejemplo, en 2025 Herrera pasa del puesto 7 por conteo al puesto 4 por tasa."
)
st.caption(
    "La población sale del INEC; desde 2024 es una proyección. "
    "La tasa por 1 000 vehículos se muestra solo como comparación."
)

st.header("Limitaciones")
st.markdown(
    "- Son datos agregados por provincia y año, no accidente por accidente.\n"
    "- Reflejan accidentes reportados, no necesariamente todos los ocurridos.\n"
    "- Las comarcas (Guna Yala, Emberá y Ngäbe-Buglé) tienen cifras muy pequeñas: "
    "los porcentajes pueden engañar y no se sacan conclusiones sin más datos.\n"
    "- La tasa por vehículo usa el registro de placas, que dice donde se matricula un carro "
    "y no donde circula: Panamá Oeste y Darién salen con tasas infladas.\n"
    "- La lluvia es una estimación de NASA POWER, no de estaciones: su análisis es exploratorio."
)

st.header("Relación con la UNESCO")
st.write(
    "Usamos como marco la Recomendación de la UNESCO sobre la Ética de la Inteligencia Artificial."
)
st.markdown(
    "- **Diversidad e inclusión:** la base incluye las comarcas indígenas y usamos tasas "
    "por habitante para que el conteo bruto no oculte a las zonas con menos población.\n"
    "- **Transparencia:** cada dato tiene fuente y el dashboard lo verifica contra el INEC.\n"
    "- **Privacidad:** solo usamos datos agregados y públicos, sin información de personas.\n"
    "- **Supervisión humana:** los números los calcula pandas y las personas del equipo "
    "los interpretan; la IA no calcula cifras, solo ayuda a elegir la consulta y a redactar."
)

st.header("Sobre la inteligencia artificial")
st.write(
    "La página **Chat IA** responde preguntas sobre los datos: totales, comparaciones, "
    "tendencias, distribuciones y tasas. También estima cuántos accidentes podrían "
    "registrarse en una provincia en una época como fin de año o Carnaval, y propone "
    "medidas de prevención."
)
st.markdown(
    "- **Los números siempre los calcula Python.** Las tablas, los gráficos y las cifras "
    "salen de pandas sobre datos del INEC, nunca del modelo de IA.\n"
    "- **La IA es opcional.** Gemini o Groq solo eligen qué cálculo autorizado ejecutar "
    "y una frase de interpretación que el programa valida. Sin claves, el chat sigue "
    "funcionando con consultas locales.\n"
    "- **Las proyecciones son estimaciones.** Se muestran con su intervalo y se comprueban "
    "con años anteriores, pero no son certezas: los cambios de movilidad, de infraestructura "
    "o de registro pueden alterarlas."
)

st.header("Equipo ByteBricks")
st.markdown(
    "- **Marian Barba:** líder del proyecto, estadística y documentación\n"
    "- **José Brown:** datos y tasas\n"
    "- **Mauro González:** dashboard y diseño visual\n"
    "- **Artemio Rodríguez:** inteligencia artificial y video"
)
st.caption("Samsung Innovation Campus, Certificación en Python e Inteligencia Artificial.")
