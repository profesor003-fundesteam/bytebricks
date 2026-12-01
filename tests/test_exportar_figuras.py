from src import exportar_figuras


def test_exporta_las_seis_figuras_no_vacias(tmp_path):
    rutas = exportar_figuras.exportar(carpeta=tmp_path)
    assert len(rutas) == 6
    for ruta in rutas:
        assert ruta.exists() and ruta.stat().st_size > 10_000
