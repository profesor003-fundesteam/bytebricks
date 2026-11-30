"""Carga y validacion de los datos de accidentes de transito (INEC)."""

from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
RUTA_RAW = RAIZ / "data" / "raw"
RUTA_EXTERNAL = RAIZ / "data" / "external"

COLUMNAS_ACCIDENTES = {"anio", "provincia", "accidentes"}
COMARCAS = {"Guna Yala", "Embera", "Ngabe Bugle"}
# El INEC no habia publicado los vehiculos de 2025 al 29 de noviembre de 2026.
ANIOS_SIN_VEHICULOS = {2025}
LLAVE = ["anio", "provincia"]


def cargar_accidentes(ruta: Path = RUTA_RAW / "accidentes_provincia_anio.csv") -> pd.DataFrame:
    """Devuelve accidentes por provincia y anio en formato largo."""
    df = pd.read_csv(ruta)
    faltantes = COLUMNAS_ACCIDENTES - set(df.columns)
    if faltantes:
        raise ValueError(f"Faltan columnas en {ruta.name}: {sorted(faltantes)}")
    df = df.astype({"anio": int, "accidentes": int})
    if df.isnull().any().any():
        raise ValueError("El archivo de accidentes tiene valores nulos")
    if df.duplicated(["anio", "provincia"]).any():
        raise ValueError("Hay filas duplicadas por anio y provincia")
    return df


def cargar_totales_inec(ruta: Path = RUTA_RAW / "totales_inec_por_anio.csv") -> pd.DataFrame:
    """Devuelve el total nacional por anio tal como lo publica el INEC."""
    return pd.read_csv(ruta)


def verificar_totales(accidentes: pd.DataFrame, totales: pd.DataFrame) -> pd.DataFrame:
    """Compara la suma de provincias contra el total publicado por el INEC."""
    suma = accidentes.groupby("anio", as_index=False)["accidentes"].sum()
    out = totales.merge(suma, on="anio", how="outer")
    out["coincide"] = out["total_nacional"] == out["accidentes"]
    return out


def _leer_externo(ruta: Path, columnas: set) -> pd.DataFrame:
    df = pd.read_csv(ruta)
    faltantes = columnas - set(df.columns)
    if faltantes:
        raise ValueError(f"Faltan columnas en {ruta.name}: {sorted(faltantes)}")
    if df.isnull().any().any():
        raise ValueError(f"{ruta.name} tiene valores nulos")
    return df


def cargar_accidentes_mes(ruta: Path = RUTA_EXTERNAL / "accidentes_mes_provincia.csv") -> pd.DataFrame:
    """Devuelve anio, mes, provincia, valor y medida (accidentes, heridos o muertos)."""
    return _leer_externo(ruta, {"anio", "mes", "provincia", "valor", "medida"})


def cargar_accidentes_clase(ruta: Path = RUTA_EXTERNAL / "accidentes_clase_provincia.csv") -> pd.DataFrame:
    """Devuelve anio, provincia, clase y accidentes (cuatro clases comparables)."""
    return _leer_externo(ruta, {"anio", "provincia", "clase", "accidentes"})


def cargar_lluvia(ruta: Path = RUTA_EXTERNAL / "lluvia_mes_provincia.csv") -> pd.DataFrame:
    """Devuelve anio, mes, provincia y lluvia_mm (10 provincias, sin comarcas)."""
    return _leer_externo(ruta, {"anio", "mes", "provincia", "lluvia_mm"})


def cargar_poblacion(ruta: Path = RUTA_EXTERNAL / "poblacion_provincia_anio.csv") -> pd.DataFrame:
    """Devuelve anio, provincia, poblacion y origen (13 provincias y comarcas)."""
    return _leer_externo(ruta, {"anio", "provincia", "poblacion", "origen"})


def cargar_vehiculos(ruta: Path = RUTA_EXTERNAL / "vehiculos_provincia_anio.csv") -> pd.DataFrame:
    """Devuelve anio, provincia y vehiculos (sin comarcas)."""
    return _leer_externo(ruta, {"anio", "provincia", "vehiculos"})


def _validar_llave(tabla: pd.DataFrame, base: pd.DataFrame, nombre: str) -> None:
    """Rechaza duplicados y filas cuyo anio y provincia no existan en la base."""
    if tabla.duplicated(LLAVE).any():
        raise ValueError(f"{nombre}: hay filas duplicadas por anio y provincia")
    sobran = set(zip(tabla["anio"], tabla["provincia"])) - set(zip(base["anio"], base["provincia"]))
    if sobran:
        raise ValueError(f"{nombre}: filas que no estan en la base: {sorted(sobran)[:5]}")


def unir_datos(accidentes: pd.DataFrame = None, poblacion: pd.DataFrame = None,
               vehiculos: pd.DataFrame = None) -> pd.DataFrame:
    """Une accidentes, poblacion y vehiculos por anio y provincia.

    Devuelve anio, provincia, accidentes, poblacion y vehiculos. Los vehiculos
    quedan vacios solo en las comarcas y en los anios sin publicacion.
    """
    accidentes = cargar_accidentes() if accidentes is None else accidentes
    poblacion = cargar_poblacion() if poblacion is None else poblacion
    vehiculos = cargar_vehiculos() if vehiculos is None else vehiculos
    _validar_llave(accidentes, accidentes, "accidentes")
    _validar_llave(poblacion, accidentes, "poblacion")
    _validar_llave(vehiculos, accidentes, "vehiculos")

    unida = accidentes[LLAVE + ["accidentes"]].merge(
        poblacion[LLAVE + ["poblacion"]], on=LLAVE, how="left", validate="one_to_one"
    ).merge(vehiculos[LLAVE + ["vehiculos"]], on=LLAVE, how="left", validate="one_to_one")

    if unida["poblacion"].isnull().any():
        raise ValueError("Falta poblacion en algun anio y provincia de la base")
    se_espera_vacio = unida["provincia"].isin(COMARCAS) | unida["anio"].isin(ANIOS_SIN_VEHICULOS)
    if not (unida["vehiculos"].isnull() == se_espera_vacio).all():
        raise ValueError("Hay vehiculos vacios o presentes donde no se esperaba")
    return unida
