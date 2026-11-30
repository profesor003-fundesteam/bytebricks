import openpyxl
import pandas as pd
import pytest

from src import poblacion
from src.datos import cargar_accidentes


def test_csv_poblacion_tiene_13_unidades_por_10_anios():
    df = pd.read_csv(poblacion.RUTA_SALIDA)
    assert len(df) == 130
    assert (df.groupby("anio")["provincia"].nunique() == 13).all()
    assert not df.duplicated(["anio", "provincia"]).any()
    assert df.notna().all().all() and (df["poblacion"] > 0).all()
    assert set(df["origen"]) == {"dato"}


def test_csv_poblacion_usa_los_mismos_pares_que_la_base():
    df = pd.read_csv(poblacion.RUTA_SALIDA)
    base = cargar_accidentes()
    assert set(zip(df["anio"], df["provincia"])) == set(zip(base["anio"], base["provincia"]))


def test_csv_poblacion_suma_el_total_nacional_del_inec():
    # Columna Total del Cuadro 3, copiada aparte para detectar cambios en el CSV.
    totales = {
        2016: 4052058, 2017: 4128000, 2018: 4201112, 2019: 4269777, 2020: 4331049,
        2021: 4385682, 2022: 4440735, 2023: 4496166, 2024: 4548681, 2025: 4598365,
    }
    df = pd.read_csv(poblacion.RUTA_SALIDA)
    assert df.groupby("anio")["poblacion"].sum().to_dict() == totales


def test_csv_poblacion_se_reproduce_desde_el_excel():
    guardado = pd.read_csv(poblacion.RUTA_SALIDA)
    pd.testing.assert_frame_equal(guardado, poblacion.extraer_poblacion())


def test_extraer_poblacion_rechaza_una_cifra_que_no_suma(tmp_path):
    # data_only: se leen y guardan los valores, no las formulas del cuadro.
    libro = openpyxl.load_workbook(poblacion.RUTA_EXCEL, data_only=True)
    hoja = libro["RESUMEN"]
    fila = next(f for f in hoja.iter_rows() if f[0].value == 2016)
    fila[2].value += 1
    alterado = tmp_path / "alterado.xlsx"
    libro.save(alterado)
    with pytest.raises(ValueError, match="2016"):
        poblacion.extraer_poblacion(alterado)
