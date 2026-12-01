import pandas as pd
import pytest

from src import tasas
from src.datos import unir_datos


@pytest.fixture
def ejemplo():
    """Cifras inventadas y redondas para comprobar las cuentas a mano."""
    return pd.DataFrame({
        "anio": [2019] * 3 + [2025] * 3,
        "provincia": ["A", "B", "C"] * 2,
        "accidentes": [100, 50, 0, 150, 40, 5],
        "poblacion": [100_000, 10_000, 5_000, 100_000, 10_000, 5_000],
        "vehiculos": [2_000, 500, None, None, None, None],
    })


def test_tasa_por_100mil_habitantes(ejemplo):
    tabla = tasas.tasa_por_100mil_habitantes(ejemplo)
    assert tabla["tasa_100mil"].tolist() == [100, 500, 0, 150, 400, 100]
    assert "vehiculos" not in tabla.columns


def test_tasa_por_mil_vehiculos_ignora_las_filas_sin_vehiculos(ejemplo):
    tabla = tasas.tasa_por_mil_vehiculos(ejemplo)
    assert tabla["provincia"].tolist() == ["A", "B"]
    assert tabla["tasa_mil_vehiculos"].tolist() == [50, 100]


def test_comparar_ranking(ejemplo):
    tabla = tasas.comparar_ranking(ejemplo, 2019)
    assert tabla["provincia"].tolist() == ["B", "A", "C"]
    assert tabla["puesto_conteo"].tolist() == [2, 1, 3]
    assert tabla["puesto_tasa"].tolist() == [1, 2, 3]
    assert tabla["cambio_puesto"].tolist() == [1, -1, 0]


def test_cambio_tasa_desde_ordena_de_la_que_mas_empeoro(ejemplo):
    tabla = tasas.cambio_tasa_desde(ejemplo)
    assert tabla["provincia"].tolist() == ["C", "A", "B"]
    assert tabla["cambio"].tolist() == [100, 50, -100]
    assert pd.isna(tabla.loc[0, "cambio_pct"])
    assert tabla.loc[1:, "cambio_pct"].tolist() == [50, -20]


def test_funciones_rechazan_un_anio_sin_datos(ejemplo):
    with pytest.raises(ValueError, match="2030"):
        tasas.comparar_ranking(ejemplo, 2030)
    with pytest.raises(ValueError, match="2030"):
        tasas.cambio_tasa_desde(ejemplo, 2019, 2030)


def test_tasas_2024_con_datos_reales_coinciden_con_la_prueba_del_equipo():
    tabla = tasas.comparar_ranking(unir_datos(), 2024).set_index("provincia")
    esperadas = {"Panama": 1703, "Panama Oeste": 1093, "Herrera": 864, "Chiriqui": 851}
    assert {p: round(tabla.loc[p, "tasa_100mil"]) for p in esperadas} == esperadas
    assert tabla.loc["Herrera", ["puesto_conteo", "puesto_tasa"]].tolist() == [7, 3]
