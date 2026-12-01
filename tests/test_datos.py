import pandas as pd
import pytest

from src import datos


@pytest.fixture
def tablas():
    return datos.cargar_accidentes(), datos.cargar_poblacion(), datos.cargar_vehiculos()


def test_unir_datos_conserva_las_filas_y_los_totales_de_la_base(tablas):
    base = tablas[0]
    unida = datos.unir_datos(*tablas)
    assert list(unida.columns) == ["anio", "provincia", "accidentes", "poblacion", "vehiculos"]
    assert len(unida) == len(base) == 130
    assert unida["accidentes"].sum() == base["accidentes"].sum()


def test_unir_datos_deja_vacios_solo_comarcas_y_2025():
    unida = datos.unir_datos()
    vacias = unida[unida["vehiculos"].isnull()]
    assert len(vacias) == 3 * 10 + 10
    assert (vacias["provincia"].isin(datos.COMARCAS) | (vacias["anio"] == 2025)).all()


def test_unir_datos_une_cada_cifra_con_su_fila():
    fila = datos.unir_datos().set_index(["anio", "provincia"]).loc[(2024, "Herrera")]
    assert (fila["accidentes"], fila["poblacion"], fila["vehiculos"]) == (1123, 130052, 16347)


@pytest.mark.parametrize("posicion, nombre", [(1, "poblacion"), (2, "vehiculos")])
def test_unir_datos_rechaza_duplicados(tablas, posicion, nombre):
    cambiadas = list(tablas)
    cambiadas[posicion] = pd.concat([cambiadas[posicion], cambiadas[posicion].head(1)])
    with pytest.raises(ValueError, match=f"{nombre}: hay filas duplicadas"):
        datos.unir_datos(*cambiadas)


@pytest.mark.parametrize("posicion", [1, 2])
def test_unir_datos_rechaza_un_nombre_de_provincia_distinto(tablas, posicion):
    cambiadas = list(tablas)
    cambiadas[posicion] = cambiadas[posicion].replace({"Cocle": "Coclé"})
    with pytest.raises(ValueError, match="no estan en la base"):
        datos.unir_datos(*cambiadas)


def test_unir_datos_rechaza_poblacion_incompleta(tablas):
    accidentes, poblacion, vehiculos = tablas
    with pytest.raises(ValueError, match="Falta poblacion"):
        datos.unir_datos(accidentes, poblacion.iloc[1:], vehiculos)


def test_unir_datos_rechaza_un_vehiculo_faltante(tablas):
    accidentes, poblacion, vehiculos = tablas
    with pytest.raises(ValueError, match="no se esperaba"):
        datos.unir_datos(accidentes, poblacion, vehiculos.iloc[1:])
