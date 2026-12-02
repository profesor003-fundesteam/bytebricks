"""Catalogo de consultas estadisticas de solo lectura."""

import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal, TypedDict

import pandas as pd

from src import analisis, datos, prevencion, tasas
from src.nombres import MESES, visible


class ConsultaEstadistica(ValueError):
    """Error de dominio con un mensaje apto para el usuario."""


class ResultadoAvanzado(TypedDict):
    ok: Literal[True]
    tipo: str
    mensaje: str
    datos: dict
    indicadores: list[dict]
    tabla: list[dict]
    grafico: dict | None
    fuente: Literal["INEC"]
    advertencias: list[str]


def normalizar(texto):
    letras = unicodedata.normalize("NFKD", texto.casefold())
    return " ".join(re.findall(r"\w+", "".join(c for c in letras if not unicodedata.combining(c))))


def nombres_provincias(accidentes):
    return {normalizar(nombre): nombre for nombre in accidentes["provincia"].unique()}


@dataclass(frozen=True)
class DatosConsulta:
    accidentes: pd.DataFrame
    tasas: Callable = datos.unir_datos
    meses: Callable = datos.cargar_accidentes_mes
    clases: Callable = datos.cargar_accidentes_clase
    totales_inec: pd.DataFrame | None = None


def _resultado(tipo, mensaje, periodo, unidad="Accidentes", indicadores=(), tabla=(), grafico=None,
               advertencias=()) -> ResultadoAvanzado:
    return {
        "ok": True, "tipo": tipo, "mensaje": mensaje, "datos": {"periodo": list(periodo), "unidad": unidad},
        "indicadores": list(indicadores), "tabla": list(tabla), "grafico": grafico,
        "fuente": "INEC", "advertencias": list(advertencias),
    }


def _indicador(nombre, valor, unidad=""):
    return {"nombre": nombre, "valor": valor, "unidad": unidad}


def _numeros(valor):
    if valor is None:
        return "No calculable"
    if isinstance(valor, int):
        return f"{valor:,}".replace(",", " ")
    return f"{valor:,.2f}".translate(str.maketrans({",": " ", ".": ","}))


def _ambito(provincia):
    if provincia == "Panama":
        return "la provincia de Panamá"
    return visible(provincia) if provincia else "Panamá (total nacional)"


def _periodo(base, desde=None, hasta=None):
    disponibles = sorted(int(anio) for anio in base["anio"].unique())
    if not disponibles:
        raise ConsultaEstadistica("No hay datos de accidentes disponibles para consultar.")
    desde = disponibles[0] if desde is None else desde
    hasta = disponibles[-1] if hasta is None else hasta
    if not all(disponibles[0] <= anio <= disponibles[-1] for anio in (desde, hasta)):
        raise ConsultaEstadistica(
            f"No hay datos para el período solicitado. El período disponible es {disponibles[0]}–{disponibles[-1]}."
        )
    if desde > hasta:
        raise ConsultaEstadistica("Indica el año inicial antes del año final.")
    if not set(range(desde, hasta + 1)).issubset(disponibles):
        raise ConsultaEstadistica("Hay años sin datos dentro del período solicitado.")
    return desde, hasta


def _serie(base, desde, hasta, provincia=None):
    desde, hasta = _periodo(base, desde, hasta)
    seleccion = base[base["anio"].between(desde, hasta)]
    territorios = {provincia} if provincia else set(base["provincia"])
    seleccion = seleccion[seleccion["provincia"].isin(territorios)]
    if len(seleccion) != len(territorios) * (hasta - desde + 1):
        raise ConsultaEstadistica("Faltan datos para el territorio y período solicitados.")
    return analisis.total_por_anio(seleccion)


def _filas_serie(serie, unidad="Accidentes"):
    return [{"Año": int(anio), unidad: int(valor) if unidad == "Accidentes" else float(valor)}
            for anio, valor in serie.items()]


def _grafico(tipo, titulo, x, y, color=None):
    return {"tipo": tipo, "titulo": titulo, "x": x, "y": y, "color": color}


def _total_nacional(fuentes, anio):
    total = int(_serie(fuentes.accidentes, anio, anio).loc[anio])
    return {"ok": True, "tipo": "total_nacional", "anio": anio, "total": total, "fuente": "INEC"}


def _total_provincia(fuentes, provincia, anio):
    total = int(_serie(fuentes.accidentes, anio, anio, provincia).loc[anio])
    return _resultado(
        "consultar_accidentes_provincia",
        f"En {anio} se registraron {_numeros(total)} accidentes de tránsito en {_ambito(provincia)}.",
        (anio, anio), indicadores=[_indicador("Accidentes", total)],
    )


def _serie_accidentes(fuentes, desde=None, hasta=None, provincia=None, modo="evolucion"):
    serie = _serie(fuentes.accidentes, desde, hasta, provincia)
    inicio, fin = int(serie.index[0]), int(serie.index[-1])
    modos = {
        "acumulado": [_indicador("Total acumulado", int(serie.sum()))],
        "promedio": [_indicador("Promedio anual", float(serie.mean()), "accidentes/año")],
        "evolucion": [
            _indicador("Primer año", int(serie.iloc[0])),
            _indicador("Último año", int(serie.iloc[-1])),
            _indicador("Variación entre extremos", int(serie.iloc[-1] - serie.iloc[0]), "accidentes"),
        ],
    }
    periodo_texto = f"en {inicio}" if inicio == fin else f"durante {inicio}–{fin}"
    return _resultado(
        "serie_accidentes", f"Accidentes anuales en {_ambito(provincia)} {periodo_texto}.", (inicio, fin),
        indicadores=modos[modo], tabla=_filas_serie(serie),
        grafico=_grafico("linea", "Evolución anual de accidentes", "Año", "Accidentes"),
    )


def _comparar_anios(fuentes, desde, hasta, provincia=None):
    if desde == hasta:
        raise ConsultaEstadistica("Indica dos años diferentes para comparar.")
    if desde > hasta:
        raise ConsultaEstadistica("Indica primero el año de referencia y después el año comparado.")
    inicial = _serie(fuentes.accidentes, desde, desde, provincia)
    final = _serie(fuentes.accidentes, hasta, hasta, provincia)
    serie = pd.concat((inicial, final))
    diferencia = int(final.iloc[0] - inicial.iloc[0])
    porcentaje = float(analisis.variacion_anual(serie).iloc[-1]) if inicial.iloc[0] else None
    advertencias = ["La variación porcentual requiere un conteo inicial distinto de cero."] if porcentaje is None else []
    return _resultado(
        "comparar_anios", f"Comparación de {desde} a {hasta} en {_ambito(provincia)}.", (desde, hasta),
        indicadores=[_indicador("Variación absoluta", diferencia, "accidentes"),
                     _indicador("Variación porcentual", porcentaje, "%")],
        tabla=_filas_serie(serie), grafico=_grafico("barras", "Comparación anual", "Año", "Accidentes"),
        advertencias=advertencias,
    )


def _provincial(fuentes, anio, provincias=None, modo="ranking", incluir_comarcas=False):
    base = fuentes.accidentes
    _periodo(base, anio, anio)
    territorios = set(provincias) if provincias else set(base["provincia"])
    if not provincias and not incluir_comarcas:
        territorios -= datos.COMARCAS
    seleccion = base[(base["anio"] == anio) & base["provincia"].isin(territorios)]
    if seleccion.empty or set(seleccion["provincia"]) != territorios:
        raise ConsultaEstadistica("Faltan conteos para los territorios seleccionados en ese año.")
    resumen = analisis.resumen_provincias(seleccion) if seleccion["accidentes"].sum() else None
    conteos = resumen["total"] if resumen is not None else seleccion.set_index("provincia")["accidentes"]
    if modo in ("maximo", "minimo"):
        extremo = conteos.max() if modo == "maximo" else conteos.min()
        conteos = conteos[conteos == extremo]
    filas = [{"Territorio": visible(nombre), "Accidentes": int(valor)} for nombre, valor in conteos.items()]
    return _resultado(
        "ranking_provincial", f"Conteo por territorio en {anio}.", (anio, anio), tabla=filas,
        indicadores=[_indicador(visible(nombre), int(valor), "accidentes")
                     for nombre, valor in conteos.items()] if modo != "ranking" else [],
        grafico=_grafico("barras", "Accidentes por territorio", "Territorio", "Accidentes"),
    )


def _tasas(fuentes, unidad, anio=None, desde=None, hasta=None, provincias=None, modo="valor",
           incluir_comarcas=False):
    poblacional = unidad == "habitantes"
    denominador = "poblacion" if poblacional else "vehiculos"
    etiqueta = "Accidentes por 100 000 habitantes" if poblacional else "Accidentes por 1 000 vehículos registrados"
    base = fuentes.tasas()
    positivos = base[base[denominador].gt(0) & base[denominador].lt(float("inf"))]
    if positivos.empty:
        raise ConsultaEstadistica(f"No hay denominadores positivos para {unidad}.")
    ultimo = int(positivos["anio"].max())
    if anio is not None and (desde is not None or hasta is not None):
        raise ConsultaEstadistica("Indica un año o un intervalo para la tasa.")
    if modo != "serie" and (desde is not None or hasta is not None):
        raise ConsultaEstadistica("Selecciona la evolución para consultar tasas en varios años.")
    if modo == "serie":
        inicio = int(positivos["anio"].min()) if desde is None else desde
        fin = ultimo if hasta is None else hasta
        if anio is not None:
            inicio = fin = anio
    else:
        inicio = fin = ultimo if anio is None else anio
    _periodo(fuentes.accidentes, inicio, fin)
    if provincias:
        territorios = set(provincias)
    elif poblacional:
        territorios = set(fuentes.accidentes["provincia"])
        if modo in ("ranking", "maximo", "minimo") and not incluir_comarcas:
            territorios -= datos.COMARCAS
    else:
        territorios = set(fuentes.accidentes["provincia"]) - datos.COMARCAS
    seleccion = positivos[positivos["anio"].between(inicio, fin) & positivos["provincia"].isin(territorios)]
    if (not territorios or len(seleccion) != len(territorios) * (fin - inicio + 1)
            or seleccion.duplicated(["anio", "provincia"]).any() or seleccion["accidentes"].isna().any()):
        cobertura = f"{int(positivos['anio'].min())}–{ultimo}"
        raise ConsultaEstadistica(f"Faltan denominadores válidos para esa selección. Cobertura de {unidad} en la base: {cobertura}.")

    agregada = not provincias and modo in ("valor", "serie")
    if agregada:
        seleccion = seleccion.groupby("anio", as_index=False)[["accidentes", denominador]].sum()
        seleccion["provincia"] = "País" if poblacional else "Provincias con registro vehicular"
    calcular = tasas.tasa_por_100mil_habitantes if poblacional else tasas.tasa_por_mil_vehiculos
    campo = "tasa_100mil" if poblacional else "tasa_mil_vehiculos"
    tabla = calcular(seleccion)
    if modo in ("maximo", "minimo"):
        extremo = tabla[campo].max() if modo == "maximo" else tabla[campo].min()
        tabla = tabla[tabla[campo].eq(extremo)]
    tabla = tabla.sort_values(["anio", campo], ascending=[True, False])
    filas = [{"Año": int(anio_fila), "Territorio": visible(nombre), etiqueta: float(valor)}
             for anio_fila, nombre, valor in tabla[["anio", "provincia", campo]].itertuples(index=False, name=None)]
    avisos = []
    if poblacional and fin >= 2024:
        avisos.append("Desde 2024 se utilizan proyecciones de población del INEC.")
    if poblacional and set(tabla["provincia"]) & datos.COMARCAS:
        avisos.append("Las tasas de comarcas pueden ser inestables por sus conteos pequeños.")
    if not poblacional:
        avisos.append("La matrícula indica dónde se registra un vehículo. La cobertura excluye comarcas.")
    if anio is None and modo != "serie":
        avisos.append(f"Se utilizó {fin}, el último año disponible para esta tasa.")
    return _resultado(
        "consultar_tasas", f"{etiqueta} en el período consultado.", (inicio, fin), etiqueta,
        indicadores=[_indicador(fila["Territorio"], fila[etiqueta], etiqueta) for fila in filas] if len(filas) <= 2 else [],
        tabla=filas,
        grafico=_grafico("linea", etiqueta, "Año", etiqueta, "Territorio") if fin > inicio
        else (_grafico("barras", etiqueta, "Territorio", etiqueta) if len(filas) > 1 else None),
        advertencias=avisos,
    )


_COMPARADORES = {
    "mayor": (">", "gt"), "al_menos": ("≥", "ge"), "menor": ("<", "lt"),
    "hasta": ("≤", "le"), "igual": ("=", "eq"),
}


def _temporada_observada(serie, anuales, fuentes, temporada):
    if temporada == "anual":
        return serie, _filas_serie(serie)
    serie = prevencion.serie_comparable(anuales, fuentes.meses(), temporada)
    if serie.empty:
        raise ConsultaEstadistica("Faltan años con cobertura mensual completa para ese territorio y período.")
    tabla = [{"Año": int(a), "Mes observado": MESES[prevencion.fecha_referencia(temporada, int(a)).month - 1],
              "Accidentes": int(v)} for a, v in serie.items()]
    return serie, tabla


def _probabilidad_historica(fuentes, umbral, condicion="mayor", desde=None, hasta=None, provincia=None, temporada="anual"):
    serie = _serie(fuentes.accidentes, desde, hasta, provincia)
    periodo = (int(serie.index[0]), int(serie.index[-1]))
    anuales = fuentes.accidentes[fuentes.accidentes["anio"].between(*periodo)]
    if provincia:
        anuales = anuales[anuales["provincia"].eq(provincia)]
    serie, filas = _temporada_observada(serie, anuales, fuentes, temporada)
    simbolo, metodo = _COMPARADORES[condicion]
    coincide = getattr(serie, metodo)(umbral)
    observados, casos = len(serie), int(coincide.sum())
    tabla = [{**fila, "Cumple la condición": bool(cumple)} for fila, cumple in zip(filas, coincide)]
    detalle = ""
    if temporada != "anual":
        etiqueta = prevencion.FIESTAS.get(temporada, temporada)
        detalle = f" Se comparan los meses completos correspondientes a {etiqueta}."
    return _resultado(
        "probabilidad_historica",
        f"En {_ambito(provincia)}, {casos} de {observados} años registraron "
        f"**{simbolo} {_numeros(umbral)} accidentes**.{detalle}",
        periodo, indicadores=[
            _indicador("Frecuencia histórica", 100 * casos / observados, "%"),
            _indicador("Años que cumplen", casos),
            _indicador("Años observados", observados),
        ], tabla=tabla, advertencias=[
            "El porcentaje describe los años observados. Para estimar un período futuro puedes pedir una "
            "proyección e indicar el territorio, la temporada y el umbral de accidentes."
        ],
    )


_MEDIDAS_CLASE = {
    "Colision": "revisar los límites de velocidad y la señalización en los cruces que indiquen los partes locales",
    "Atropello": "revisar la visibilidad de los pasos peatonales y habilitar cruces seguros cerca de los puntos de reunión",
    "Vuelco": "revisar las velocidades de acceso y la señalización de curvas con los responsables de las vías",
    "Otras": "revisar los partes locales para identificar qué situaciones reúne esa categoría",
}
_OMS = "[Medidas de seguridad vial de la OMS](https://www.who.int/es/news-room/fact-sheets/detail/road-traffic-injuries)"
_ATTT = ("[Campaña de Carnaval de la ATTT](https://transito.gob.pa/2026/02/13/"
         "en-estos-carnavales-toma-buenas-decisiones-attt-impulsa-conciencia-vial/)")


def _medidas_prevencion(clases, temporada, ambito, clase_consultada):
    lineas = []
    if not clases.empty:
        anio = clases.index[-1]
        ultimas = clases.iloc[-1]
        principales = ultimas[[clase_consultada]] if clase_consultada else ultimas[ultimas.gt(0)].nlargest(2)
        for clase, cantidad in principales.items():
            lineas.append(f"- En todo {anio}, {ambito} registró {_numeros(int(cantidad))} accidentes de la clase "
                          f"«{visible(clase)}». Pueden {_MEDIDAS_CLASE[clase]}.")
        if lineas:
            lineas[-1] += f" {_OMS}"
    if temporada in ("carnaval", "navidad", "fin_de_ano", "ano_nuevo"):
        lineas.append(f"- Antes de la celebración, acuerden opciones de regreso con conductor designado "
                      f"y difúndanlas en los lugares de encuentro. {_ATTT}")
    elif temporada in ("semana_santa", "fiestas_patrias"):
        lineas.append(f"- Coordinen con los organizadores cruces peatonales visibles y velocidades seguras "
                      f"en los accesos durante las salidas y los regresos. {_OMS}")
    lineas.append("- Para evaluar las medidas, registren los accidentes y el flujo de vehículos antes y durante "
                  "su aplicación. Comparen períodos equivalentes y, si hay aforos, los accidentes por vehículo.")
    return "\n".join(lineas)


def _porcentaje_predictivo(probabilidad):
    if 0 < probabilidad < 0.001:
        return "menos del 0,1 %"
    if 0.999 < probabilidad < 1:
        return "más del 99,9 %"
    return f"{probabilidad * 100:.1f} %".replace(".", ",")


def _planificar_prevencion(fuentes, temporada="anual", provincia=None, anio=None, umbral=None,
                           condicion="mayor", desde=None, hasta=None, clase=None):
    base = fuentes.accidentes
    ultimo = int(base["anio"].max())
    anio = prevencion.siguiente_edicion(temporada, ultimo) if anio is None else anio
    if temporada in ("carnaval", "semana_santa") and not 1583 <= anio <= 4099:
        raise ConsultaEstadistica("Ese año queda fuera del calendario disponible para las fiestas móviles.")
    if anio <= int(base["anio"].min()) or hasta is not None and hasta >= anio:
        raise ConsultaEstadistica("La proyección necesita años históricos anteriores al año objetivo.")
    inicio, fin = _periodo(base, desde, min(ultimo, anio - 1) if hasta is None else hasta)
    serie = _serie(base, inicio, fin, provincia)
    anuales = base[base["anio"].between(inicio, fin)]
    if provincia:
        anuales = anuales[anuales["provincia"].eq(provincia)]
    mensual = temporada != "anual"
    ambito = _ambito(provincia)
    mes = prevencion.fecha_referencia(temporada, anio).month if mensual else None
    objetivo = f"{MESES[mes - 1]} de {anio}" if mensual else f"todo {anio}"
    fiesta = prevencion.FIESTAS.get(temporada)
    clases = prevencion.clases_comparables(anuales, fuentes.clases())
    medidas = "**Medidas de prevención para evaluar**\n\n" + _medidas_prevencion(clases, temporada, ambito, clase)
    if clase:
        if clases.empty:
            raise ConsultaEstadistica("Falta el desglose anual por clase en ese territorio y período.")
        serie = clases[clase]
        if mensual:
            mensaje = (f"En {ambito}, el INEC publica la clase «{visible(clase)}» por año. Para estimar "
                       f"cuántos casos de esa clase habrá en {objetivo} y la probabilidad de superar un umbral "
                       f"se necesita el desglose por mes y clase. La tabla muestra sus conteos anuales.\n\n{medidas}")
            resultado = _resultado("planificar_prevencion", mensaje, (inicio, fin), tabla=_filas_serie(serie))
            resultado["datos"].update(anio_objetivo=anio, mes_objetivo=mes, temporada=temporada,
                                      provincia=provincia, clase=clase, proyeccion=None)
            return resultado
    serie, tabla = _temporada_observada(serie, anuales, fuentes, temporada)
    titulo = "Simulación retrospectiva" if anio <= ultimo else "Proyección"
    tipo = f" de accidentes de la clase «{visible(clase)}»" if clase else ""
    partes = [f"**{titulo}{tipo} para {ambito} en {objetivo}**" + (f" ({fiesta})." if fiesta else ".")]
    if fiesta:
        referencia = {"carnaval": "el mes del martes de Carnaval", "semana_santa": "el mes del Viernes Santo"}
        partes.append(f"El INEC publica conteos mensuales. Se usa {referencia.get(temporada, MESES[mes - 1])} "
                      "de cada año y se cuenta el mes completo. Para aislar los días del festejo se necesitan partes diarios.")
    elif mensual:
        partes.append("La estimación abarca todo el mes. Para consultar días concretos se necesitan registros diarios.")
    muestra = len(serie)
    referencia = int(serie.iloc[-1])
    umbral_explicito = umbral is not None
    umbral = umbral if umbral_explicito else referencia
    _, metodo = _COMPARADORES[condicion]
    condicion_texto = {"mayor": "más de", "al_menos": "al menos", "menor": "menos de",
                       "hasta": "como máximo", "igual": "exactamente"}[condicion]
    evento = f"{condicion_texto} {_numeros(umbral)} accidentes"
    casos = int(getattr(serie, metodo)(umbral).sum())
    pronostico = prevencion.proyectar(serie, anio, umbral, condicion)
    avisos = []
    if pronostico:
        partes.append(f"Se estiman **{_numeros(pronostico['central'])} accidentes**. El intervalo predictivo "
                      f"del 80 % va de **{_numeros(pronostico['inferior'])} a {_numeros(pronostico['superior'])}**. "
                      f"La probabilidad estimada de registrar **{evento}** es "
                      f"**{_porcentaje_predictivo(pronostico['probabilidad'])}**.")
        if pronostico["evaluados"]:
            partes.append(f"Al probar el modelo con años anteriores y el mismo horizonte, el intervalo incluyó "
                          f"el conteo real en {pronostico['dentro']} de {pronostico['evaluados']} ocasiones. "
                          f"El error absoluto medio fue de {_numeros(pronostico['error_medio'])} accidentes.")
        else:
            avisos.append("La serie es demasiado corta para comprobar este horizonte con años reservados.")
        limite = ("El modelo supone condiciones parecidas a las de los años observados. Cambios en los "
                  "desplazamientos o en el registro pueden situar el conteo fuera del intervalo.")
        if 2020 in serie.index:
            limite += " El historial incluye 2020, año atípico por la pandemia."
        avisos.append(limite)
    else:
        avisos.append("La serie necesita al menos cuatro años comparables, variación y tres conteos positivos "
                      "para calcular un intervalo y una probabilidad. Aquí se muestran los registros y las medidas.")
    comparacion = "" if umbral_explicito else f" La referencia es el último conteo comparable ({serie.index[-1]})."
    partes.append(f"En {casos} de los {muestra} años observados se registraron {evento} en el período comparable.{comparacion}")
    partes.append(medidas)
    faltan = sorted(set(range(inicio, fin + 1)) - set(serie.index))
    if faltan:
        avisos.append("Se excluyeron años con cobertura incompleta: " + ", ".join(map(str, faltan)) + ".")
    resultado = _resultado("planificar_prevencion", "\n\n".join(partes), (inicio, fin),
                           tabla=tabla, advertencias=avisos)
    resultado["datos"].update(anio_objetivo=anio, temporada=temporada, mes_objetivo=mes, provincia=provincia, clase=clase,
                              umbral=umbral, condicion=condicion, observados=muestra, cumplen=casos,
                              proyeccion=pronostico)
    return resultado


def _descriptiva(fuentes, desde=None, hasta=None, provincia=None):
    serie = _serie(fuentes.accidentes, desde, hasta, provincia)
    inicio, fin = int(serie.index[0]), int(serie.index[-1])
    minimo, maximo = int(serie.min()), int(serie.max())
    extremos = [{"Indicador": etiqueta, "Año": int(anio), "Accidentes": valor}
                for etiqueta, valor in (("Mínimo", minimo), ("Máximo", maximo))
                for anio in serie.index[serie.eq(valor)]]
    desviacion = float(serie.std()) if len(serie) > 1 else None
    return _resultado(
        "estadistica_descriptiva", f"Resumen de los conteos anuales en {_ambito(provincia)}.", (inicio, fin),
        indicadores=[_indicador("Media anual", float(serie.mean())), _indicador("Mediana anual", float(serie.median())),
                     _indicador("Desviación estándar muestral", desviacion), _indicador("Mínimo", minimo),
                     _indicador("Máximo", maximo)],
        tabla=extremos,
        advertencias=["La desviación estándar requiere al menos dos años."] if desviacion is None else [],
    )


def _distribucion(fuentes, dimension, anio, provincia=None, mes=None):
    _periodo(fuentes.accidentes, anio, anio)
    if dimension == "mes":
        base = fuentes.meses()
        base = base[base["medida"].eq("accidentes")]
        campo, valor, etiqueta = "mes", "valor", "Mes"
    else:
        base = fuentes.clases()
        campo, valor, etiqueta = "clase", "accidentes", "Clase de accidente"
    seleccion = base[base["anio"].eq(anio)]
    if provincia:
        seleccion = seleccion[seleccion["provincia"].eq(provincia)]
    if mes is not None:
        if dimension != "mes" or not 1 <= mes <= 12:
            raise ConsultaEstadistica("Indica un mes válido para el desglose mensual.")
        seleccion = seleccion[seleccion["mes"].eq(mes)]
    if seleccion.empty:
        raise ConsultaEstadistica("No hay desglose para ese territorio y año.")
    tabla = [{etiqueta: int(k) if dimension == "mes" else visible(k), "Accidentes": int(v)}
             for k, v in seleccion.groupby(campo)[valor].sum().items()]
    if mes is None:
        esperado = int(_serie(fuentes.accidentes, anio, anio, provincia).iloc[0])
        avisos = ["El desglose tiene cobertura parcial y su suma difiere del total anual."] if sum(
            fila["Accidentes"] for fila in tabla
        ) != esperado else []
        titulo = f"Distribución en {_ambito(provincia)} durante {anio}."
        indicadores = []
    else:
        titulo = f"Accidentes registrados en {_ambito(provincia)} en {MESES[mes - 1]} de {anio}."
        territorios = {provincia} if provincia else set(fuentes.accidentes["provincia"])
        avisos = ["El mes consultado tiene registros para parte del territorio solicitado."] if (
            set(seleccion["provincia"]) != territorios
        ) else []
        indicadores = [_indicador("Accidentes", tabla[0]["Accidentes"])]
    return _resultado(
        "distribucion_accidentes", titulo, (anio, anio), indicadores=indicadores, tabla=tabla,
        grafico=_grafico("barras", f"Accidentes por {etiqueta.lower()}", etiqueta, "Accidentes")
        if mes is None else None, advertencias=avisos,
    )


_ANIO = {"type": "integer", "description": "Año con cuatro dígitos"}
_PROVINCIA = {"type": "string", "description": "Nombre del territorio. Panamá representa la provincia en este campo"}
_PROVINCIAS = {"type": "array", "items": _PROVINCIA, "minItems": 1, "maxItems": 13}
_PERIODO = {"desde": _ANIO, "hasta": _ANIO, "provincia": _PROVINCIA}


def _opciones(*valores):
    return {"type": "string", "enum": list(valores)}


@dataclass(frozen=True)
class Herramienta:
    descripcion: str
    campos: dict
    requeridos: tuple
    ejecutar: Callable

    def esquema(self, nombre):
        return {"name": nombre, "description": self.descripcion, "parameters": {
            "type": "object", "properties": self.campos, "required": list(self.requeridos),
            "additionalProperties": False,
        }}


HERRAMIENTAS = {
    "planificar_prevencion": Herramienta(
        "Estima conteos futuros y probabilidades por territorio y propone medidas de prevención vial. "
        "Las fiestas representan meses completos. El año objetivo es distinto del período histórico desde/hasta.",
        {**_PERIODO, "anio": _ANIO, "temporada": _opciones("anual", *MESES, *prevencion.FIESTAS),
         "umbral": {"type": "integer", "minimum": 0}, "condicion": _opciones(*_COMPARADORES),
         "clase": _opciones("Colision", "Atropello", "Vuelco", "Otras")},
        (), _planificar_prevencion),
    "probabilidad_historica": Herramienta("Proporción observada de años que cumplen un umbral de accidentes.",
        {**_PERIODO, "umbral": {"type": "integer", "minimum": 0},
         "condicion": _opciones(*_COMPARADORES), "temporada": _opciones("anual", *MESES, *prevencion.FIESTAS)},
        ("umbral",), _probabilidad_historica),
    "consultar_total_nacional": Herramienta("Total nacional de accidentes de un año.",
        {"anio": _ANIO}, ("anio",), _total_nacional),
    "consultar_accidentes_provincia": Herramienta("Total de accidentes de una provincia o comarca en un año.",
        {"provincia": _PROVINCIA, "anio": _ANIO}, ("provincia", "anio"), _total_provincia),
    "serie_accidentes": Herramienta("Evolución anual, tendencia descriptiva, acumulado o promedio de un período.",
        {**_PERIODO, "modo": _opciones("acumulado", "promedio", "evolucion")}, (), _serie_accidentes),
    "comparar_anios": Herramienta("Diferencia absoluta y porcentual desde el primer año hasta el segundo.",
        _PERIODO, ("desde", "hasta"), _comparar_anios),
    "ranking_provincial": Herramienta("Ordena o compara territorios por conteo; incluye máximos y mínimos empatados.",
        {"anio": _ANIO, "provincias": _PROVINCIAS, "modo": _opciones("ranking", "maximo", "minimo"),
         "incluir_comarcas": {"type": "boolean"}}, ("anio",), _provincial),
    "consultar_tasas": Herramienta("Tasas por habitantes o vehículos registrados. Sin año usa el último disponible.",
        {"unidad": _opciones("habitantes", "vehiculos"), "anio": _ANIO, "desde": _ANIO, "hasta": _ANIO,
         "provincias": _PROVINCIAS, "modo": _opciones("valor", "serie", "ranking", "maximo", "minimo"),
         "incluir_comarcas": {"type": "boolean"}},
        ("unidad",), _tasas),
    "estadistica_descriptiva": Herramienta("Media, mediana, desviación estándar muestral, máximo y mínimo anual.",
        _PERIODO, (), _descriptiva),
    "distribucion_accidentes": Herramienta("Distribución de accidentes por mes o clase en un año.",
        {"dimension": _opciones("mes", "clase"), "anio": _ANIO, "provincia": _PROVINCIA,
         "mes": {"type": "integer", "minimum": 1, "maximum": 12, "description": "Mes opcional"}},
        ("dimension", "anio"), _distribucion),
}


def validar_accidentes(base, totales_inec=None):
    if base.empty:
        raise ConsultaEstadistica("No hay datos de accidentes disponibles para consultar.")
    if (not {"anio", "provincia", "accidentes"} <= set(base.columns)
            or not pd.api.types.is_integer_dtype(base["anio"]) or not pd.api.types.is_integer_dtype(base["accidentes"])
            or base[["anio", "provincia", "accidentes"]].isna().any().any()
            or base.duplicated(["anio", "provincia"]).any()
            or base["provincia"].map(normalizar).str.contains(r"^(?:total\b|nacional$|pais$|panama pais$|republica\b)").any()
            or base["accidentes"].lt(0).any()):
        raise ConsultaEstadistica("Los datos de accidentes contienen registros incompatibles con el cálculo.")
    if totales_inec is not None and not datos.verificar_totales(base, totales_inec)["coincide"].all():
        raise ConsultaEstadistica("Los conteos de la base no cuadran con los totales oficiales del INEC.")


def ejecutar_herramienta(nombre, argumentos, fuentes):
    """Valida todos los argumentos antes de ejecutar el adaptador."""
    herramienta = HERRAMIENTAS.get(nombre) if isinstance(nombre, str) else None
    if herramienta is None:
        raise ConsultaEstadistica("La herramienta solicitada no está disponible.")
    if not isinstance(argumentos, dict) or not set(herramienta.requeridos) <= argumentos.keys() <= herramienta.campos.keys():
        raise ConsultaEstadistica("La consulta tiene parámetros desconocidos o incompletos.")
    validar_accidentes(fuentes.accidentes)
    nombres = nombres_provincias(fuentes.accidentes)

    def provincia(valor):
        if not isinstance(valor, str) or len(valor) > 60:
            raise ConsultaEstadistica("Indica una provincia o comarca válida.")
        llave = normalizar(valor).removeprefix("provincia de ").removeprefix("comarca ")
        if llave not in nombres:
            raise ConsultaEstadistica("La provincia o comarca indicada no está en los datos del INEC.")
        return nombres[llave]

    validados = {}
    for clave, valor in argumentos.items():
        esquema = herramienta.campos[clave]
        if clave == "provincia":
            valor = provincia(valor)
        elif clave == "provincias":
            if not isinstance(valor, list) or not 1 <= len(valor) <= 13:
                raise ConsultaEstadistica("Indica entre uno y trece territorios.")
            valor = [provincia(item) for item in valor]
            if len(set(valor)) != len(valor):
                raise ConsultaEstadistica("Cada territorio puede aparecer una sola vez.")
        elif esquema["type"] == "integer":
            minimo, maximo = ((1, 12) if clave == "mes" else
                              (0, 999_999_999) if clave == "umbral" else (1000, 9999))
            if type(valor) is not int or not minimo <= valor <= maximo:
                if clave == "umbral":
                    raise ConsultaEstadistica("Indica un umbral entero de accidentes entre 0 y 999 999 999.")
                raise ConsultaEstadistica("Indica un mes válido." if clave == "mes" else "Indica años de cuatro dígitos.")
        elif esquema["type"] == "boolean" and type(valor) is not bool:
            raise ConsultaEstadistica("El parámetro de comarcas debe ser verdadero o falso.")
        elif "enum" in esquema and valor not in esquema["enum"]:
            raise ConsultaEstadistica("La opción solicitada no está disponible.")
        validados[clave] = valor
    return herramienta.ejecutar(fuentes, **validados)
