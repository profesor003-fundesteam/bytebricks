"""Poblacion por provincia y comarca al 1 de julio (Cuadro 3 del INEC, Excel a CSV).

Uso: python -m src.poblacion
Lee el Excel guardado en data/raw/inec_poblacion/, comprueba que las 13 unidades
sumen el total que publica el INEC y escribe el CSV en data/external/.
Segun la nota del cuadro, hasta 2023 son estimaciones y desde 2024 proyecciones.
"""

import unicodedata
from pathlib import Path

import openpyxl
import pandas as pd

from src.datos import RUTA_EXTERNAL, RUTA_RAW

RUTA_EXCEL = RUTA_RAW / "inec_poblacion" / "inec_cuadro3_poblacion_2000_2050.xlsx"
RUTA_SALIDA = RUTA_EXTERNAL / "poblacion_provincia_anio.csv"
ANIOS = range(2016, 2026)

# Orden de las columnas en el cuadro. El INEC aun llama Kuna Yala a Guna Yala.
COLUMNAS_INEC = [
    "Bocas del Toro", "Cocle", "Colon", "Chiriqui", "Darien", "Herrera",
    "Los Santos", "Panama", "Panama Oeste", "Veraguas",
    "Kuna Yala", "Embera", "Ngabe Bugle",
]
NOMBRES_BASE = {"Kuna Yala": "Guna Yala"}


def _normalizar(texto) -> str:
    """Quita tildes y espacios repetidos."""
    sin_tildes = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return " ".join(sin_tildes.split())


def extraer_poblacion(ruta: Path = RUTA_EXCEL, anios=ANIOS) -> pd.DataFrame:
    """Devuelve anio, provincia, poblacion y origen para las 13 unidades."""
    hoja = openpyxl.load_workbook(ruta, data_only=True)["RESUMEN"]
    filas = list(hoja.iter_rows(values_only=True))

    encabezado = next((f for f in filas if f[2] and _normalizar(f[2]) == "Bocas del Toro"), None)
    if encabezado is None or [_normalizar(c) for c in encabezado[2:15]] != COLUMNAS_INEC:
        raise ValueError("Las columnas del cuadro no estan en el orden esperado")

    # El cuadro repite los anios en tres bloques (total y por sexo). El primero es el total.
    por_anio = {}
    for fila in filas:
        if fila[0] in anios and fila[0] not in por_anio:
            por_anio[fila[0]] = fila

    registros = []
    for anio in anios:
        if anio not in por_anio:
            raise ValueError(f"El cuadro no trae el anio {anio}")
        total, valores = por_anio[anio][1], por_anio[anio][2:15]
        if sum(valores) != total:
            raise ValueError(f"{anio}: las 13 unidades suman {sum(valores)} y el total es {total}")
        for nombre, valor in zip(COLUMNAS_INEC, valores):
            registros.append({
                "anio": anio,
                "provincia": NOMBRES_BASE.get(nombre, nombre),
                "poblacion": int(valor),
                "origen": "dato",
            })
    return pd.DataFrame(registros)


def main() -> None:
    df = extraer_poblacion()
    df.to_csv(RUTA_SALIDA, index=False, lineterminator="\n")
    print(f"{len(df)} filas escritas en {RUTA_SALIDA}")


if __name__ == "__main__":
    main()
