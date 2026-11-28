"""Figuras de matplotlib y seaborn para el dashboard."""

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.figure import Figure

# Paleta Samsung (la misma de .streamlit/config.toml)
AZUL = "#1428A0"
MARINO = "#0C1B28"
AZUL_OSCURO = "#2B455F"
GRIS = "#9AA5B1"


def linea_total(total: pd.Series) -> Figure:
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(total.index, total.values, marker="o", color=AZUL)
    ax.set_title("Accidentes de transito en Panama por anio", color=MARINO)
    ax.set_xlabel("Anio")
    ax.set_ylabel("Accidentes")
    ax.set_xticks(total.index)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def barras_provincias(resumen: pd.DataFrame) -> Figure:
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(resumen.index, resumen["total"], color=AZUL)
    ax.set_title("Accidentes acumulados por provincia", color=MARINO)
    ax.set_ylabel("Accidentes")
    ax.tick_params(axis="x", rotation=60)
    fig.tight_layout()
    return fig


def mapa_calor(tabla: pd.DataFrame) -> Figure:
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.heatmap(tabla.T, cmap="Blues", ax=ax, cbar_kws={"label": "Accidentes"})
    ax.set_title("Accidentes por provincia y anio", color=MARINO)
    ax.set_xlabel("Anio")
    ax.set_ylabel("")
    fig.tight_layout()
    return fig


def barras_zonas(zonas: pd.DataFrame) -> Figure:
    fig, ax = plt.subplots(figsize=(9, 4))
    zonas.plot(kind="bar", stacked=True, ax=ax, color=[AZUL, AZUL_OSCURO, GRIS])
    ax.legend(title="", loc="upper left", bbox_to_anchor=(1.01, 1))
    ax.set_title("Accidentes por zona", color=MARINO)
    ax.set_ylabel("Accidentes")
    ax.set_xlabel("Anio")
    fig.tight_layout()
    return fig


MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


def barras_estacionalidad(indice: pd.DataFrame) -> Figure:
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar([MESES[m - 1] for m in indice["mes"]], indice["indice"], color=AZUL)
    ax.axhline(1, color=GRIS, linestyle="--")
    ax.set_title("Indice estacional de accidentes por mes", color=MARINO)
    ax.set_ylabel("Indice (1 = mes tipico)")
    fig.tight_layout()
    return fig


def barras_clases(proporcion: pd.DataFrame) -> Figure:
    colores = {"Colision": AZUL, "Atropello": AZUL_OSCURO, "Vuelco": MARINO, "Otras": GRIS}
    fig, ax = plt.subplots(figsize=(9, 4.5))
    proporcion.plot(kind="bar", stacked=True, ax=ax, color=colores)
    ax.set_title("Tipo de accidente por provincia", color=MARINO)
    ax.set_ylabel("Porcentaje de los accidentes")
    ax.set_xlabel("")
    ax.tick_params(axis="x", rotation=60)
    ax.legend(title="", loc="upper left", bbox_to_anchor=(1.01, 1))
    fig.tight_layout()
    return fig
