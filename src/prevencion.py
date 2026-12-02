"""Calendario panameño y proyecciones de conteos para la planificación vial."""

from calendar import monthrange
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
from dateutil.easter import easter
from scipy.stats import t

from src.nombres import MESES


FIESTAS = {
    "carnaval": "Carnaval", "semana_santa": "Semana Santa", "fiestas_patrias": "Fiestas Patrias",
    "fin_de_ano": "fin de año", "navidad": "Navidad", "ano_nuevo": "Año Nuevo",
}
_FECHAS_FIJAS = {"fiestas_patrias": (11, 28), "fin_de_ano": (12, 31), "navidad": (12, 25),
                 "ano_nuevo": (1, 1), "anual": (12, 31)}


def fecha_referencia(temporada, anio):
    if temporada in ("carnaval", "semana_santa"):
        dias = 47 if temporada == "carnaval" else 2  # Martes de Carnaval o Viernes Santo.
        return easter(anio) - timedelta(days=dias)
    if temporada in MESES:
        mes = MESES.index(temporada) + 1
        return date(anio, mes, monthrange(anio, mes)[1])
    return date(anio, *_FECHAS_FIJAS[temporada])


def hoy_en_panama():
    return datetime.now(ZoneInfo("America/Panama")).date()


def siguiente_edicion(temporada, ultimo_observado, hoy=None):
    hoy = hoy or hoy_en_panama()
    anio = max(ultimo_observado + 1, hoy.year)
    return anio + int(fecha_referencia(temporada, anio) < hoy)


def serie_comparable(anuales, mensuales, temporada):
    """Un total mensual por año. Solo agrega territorios con cobertura reconciliada."""
    llaves = ["anio", "provincia"]
    m = mensuales.loc[mensuales["medida"].eq("accidentes")].merge(anuales[llaves], on=llaves)
    meses = {int(a): fecha_referencia(temporada, int(a)).month for a in anuales["anio"].unique()}
    resumen = m.groupby(llaves).agg(filas=("mes", "size"), distintos=("mes", "nunique"),
                                    primero=("mes", "min"), ultimo=("mes", "max"),
                                    minimo=("valor", "min"), total=("valor", "sum"))
    seleccion = m[m["mes"].eq(m["anio"].map(meses))].groupby(llaves)["valor"].sum(min_count=1)
    tabla = anuales.set_index(llaves).join(resumen).join(seleccion.rename("conteo"))
    completo = (tabla["filas"].eq(12) & tabla["distintos"].eq(12) & tabla["primero"].eq(1)
                & tabla["ultimo"].eq(12) & tabla["minimo"].ge(0) & tabla["total"].eq(tabla["accidentes"]))
    # Una columna ausente con total anual oficial cero también aporta cero a ese mes.
    cero_anual = tabla["filas"].isna() & tabla["accidentes"].eq(0)
    valores = tabla["conteo"].where(completo).mask(cero_anual, 0)
    return valores.groupby("anio").sum(min_count=anuales["provincia"].nunique()).dropna().astype(int)


def _modelo(conteos):
    if len(conteos) < 4 or conteos.nunique() < 2 or (conteos > 0).sum() < 3:
        return None
    valores = np.log1p(conteos)
    return t(df=len(valores) - 1, loc=valores.mean(), scale=valores.std() * np.sqrt(1 + 1 / len(valores)))


def _cuantiles(modelo):
    valores = np.expm1(modelo.ppf([0.1, 0.5, 0.9]))
    return [max(0, int(np.floor(x + 0.5))) for x in valores]


def _probabilidad(modelo, umbral, condicion):
    # El modelo continuo se transforma a conteos enteros no negativos.
    def acumulada(n):
        return float(modelo.cdf(np.log1p(n + 0.5))) if n >= 0 else 0.0

    def superior(n):
        return float(modelo.sf(np.log1p(n + 0.5))) if n >= 0 else 1.0

    if condicion == "mayor":
        return superior(umbral)
    if condicion == "al_menos":
        return superior(umbral - 1)
    if condicion == "menor":
        return acumulada(umbral - 1)
    if condicion == "hasta":
        return acumulada(umbral)
    return acumulada(umbral) - acumulada(umbral - 1)


def proyectar(serie, anio, umbral, condicion):
    """Distribución predictiva y comprobación temporal al mismo horizonte que la consulta."""
    modelo = _modelo(serie)
    if modelo is None:
        return None
    inferior, central, superior = _cuantiles(modelo)
    horizonte = anio - int(serie.index.max())
    errores = []
    dentro = 0
    for observado, real in serie.items():
        anterior = _modelo(serie.loc[serie.index <= observado - horizonte])
        if anterior is not None:
            bajo, punto, alto = _cuantiles(anterior)
            dentro += int(bajo <= real <= alto)
            errores.append(abs(real - punto))
    return {"central": central, "inferior": inferior, "superior": superior,
            "probabilidad": _probabilidad(modelo, umbral, condicion), "horizonte": horizonte,
            "evaluados": len(errores), "dentro": dentro,
            "error_medio": float(np.mean(errores)) if errores else None}


def clases_comparables(anuales, clases):
    """Totales anuales por clase para los años que cuadran en todo el ámbito."""
    llaves = ["anio", "provincia"]
    grupos = clases.merge(anuales, on=llaves, suffixes=("", "_anual"))
    grupos = grupos[grupos["clase"].isin(["Colision", "Atropello", "Vuelco", "Otras"])]
    por_territorio = grupos.groupby(llaves).agg(filas=("clase", "size"), clases=("clase", "nunique"),
                                                total=("accidentes", "sum"), oficial=("accidentes_anual", "first"))
    validos = por_territorio.query("filas == 4 and clases == 4 and total == oficial")
    cobertura = validos.groupby("anio").size()
    completos = cobertura[cobertura.eq(anuales["provincia"].nunique())].index
    return (grupos[grupos["anio"].isin(completos)].groupby(["anio", "clase"])["accidentes"]
            .sum().unstack("clase").sort_index())
