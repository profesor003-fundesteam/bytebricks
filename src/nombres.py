"""Nombres para mostrar en pantalla.

La base de datos usa nombres sin tildes a proposito (Panama, Colon, Colision, anio)
para que las tablas se unan sin errores. Esos nombres son llaves: el codigo las usa
para filtrar y agrupar y no se cambian. Este modulo solo traduce lo que una persona
lee: etiquetas de graficos, encabezados de tablas y listas de seleccion.
"""

import pandas as pd

MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre")

CON_TILDE = {
    "Panama": "Panamá",
    "Panama Oeste": "Panamá Oeste",
    "Cocle": "Coclé",
    "Colon": "Colón",
    "Chiriqui": "Chiriquí",
    "Darien": "Darién",
    "Embera": "Emberá",
    "Ngabe Bugle": "Ngäbe-Buglé",
    "Resto del pais": "Resto del país",
    "Colision": "Colisión",
}

ENCABEZADOS = {
    "anio": "Año",
    "provincia": "Provincia",
    "total": "Total",
    "promedio_anual": "Promedio anual",
    "porcentaje": "Porcentaje (%)",
    "total_nacional": "Total nacional",
    "accidentes": "Accidentes",
    "coincide": "Coincide",
    "correlacion": "Correlación",
    "meses": "Meses",
    "tasa por 100 000": "Tasa por 100 000",
    "puesto_conteo": "Puesto por conteo",
    "puesto_tasa": "Puesto por tasa",
    "cambio_puesto": "Cambio de puesto",
}


def visible(nombre):
    """Nombre con tilde para mostrar. Si no esta en el diccionario, queda igual."""
    return CON_TILDE.get(nombre, nombre) if isinstance(nombre, str) else nombre


def encabezado(nombre):
    """Encabezado legible de una columna o de un indice."""
    if isinstance(nombre, str):
        return ENCABEZADOS.get(nombre, visible(nombre))
    return nombre


def para_mostrar(tabla):
    """Copia de la tabla lista para st.dataframe: tildes en nombres y encabezados en espanol.

    No modifica la tabla original, asi que los calculos siguen usando las llaves.
    """
    copia = tabla.to_frame() if isinstance(tabla, pd.Series) else tabla.copy()
    copia = copia.rename(index=visible, columns=encabezado)
    copia.index = copia.index.set_names([encabezado(n) for n in copia.index.names])
    for columna in copia.columns:
        if pd.api.types.is_object_dtype(copia[columna]) or pd.api.types.is_string_dtype(copia[columna]):
            copia[columna] = copia[columna].map(visible)
    return copia
