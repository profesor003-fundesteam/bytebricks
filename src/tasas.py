"""Tasas de accidentes por habitantes y por vehiculos.

Todas las funciones reciben la tabla de src.datos.unir_datos() y devuelven una
tabla nueva. La tasa principal es la de habitantes.
"""

import pandas as pd


def tasa_por_100mil_habitantes(datos: pd.DataFrame) -> pd.DataFrame:
    """Devuelve anio, provincia, accidentes, poblacion y tasa_100mil.

    Las cifras de las comarcas son muy pequenas: no se sacan conclusiones de
    ellas sin mas datos. Desde 2024 la poblacion es una proyeccion del INEC.
    """
    tabla = datos[["anio", "provincia", "accidentes", "poblacion"]].copy()
    tabla["tasa_100mil"] = tabla["accidentes"] / tabla["poblacion"] * 100_000
    return tabla


def tasa_por_mil_vehiculos(datos: pd.DataFrame) -> pd.DataFrame:
    """Devuelve anio, provincia, accidentes, vehiculos y tasa_mil_vehiculos.

    Solo trae las filas con dato de vehiculos (sin comarcas ni 2025).
    ADVERTENCIA: usar solo como comparacion. Los vehiculos salen del registro de
    placas y no dicen donde circulan; Panama Oeste y Darien aparecen con muy
    pocos y su tasa sale inflada.
    """
    columnas = ["anio", "provincia", "accidentes", "vehiculos"]
    tabla = datos[columnas].dropna(subset=["vehiculos"]).astype({"vehiculos": int})
    tabla["tasa_mil_vehiculos"] = tabla["accidentes"] / tabla["vehiculos"] * 1_000
    return tabla


def comparar_ranking(datos: pd.DataFrame, anio: int) -> pd.DataFrame:
    """Compara el puesto por conteo con el puesto por tasa en un anio.

    Devuelve provincia, accidentes, tasa_100mil, puesto_conteo, puesto_tasa y
    cambio_puesto, ordenado por la tasa. Un cambio_puesto positivo significa que
    la provincia queda mas arriba por tasa que por conteo.
    """
    tabla = tasa_por_100mil_habitantes(datos[datos["anio"] == anio])
    if tabla.empty:
        raise ValueError(f"No hay datos del anio {anio}")
    for columna, destino in (("accidentes", "puesto_conteo"), ("tasa_100mil", "puesto_tasa")):
        tabla[destino] = tabla[columna].rank(ascending=False, method="min").astype(int)
    tabla["cambio_puesto"] = tabla["puesto_conteo"] - tabla["puesto_tasa"]
    columnas = ["provincia", "accidentes", "tasa_100mil",
                "puesto_conteo", "puesto_tasa", "cambio_puesto"]
    return tabla.sort_values(["puesto_tasa", "provincia"])[columnas].reset_index(drop=True)


def cambio_tasa_desde(datos: pd.DataFrame, anio_base: int = 2019,
                      anio_final: int = 2025) -> pd.DataFrame:
    """Cuanto cambio la tasa por 100 000 habitantes entre dos anios.

    Devuelve provincia, tasa_base, tasa_final, cambio y cambio_pct, ordenado de
    la que mas empeoro (cambio mas alto) a la que mas mejoro. Un cambio negativo
    es una mejora. cambio_pct queda vacio si la tasa base es 0.
    """
    tasas = tasa_por_100mil_habitantes(datos)
    for anio in (anio_base, anio_final):
        if anio not in set(tasas["anio"]):
            raise ValueError(f"No hay datos del anio {anio}")
    base = tasas.loc[tasas["anio"] == anio_base, ["provincia", "tasa_100mil"]]
    final = tasas.loc[tasas["anio"] == anio_final, ["provincia", "tasa_100mil"]]
    tabla = base.merge(final, on="provincia", suffixes=("_base", "_final"), validate="one_to_one")
    tabla.columns = ["provincia", "tasa_base", "tasa_final"]
    tabla["cambio"] = tabla["tasa_final"] - tabla["tasa_base"]
    tabla["cambio_pct"] = tabla["cambio"] / tabla["tasa_base"].where(tabla["tasa_base"] != 0) * 100
    return tabla.sort_values("cambio", ascending=False).reset_index(drop=True)
