import streamlit as st

from src import datos
from src.comun import cargar, encabezado
from src.nombres import para_mostrar

st.set_page_config(page_title="Verificación de datos | ByteBricks", layout="wide")

accidentes, totales_inec = cargar()

encabezado("04 / Verificación", "Los datos cuadran con el INEC", "Sumamos las provincias y comparamos con el total oficial de cada año.")

st.write("La suma de las provincias debe coincidir con el total publicado por el INEC.")
verificacion = datos.verificar_totales(accidentes, totales_inec)
st.dataframe(para_mostrar(verificacion), width="stretch")

if verificacion["coincide"].all():
    st.success("Los totales coinciden en todos los años.")
else:
    st.error("Hay años donde la suma no coincide con el INEC.")
        
