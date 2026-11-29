import streamlit as st

from src import datos
from src.comun import cargar, encabezado

st.set_page_config(page_title="Verificacion de datos | ByteBricks", layout="wide")

accidentes, totales_inec = cargar()

encabezado("04 / Verificacion", "Los datos cuadran con el INEC", "Sumamos las provincias y comparamos con el total oficial de cada anio.")

st.write("La suma de las provincias debe coincidir con el total publicado por el INEC.")
verificacion = datos.verificar_totales(accidentes, totales_inec)
st.dataframe(verificacion, width="stretch")

if verificacion["coincide"].all():
    st.success("Los totales coinciden en todos los anios.")
else:
    st.error("Hay anios donde la suma no coincide con el INEC.")
        
