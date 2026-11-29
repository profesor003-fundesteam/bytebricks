from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

RAIZ = Path(__file__).resolve().parent.parent
PAGINAS = ["app.py"] + sorted(
    str(p.relative_to(RAIZ)) for p in (RAIZ / "pages").glob("*.py")
)


@pytest.mark.parametrize("ruta", PAGINAS)
def test_pagina_carga_sin_errores(ruta):
    at = AppTest.from_file(str(RAIZ / ruta), default_timeout=30).run()
    assert not at.exception


def test_portada_muestra_metricas():
    at = AppTest.from_file(str(RAIZ / "app.py"), default_timeout=30).run()
    assert at.metric[0].value == "53,132"


def test_avisa_si_no_hay_provincias():
    at = AppTest.from_file(str(RAIZ / "app.py"), default_timeout=30).run()
    at.multiselect(key="seleccion").set_value([]).run()
    assert len(at.warning) == 1
