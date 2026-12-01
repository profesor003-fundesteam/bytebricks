"""Automoviles en circulacion por provincia, 2016-2024 (INEC, Excel a CSV).

Uso: python -m src.vehiculos
Lee los Cuadros 2 y 4 de cada anio guardados en data/raw/inec_vehiculos/,
comprueba que coincidan provincia por provincia y escribe el CSV en
data/external/. La fuente no incluye las comarcas y no hay publicacion de 2025.
"""

import unicodedata
from pathlib import Path

import pandas as pd
import xlrd

from src.datos import RUTA_EXTERNAL, RUTA_RAW

RUTA_CUADROS = RUTA_RAW / "inec_vehiculos"
RUTA_SALIDA = RUTA_EXTERNAL / "vehiculos_provincia_anio.csv"
ANIOS = range(2016, 2025)

# Orden en que el INEC publica las provincias en ambos cuadros.
PROVINCIAS = [
    "Bocas del Toro", "Cocle", "Colon", "Chiriqui", "Darien", "Herrera",
    "Los Santos", "Panama", "Panama Oeste", "Veraguas",
]


def _texto(celda) -> str:
    """Quita tildes, puntos de relleno y caracteres danados de los .xls viejos."""
    ascii_ = unicodedata.normalize("NFKD", str(celda)).encode("ascii", "ignore").decode()
    return " ".join(ascii_.replace(".", " ").replace("-", " ").split())


def _es_provincia(texto: str, provincia: str) -> bool:
    # En el Cuadro 2 de 2017 se pierden las vocales finales con tilde ("Cocl", "Panam").
    if provincia == "Panama Oeste":
        return texto.startswith("Panam") and "Oeste" in texto
    if provincia == "Panama":
        return texto.startswith("Panam") and "Oeste" not in texto
    inicio = {"Cocle": "Cocl", "Chiriqui": "Chiriqu"}.get(provincia, provincia)
    return texto.startswith(inicio)


def _filas(ruta: Path) -> list:
    hoja = xlrd.open_workbook(ruta).sheet_by_index(0)
    return [hoja.row_values(i) for i in range(hoja.nrows)]


def leer_cuadro2(ruta: Path, anio: int) -> dict:
    """Total de automoviles por provincia segun el Cuadro 2 (clase de placa)."""
    filas = _filas(ruta)
    # Hasta 2018 el cuadro trae dos anios lado a lado; despues, solo uno.
    columna = next(
        (j for fila in filas[:8] for j, c in enumerate(fila) if str(c).startswith(f"{anio} (P)")),
        1,
    )
    inicio = next(i for i, f in enumerate(filas) if _texto(f[0]).startswith("TOTAL"))
    datos = [f for f in filas[inicio + 1:] if _texto(f[0]) and isinstance(f[columna], float)]
    valores = {}
    for provincia, fila in zip(PROVINCIAS, datos):
        if not _es_provincia(_texto(fila[0]), provincia):
            raise ValueError(f"{ruta.name}: se esperaba {provincia} y dice {_texto(fila[0])}")
        valores[provincia] = int(fila[columna])
    if len(valores) != len(PROVINCIAS) or sum(valores.values()) != int(filas[inicio][columna]):
        raise ValueError(f"{ruta.name}: las provincias no suman el total del cuadro")
    return valores


def leer_cuadro4(ruta: Path) -> dict:
    """Total de automoviles por provincia segun el Cuadro 4 (tipo de automovil)."""
    filas = _filas(ruta)
    i_nombres = next(
        i for i, f in enumerate(filas) if len(f) > 2 and _texto(f[2]).startswith("Bocas")
    )
    nombres = [_texto(c) for c in filas[i_nombres][2:12]]
    for provincia, nombre in zip(PROVINCIAS, nombres):
        # "Vera- guas" aparece partido en el cuadro de 2016.
        if not _es_provincia(nombre.replace("Vera guas", "Veraguas"), provincia):
            raise ValueError(f"{ruta.name}: se esperaba {provincia} y dice {nombre}")
    total = next(f for f in filas[i_nombres + 1:] if _texto(f[0]).startswith("TOTAL"))
    valores = {p: int(v) for p, v in zip(PROVINCIAS, total[2:12])}
    if sum(valores.values()) != int(total[1]):
        raise ValueError(f"{ruta.name}: las provincias no suman el total del cuadro")
    return valores


def extraer_vehiculos(carpeta: Path = RUTA_CUADROS, anios=ANIOS) -> pd.DataFrame:
    """Devuelve anio, provincia y vehiculos; falla si los dos cuadros difieren."""
    registros = []
    for anio in anios:
        placa = leer_cuadro2(carpeta / f"inec_vehiculos_{anio}_cuadro2.xls", anio)
        tipo = leer_cuadro4(carpeta / f"inec_vehiculos_{anio}_cuadro4.xls")
        distintas = [p for p in PROVINCIAS if placa[p] != tipo[p]]
        if distintas:
            raise ValueError(f"{anio}: los Cuadros 2 y 4 difieren en {distintas}")
        registros += [{"anio": anio, "provincia": p, "vehiculos": tipo[p]} for p in PROVINCIAS]
    return pd.DataFrame(registros)


def main() -> None:
    df = extraer_vehiculos()
    df.to_csv(RUTA_SALIDA, index=False, lineterminator="\n")
    print(f"{len(df)} filas escritas en {RUTA_SALIDA}")


if __name__ == "__main__":
    main()
