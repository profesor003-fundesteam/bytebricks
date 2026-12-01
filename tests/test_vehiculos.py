import shutil

import pandas as pd
import pytest

from src import vehiculos
from src.datos import cargar_accidentes


def test_csv_vehiculos_tiene_10_provincias_de_2016_a_2024():
    df = pd.read_csv(vehiculos.RUTA_SALIDA)
    assert len(df) == 90
    assert sorted(df["anio"].unique()) == list(range(2016, 2025))
    assert (df.groupby("anio")["provincia"].nunique() == 10).all()
    assert not df.duplicated(["anio", "provincia"]).any()
    assert df.notna().all().all() and (df["vehiculos"] > 0).all()


def test_csv_vehiculos_usa_los_nombres_de_la_base_sin_comarcas():
    df = pd.read_csv(vehiculos.RUTA_SALIDA)
    assert set(df["provincia"]) == set(vehiculos.PROVINCIAS)
    assert set(df["provincia"]) <= set(cargar_accidentes()["provincia"])


def test_csv_vehiculos_suma_el_total_publicado_por_el_inec():
    # Fila TOTAL de cada cuadro, copiada aparte para detectar cambios en el CSV.
    totales = {
        2016: 771276, 2017: 825093, 2018: 878762, 2019: 923375, 2020: 849990,
        2021: 880749, 2022: 896282, 2023: 913362, 2024: 949252,
    }
    df = pd.read_csv(vehiculos.RUTA_SALIDA)
    assert df.groupby("anio")["vehiculos"].sum().to_dict() == totales


def test_csv_vehiculos_se_reproduce_desde_los_excel():
    guardado = pd.read_csv(vehiculos.RUTA_SALIDA)
    pd.testing.assert_frame_equal(guardado, vehiculos.extraer_vehiculos())


def test_extraer_vehiculos_rechaza_cuadros_que_no_coinciden(tmp_path):
    # El Cuadro 4 de 2023 puesto en lugar del de 2024.
    shutil.copy(vehiculos.RUTA_CUADROS / "inec_vehiculos_2024_cuadro2.xls", tmp_path)
    shutil.copy(vehiculos.RUTA_CUADROS / "inec_vehiculos_2023_cuadro4.xls",
                tmp_path / "inec_vehiculos_2024_cuadro4.xls")
    with pytest.raises(ValueError, match="difieren"):
        vehiculos.extraer_vehiculos(tmp_path, anios=[2024])
