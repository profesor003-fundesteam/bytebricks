"""Figuras de matplotlib para el dashboard, con la linea grafica de Samsung.

Estilo de periodico de datos: un solo color de acento (azul Samsung) para lo
que importa, gris para el contexto, titulo alineado a la izquierda y la fuente
al pie de cada grafico.
"""

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap, PowerNorm
from matplotlib.figure import Figure

from src.nombres import visible

# Paleta Samsung (la misma de .streamlit/config.toml)
AZUL = "#1428A0"
MARINO = "#0C1B28"
AZUL_OSCURO = "#2B455F"
AZUL_CLARO = "#8FA3E8"
GRIS = "#C5CCD6"
GRIS_TEXTO = "#6B7785"
FUENTE = "Fuente: INEC, Departamento de Operaciones del Tránsito de la Policía Nacional."

MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "axes.edgecolor": GRIS,
    "axes.labelcolor": GRIS_TEXTO,
    "xtick.color": GRIS_TEXTO,
    "ytick.color": GRIS_TEXTO,
    "xtick.major.size": 0,
    "ytick.major.size": 0,
    "axes.grid": True,
    "axes.grid.axis": "y",
    "grid.color": "#E6EAF0",
    "grid.linewidth": 0.8,
    "axes.axisbelow": True,
    "legend.frameon": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def _miles(x, _=None) -> str:
    return f"{x:,.0f}"


def _cerrar(fig: Figure, ax, titulo: str, subtitulo: str = "", fuente: str = FUENTE) -> Figure:
    """Titulo a la izquierda, subtitulo gris y la fuente al pie."""
    ax.set_title(titulo, loc="left", fontsize=13, fontweight="bold", color=MARINO, pad=26)
    if subtitulo:
        ax.text(0, 1.03, subtitulo, transform=ax.transAxes, fontsize=9.5, color=GRIS_TEXTO)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.text(0.01, 0.01, fuente, fontsize=7.5, color=GRIS_TEXTO)
    return fig


def linea_total(total: pd.Series) -> Figure:
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(total.index, total.values, color=AZUL, linewidth=2.5)
    ax.scatter(total.index, total.values, color=AZUL, s=22, zorder=3)
    ax.fill_between(total.index, total.values, total.min() * 0.9, color=AZUL, alpha=0.06)
    ax.set_xticks(total.index)
    ax.yaxis.set_major_formatter(_miles)
    ax.set_ylim(total.min() * 0.9, total.max() * 1.08)

    ultimo = total.index[-1]
    ax.annotate(f"{total[ultimo]:,}", (ultimo, total[ultimo]), xytext=(0, 10),
                textcoords="offset points", ha="center", fontsize=10, fontweight="bold", color=AZUL)
    if 2020 in total.index and len(total) > 2:
        ax.annotate("2020: pandemia", (2020, total[2020]), xytext=(10, 0),
                    textcoords="offset points", ha="left", va="center", fontsize=8.5, color=GRIS_TEXTO)
    return _cerrar(fig, ax, "Accidentes de tránsito por año", "Total nacional")


def barras_provincias(resumen: pd.DataFrame) -> Figure:
    datos = resumen["total"].sort_values()
    alto = max(3, 0.38 * len(datos) + 1)
    fig, ax = plt.subplots(figsize=(9, alto))
    colores = [GRIS] * (len(datos) - 1) + [AZUL]
    ax.barh([visible(n) for n in datos.index], datos.values, color=colores, height=0.65)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.xaxis.set_major_formatter(_miles)
    ax.tick_params(axis="y", labelcolor=MARINO)
    for y, valor in enumerate(datos.values):
        ax.text(valor, y, f"  {valor:,}", va="center", fontsize=8.5,
                color=AZUL if y == len(datos) - 1 else GRIS_TEXTO)
    ax.set_xlim(0, datos.max() * 1.15)
    return _cerrar(fig, ax, "Accidentes acumulados por provincia", "Suma del periodo seleccionado")


def mapa_calor(tabla: pd.DataFrame) -> Figure:
    orden = tabla.sum().sort_values(ascending=False).index
    escala = LinearSegmentedColormap.from_list("samsung", ["#F2F4F8", AZUL_CLARO, AZUL, MARINO])
    fig, ax = plt.subplots(figsize=(10, 5.5))
    sns.heatmap(tabla[orden].T.rename(index=visible), cmap=escala, norm=PowerNorm(gamma=0.4), ax=ax,
                linewidths=1.5, linecolor="white",
                cbar_kws={"label": "Accidentes", "shrink": 0.7})
    ax.grid(False)
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.tick_params(axis="y", labelcolor=MARINO)
    return _cerrar(fig, ax, "Accidentes por provincia y año", "Ordenado de mayor a menor. Escala comprimida para ver las provincias pequeñas.")


def barras_zonas(zonas: pd.DataFrame) -> Figure:
    colores = {"Panama": AZUL, "Panama Oeste": AZUL_CLARO, "Resto del pais": GRIS}
    fig, ax = plt.subplots(figsize=(9, 4.2))
    zonas.rename(columns=visible).plot(kind="bar", stacked=True, ax=ax, width=0.7,
               color=[colores.get(c, AZUL_OSCURO) for c in zonas.columns])
    ax.yaxis.set_major_formatter(_miles)
    ax.set_xlabel("")
    ax.tick_params(axis="x", rotation=0)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=len(zonas.columns), fontsize=9)
    fig = _cerrar(fig, ax, "Accidentes por zona", "")
    ax.set_title("Accidentes por zona", loc="left", fontsize=13, fontweight="bold", color=MARINO, pad=30)
    return fig


def barras_estacionalidad(indice: pd.DataFrame) -> Figure:
    fig, ax = plt.subplots(figsize=(9, 4))
    colores = [AZUL if v >= 1 else GRIS for v in indice["indice"]]
    ax.bar([MESES[m - 1] for m in indice["mes"]], indice["indice"] - 1, bottom=1,
           color=colores, width=0.65)
    ax.axhline(1, color=MARINO, linewidth=1)
    ax.text(-0.45, 1, "mes típico ", va="bottom", fontsize=8, color=MARINO)
    rango = max(abs(indice["indice"] - 1)) * 1.3
    ax.set_ylim(1 - rango, 1 + rango)
    return _cerrar(fig, ax, "Meses con más y menos accidentes",
                   "Índice estacional: en azul, los meses por encima de lo normal. Sin 2020.")


def barras_clases(proporcion: pd.DataFrame) -> Figure:
    orden = proporcion.sort_values("Colision" if "Colision" in proporcion else proporcion.columns[0]).index
    primero = [c for c in ["Colision", "Atropello", "Vuelco", "Otras"] if c in proporcion.columns]
    datos = proporcion.loc[orden, primero + [c for c in proporcion.columns if c not in primero]]
    colores = {"Colision": AZUL, "Atropello": AZUL_CLARO, "Vuelco": MARINO, "Otras": GRIS}
    fig, ax = plt.subplots(figsize=(9, max(3, 0.4 * len(datos) + 1.2)))
    datos.rename(index=visible, columns=visible).plot(kind="barh", stacked=True, ax=ax, width=0.7,
               color=[colores.get(c, AZUL_OSCURO) for c in datos.columns])
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.set_xlim(0, 100)
    ax.set_xlabel("% de los accidentes de la provincia")
    ax.set_ylabel("")
    ax.tick_params(axis="y", labelcolor=MARINO)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=len(datos.columns), fontsize=9)
    fig = _cerrar(fig, ax, "Tipo de accidente por provincia", "")
    ax.set_title("Tipo de accidente por provincia", loc="left", fontsize=13,
                 fontweight="bold", color=MARINO, pad=30)
    return fig

def barras_tasa(tasas: pd.DataFrame, columna: str = "tasa_100mil",
                titulo: str = "Accidentes por cada 100 000 habitantes", subtitulo: str = "",
                resaltar: bool = True) -> Figure:
    datos = tasas.set_index("provincia")[columna].sort_values()
    fig, ax = plt.subplots(figsize=(9, max(3, 0.38 * len(datos) + 1)))
    colores = [GRIS] * (len(datos) - 1) + [AZUL if resaltar else GRIS]
    ax.barh([visible(n) for n in datos.index], datos.values, color=colores, height=0.65)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.xaxis.set_major_formatter(_miles)
    ax.tick_params(axis="y", labelcolor=MARINO)
    for y, valor in enumerate(datos.values):
        ax.text(valor, y, f"  {valor:,.0f}", va="center", fontsize=8.5,
                color=AZUL if resaltar and y == len(datos) - 1 else GRIS_TEXTO)
    ax.set_xlim(0, datos.max() * 1.15)
    return _cerrar(fig, ax, titulo, subtitulo)


def pendiente_ranking(ranking: pd.DataFrame) -> Figure:
    """Une el puesto por conteo (izquierda) con el puesto por tasa (derecha)."""
    fig, ax = plt.subplots(figsize=(7, max(4, 0.42 * len(ranking) + 1.5)))
    ax.grid(False)
    for _, fila in ranking.iterrows():
        sube = fila["cambio_puesto"] > 0
        baja = fila["cambio_puesto"] < 0
        color = AZUL if sube else (AZUL_CLARO if baja else GRIS)
        ancho = 2.4 if sube else 1.4
        y0, y1 = fila["puesto_conteo"], fila["puesto_tasa"]
        ax.plot([0, 1], [y0, y1], color=color, linewidth=ancho, marker="o", markersize=5)
        ax.text(-0.04, y0, f"{visible(fila['provincia'])}  {y0}", ha="right", va="center", fontsize=9,
                color=MARINO if sube else GRIS_TEXTO)
        etiqueta = f"{y1}  {visible(fila['provincia'])}"
        if fila["cambio_puesto"]:
            etiqueta += f" ({fila['cambio_puesto']:+d})"
        ax.text(1.04, y1, etiqueta, ha="left", va="center", fontsize=9,
                color=AZUL if sube else (MARINO if baja else GRIS_TEXTO),
                fontweight="bold" if sube else "normal")
    ax.set_xlim(-0.75, 1.75)
    ax.set_ylim(len(ranking) + 0.7, 0.3)
    ax.set_xticks([0, 1], ["Puesto por conteo", "Puesto por tasa"])
    ax.tick_params(axis="x", labelcolor=MARINO)
    ax.set_yticks([])
    ax.spines["bottom"].set_visible(False)
    return _cerrar(fig, ax, "El ranking cambia al mirar la tasa",
                   "En azul, las provincias que suben al ajustar por población")


def barras_cambio(cambio: pd.DataFrame, anio_base: int, anio_final: int) -> Figure:
    datos = cambio.set_index("provincia")["cambio"].sort_values()
    fig, ax = plt.subplots(figsize=(9, max(3, 0.38 * len(datos) + 1)))
    colores = [AZUL if v > 0 else GRIS for v in datos.values]
    ax.barh([visible(n) for n in datos.index], datos.values, color=colores, height=0.65)
    ax.axvline(0, color=MARINO, linewidth=1)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.tick_params(axis="y", labelcolor=MARINO)
    margen = datos.abs().max() * 0.2
    for y, valor in enumerate(datos.values):
        ax.text(valor, y, f"  {valor:+.0f}  " if valor >= 0 else f"{valor:+.0f}  ",
                va="center", ha="left" if valor >= 0 else "right", fontsize=8.5,
                color=AZUL if valor > 0 else GRIS_TEXTO)
    ax.set_xlim(min(datos.min(), 0) - margen, datos.max() + margen)
    return _cerrar(fig, ax, f"Cambio de la tasa entre {anio_base} y {anio_final}",
                   "Accidentes por 100 000 habitantes. En azul, las provincias que empeoraron.")
