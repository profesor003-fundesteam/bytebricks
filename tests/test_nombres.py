import pandas as pd

from src import graficos
from src.nombres import encabezado, para_mostrar, visible


def test_visible_pone_tilde_y_deja_lo_demas_igual():
    assert visible("Panama Oeste") == "Panamá Oeste"
    assert visible("Ngabe Bugle") == "Ngäbe-Buglé"
    assert visible("Colision") == "Colisión"
    assert visible("Los Santos") == "Los Santos"
    assert visible(2020) == 2020


def test_encabezado_traduce_columnas_conocidas():
    assert encabezado("anio") == "Año"
    assert encabezado("correlacion") == "Correlación"
    assert encabezado("otra_cosa") == "otra_cosa"


def test_para_mostrar_no_modifica_la_tabla_original():
    tabla = pd.DataFrame({"provincia": ["Panama", "Cocle"], "accidentes": [10, 5]})
    mostrada = para_mostrar(tabla)
    assert list(mostrada.columns) == ["Provincia", "Accidentes"]
    assert list(mostrada["Provincia"]) == ["Panamá", "Coclé"]
    assert list(tabla.columns) == ["provincia", "accidentes"]
    assert list(tabla["provincia"]) == ["Panama", "Cocle"]


def test_para_mostrar_acepta_series_con_indice_anio():
    serie = pd.Series([1, 2], index=pd.Index([2016, 2017], name="anio"), name="Peso (%)")
    mostrada = para_mostrar(serie)
    assert mostrada.index.name == "Año"
    assert list(mostrada.columns) == ["Peso (%)"]


def test_los_graficos_muestran_tilde_pero_calculan_con_la_llave():
    tasas = pd.DataFrame({"provincia": ["Panama", "Colon"], "tasa_100mil": [1880.0, 600.0]})
    figura = graficos.barras_tasa(tasas)
    figura.canvas.draw()
    etiquetas = [t.get_text() for t in figura.axes[0].get_yticklabels()]
    assert "Panamá" in etiquetas and "Colón" in etiquetas
    assert list(tasas["provincia"]) == ["Panama", "Colon"]
