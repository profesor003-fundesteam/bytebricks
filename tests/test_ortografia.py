"""Evita que vuelva a aparecer texto visible sin tilde o sin ñ en el dashboard."""

import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

RAIZ = Path(__file__).resolve().parent.parent
PAGINAS = ["app.py", *sorted(f"pages/{p.name}" for p in (RAIZ / "pages").glob("*.py"))]

PROHIBIDAS = re.compile(
    r"(?<!\w)(anios?|pais(?:es)?|transito|mas|tambien|Panama|Colon|Cocle|Chiriqui|Darien|Embera|"
    r"Ngabe|Bugle|Colision|estadistic\w+|Estadistica|numeros?|vehiculos?|Automoviles|poblacion|"
    r"informacion|publicacion|circulacion|relacion|correlacion|estimacion|proyeccion|verificacion|"
    r"Verificacion|Variacion|metodologia|pequen\w+|diseno|engan\w+|tipico|atipico|indice|"
    r"Que|Donde|Cuanto|Jose|Gonzalez|Rodriguez|lider|Etica|indigenas|inclusion|supervision|"
    r"funcion|todavia|analisis|mayoria|Policia|limites?|grafic\w+|calculos?)(?!\w)"
)
PROTEGIDO = re.compile(r"<style>.*?</style>|\(https?://[^)\s]*\)|class=\"[^\"]*\"", re.S)


def _textos_visibles(ruta):
    at = AppTest.from_file(str(RAIZ / ruta), default_timeout=60).run()
    assert not at.exception, at.exception
    textos = []
    for grupo in (at.markdown, at.header, at.subheader, at.caption, at.title, at.warning, at.info):
        textos += [e.value for e in grupo]
    for m in at.metric:
        textos += [m.label, str(m.value)]
    for w in list(at.slider) + list(at.multiselect):
        textos.append(w.label)
    for ms in at.multiselect:
        textos += [str(o) for o in ms.options]
    for d in at.dataframe:
        df = d.value
        textos += [str(c) for c in df.columns] + [str(n) for n in df.index.names if n]
        textos += [v for c in df.columns for v in df[c] if isinstance(v, str)]
        textos += [v for v in df.index if isinstance(v, str)]
    return [PROTEGIDO.sub(" ", t) for t in textos]


@pytest.mark.parametrize("ruta", PAGINAS)
def test_pagina_sin_texto_sin_tilde(ruta):
    textos = _textos_visibles(ruta)
    malas = sorted({m.group(1) for t in textos for m in PROHIBIDAS.finditer(t)})
    assert not malas, f"{ruta}: palabras sin tilde o sin ñ: {malas}"
