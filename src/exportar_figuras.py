"""Exporta a figures/ los gráficos del dashboard como imágenes para la presentación.

Uso: python -m src.exportar_figuras
Usa las mismas funciones y los mismos datos que las páginas, así que lo que se ve
en las diapositivas es lo que muestra el dashboard.
"""
from pathlib import Path

import matplotlib
import matplotlib.pyplot

matplotlib.use("Agg")

from src import analisis, datos, estadistica, graficos, tasas

CARPETA = Path(__file__).resolve().parent.parent / "figures"
DPI = 200


def _guardar(figura, nombre: str, carpeta: Path) -> Path:
    ruta = carpeta / nombre
    figura.savefig(ruta, dpi=DPI, bbox_inches="tight", facecolor="white")
    matplotlib.pyplot.close(figura)
    print(f"listo: {ruta.name}")
    return ruta


def exportar(anio: int | None = None, carpeta: Path = CARPETA) -> list[Path]:
    carpeta.mkdir(exist_ok=True)
    accidentes = datos.cargar_accidentes()
    unidos = datos.unir_datos()
    anio = anio or int(unidos["anio"].max())
    rutas = []

    total = analisis.total_por_anio(accidentes)
    rutas.append(_guardar(graficos.linea_total(total), "01_tendencia_nacional.png", carpeta))

    por_habitante = tasas.tasa_por_100mil_habitantes(unidos[unidos["anio"] == anio])
    rutas.append(_guardar(graficos.barras_tasa(por_habitante, subtitulo=f"Anio {anio}"),
                          f"02_tasas_por_habitante_{anio}.png", carpeta))

    ranking = tasas.comparar_ranking(unidos, anio)
    rutas.append(_guardar(graficos.pendiente_ranking(ranking), f"03_ranking_conteo_vs_tasa_{anio}.png", carpeta))

    cambio = tasas.cambio_tasa_desde(unidos, 2019, max(anio, 2020))
    rutas.append(_guardar(graficos.barras_cambio(cambio, 2019, max(anio, 2020)),
                          "04_cambio_de_tasa_desde_2019.png", carpeta))

    mes, clase = datos.cargar_accidentes_mes(), datos.cargar_accidentes_clase()
    rutas.append(_guardar(graficos.barras_estacionalidad(estadistica.indice_estacional(mes)),
                          "05_estacionalidad_por_mes.png", carpeta))
    rutas.append(_guardar(graficos.barras_clases(estadistica.proporcion_clase_por_provincia(clase)),
                          "06_clase_de_accidente_por_provincia.png", carpeta))
    return rutas


if __name__ == "__main__":
    exportar()
