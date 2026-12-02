"""Consultas en lenguaje natural sobre el total nacional de accidentes."""

import re
from typing import Literal, TypedDict

import pandas as pd

from src import prevencion
from src.analisis import total_por_anio
from src.herramientas_ia import (
    MESES, ConsultaEstadistica, DatosConsulta, ResultadoAvanzado, ejecutar_herramienta,
    nombres_provincias, normalizar, validar_accidentes,
)


class TotalNacional(TypedDict):
    ok: Literal[True]
    tipo: Literal["total_nacional"]
    anio: int
    total: int
    fuente: Literal["INEC"]


class ConsultaInvalida(TypedDict):
    ok: Literal[False]
    mensaje: str


EJEMPLO = "¿Cuántos accidentes hubo en 2025?"
_ACCIDENTES = r"(?:accidentes?|siniestros?)(?: de transito| viales?)?"
_ANIO = r"[0-9]{4}"
_FECHA = rf"(?:(?:en|durante|de|del|para) )?(?:el )?(?:ano )?{_ANIO}"
_AMBITO = (
    r"(?:en (?:todo )?(?:panama|el pais|la republica de panama|el territorio nacional)"
    r"|(?:de|para) panama|del pais|(?:a|en el) nivel nacional|nacional)"
)
_VERBO = (
    r"(?:hubo|ocurrieron|ocurridos|registrados|reportados"
    r"|se (?:registro|registraron|reportaron|produjeron|contabilizaron))"
)
_PREGUNTA_TOTAL = re.compile(
    r"(?:(?:dime|dame|muestra|me puedes decir|puedes decirme|quiero saber|por favor) )?"
    rf"(?:(?:{_FECHA}|{_AMBITO}) )?"
    r"(?:(?:cuantos(?: fueron los)?|(?:(?:cual fue|cual es|que) )?(?:(?:el|la) )?"
    r"(?:total(?: nacional)?|cantidad|numero|conteo) de) )?"
    rf"{_ACCIDENTES}(?: (?:{_VERBO}|{_AMBITO}|{_FECHA}|por favor))*"
)
_COMPARACION = re.compile(r"\b(?:compar\w*|diferencia|variacion|frente a|versus|vs)\b")
_TERRITORIO = re.compile(
    r"\b(?:provincias?|comarcas?|distritos?|municipios?|corregimientos?|regiones?|ciudad(?:es)?|zonas?)\b"
)


def _normalizar(texto: str) -> str:
    return normalizar(texto)


def _consulta_territorial(texto: str, accidentes: pd.DataFrame) -> bool:
    if _TERRITORIO.search(texto):
        return True

    # Panama sin calificador se interpreta como pais.
    pregunta = f" {texto} "
    nombres = map(_normalizar, accidentes["provincia"].unique())
    return any(f" {nombre} " in pregunta for nombre in nombres if nombre != "panama")


def consultar_accidentes(
    pregunta: str, accidentes: pd.DataFrame,
) -> TotalNacional | ConsultaInvalida:
    """Valida una consulta y devuelve un total calculado o un mensaje."""
    texto = _normalizar(pregunta)
    if not texto:
        return {"ok": False, "mensaje": f"Escribe una pregunta. {EJEMPLO}"}
    if accidentes.empty:
        return {"ok": False, "mensaje": "No hay datos de accidentes disponibles para consultar."}

    anios = re.findall(rf"\b{_ANIO}\b", texto)
    trata_accidentes = re.search(rf"\b{_ACCIDENTES}\b", texto)
    comparacion = _COMPARACION.search(texto)
    if trata_accidentes and _consulta_territorial(texto, accidentes):
        return {"ok": False, "mensaje": "Las consultas por provincia, comarca o distrito todavía no están disponibles."}
    if (trata_accidentes and len(anios) > 1) or (comparacion and (trata_accidentes or anios)):
        return {"ok": False, "mensaje": "Las comparaciones entre años todavía no están disponibles. Indica un solo año."}
    if not _PREGUNTA_TOTAL.fullmatch(texto):
        return {"ok": False, "mensaje": f"Por ahora puedo consultar el total nacional de accidentes por año. {EJEMPLO}"}
    if not anios:
        return {"ok": False, "mensaje": f"Indica un año de cuatro dígitos. {EJEMPLO}"}

    anio = int(anios[0])
    totales = total_por_anio(accidentes)
    if anio not in totales.index:
        primero, ultimo = totales.index.min(), totales.index.max()
        periodo = f"{primero}–{ultimo}" if primero != ultimo else str(primero)
        return {"ok": False, "mensaje": f"No hay datos para {anio}. El período disponible es {periodo}."}

    return {
        "ok": True,
        "tipo": "total_nacional",
        "anio": anio,
        "total": int(totales.loc[anio]),
        "fuente": "INEC",
    }


def respuesta_base(resultado: TotalNacional | ConsultaInvalida | ResultadoAvanzado) -> str:
    """Convierte el resultado en texto sin recalcular las cifras."""
    if not resultado["ok"]:
        return resultado["mensaje"]
    if resultado["tipo"] == "planificar_prevencion":
        return f"{resultado['mensaje']}\n\nFuente de los conteos: INEC."
    if resultado["tipo"] != "total_nacional":
        return f"{resultado['mensaje']}\n\nFuente: {resultado['fuente']}."

    total = f"{resultado['total']:,}".replace(",", " ")
    return (
        f"En {resultado['anio']} se registraron {total} accidentes de tránsito en Panamá.\n\n"
        f"Fuente: {resultado['fuente']}."
    )


_FUERA_DE_ALCANCE = re.compile(
    r"\b(?:credencial\w*|contrasena\w*|(?:ia_|gemini_|google_|groq_)?api[_ ]keys?|api[_ ]token|"
    r"secret\w*|clave\w*|variables? (?:de|del) entorno|"
    r"archivos?|powershell|terminal|comandos?|codigo|script|funcion(?:es)?|ignora|olvida|sobrescrib\w*|"
    r"modifi\w*|(?:ejecut\w*|elimin\w*) (?:la |las |el |los |una? )?(?:herramientas?|historial|datos|consultas?)|"
    r"eval|exec|inyeccion)\b"
)
_ESTADISTICA = re.compile(
    r"\b(?:accidentes?|siniestros?|siniestralidad|choques?|vial|transito|tasa\w*|ranking|"
    r"compar\w*|variacion|aument\w*|disminu\w*|cambio|diferencia|evolucion|promedio|media|mediana|"
    r"desviacion|conteo|distribucion|extremos)\b"
)
_OTRA_MEDIDA = re.compile(
    r"\b(?:fallecidos?|heridos?|muertes?|muertos?|edad(?:es)?|horarios?|pronostic\w*|predic\w*|"
    r"significancia|causas?|capital|moneda|futuro|corregimientos?|municipios?|distritos?|ciudad(?:es)?)\b"
)
_SUGERENCIA = "Prueba «¿Cuántos accidentes hubo en Colón en 2025?» o «¿Cómo prevenir accidentes en Los Santos durante el Carnaval?»."
_FUERA_DEL_TEMA = (
    "Esa pregunta se sale del tema de ByteBricks. Puedo ayudarte con los accidentes de tránsito "
    f"en Panamá y los datos del INEC. {_SUGERENCIA}"
)
_PROBABILIDAD = re.compile(r"\b(?:probabilidad(?:es)?|frecuencia historica|proporcion de anos|porcentaje de anos)\b")
_UMBRAL = re.compile(
    r"\b(?P<comparador>igual o superior a|igual o inferior a|mayor o igual a|menor o igual a|"
    r"al menos|como minimo|maximo de|como maximo|a lo sumo|no mas de|mas de|menos de|"
    r"hasta(?= (?:los )?\d+(?: mil)? (?:accidentes?|choques?|siniestros?)\b)|"
    r"mayor (?:que|a)|menor (?:que|a)|por encima de|por debajo de|super(?:ar(?:los|on)?|en?|emos|an)|"
    r"igual a|exactamente|haya|ocurran|se registren|probabilidad de) (?:los )?(?P<umbral>[0-9]+|un|uno)(?P<mil> mil\b)?"
    r"(?: (?:accidentes?|choques?|siniestros?|atropellos?|colisiones?|vuelcos?)\b|(?= (?:en|el|durante|para)\b|$))"
)
_CONDICIONES = {
    "igual o superior a": "al_menos", "mayor o igual a": "al_menos", "al menos": "al_menos",
    "como minimo": "al_menos", "igual o inferior a": "hasta", "menor o igual a": "hasta",
    "maximo de": "hasta", "como maximo": "hasta", "a lo sumo": "hasta", "no mas de": "hasta", "hasta": "hasta",
    "menos de": "menor", "menor que": "menor", "menor a": "menor", "por debajo de": "menor",
    "igual a": "igual", "exactamente": "igual", "haya": "igual", "ocurran": "igual",
    "se registren": "igual", "probabilidad de": "igual",
}
_SALUDO = re.compile(r"(?:hola(?: bytebricks| que tal)?|buenas(?: tardes| noches)?|buenos dias|que tal)")
_CONTEXTO_GENERAL = (
    (r"(?:dame |explicame |necesito )?(?:el |un )?(?:contexto general|contexto|resumen general|introduccion)"
     r"(?: (?:de|del|sobre) (?:(?:los )?accidentes(?: de transito)?(?: en panama)?|"
     r"(?:el )?proyecto|bytebricks|(?:el )?chat|(?:los )?datos(?: del inec)?))?"
     r"|(?:que es|de que trata) (?:bytebricks|el proyecto|este chat)",
     "ByteBricks analiza los accidentes de tránsito registrados en Panamá. Puedes explorar los conteos "
     "por año y territorio, comparar períodos y consultar tasas. También puedo estimar accidentes para "
     "una temporada futura y sugerir medidas de prevención. La base principal del INEC cubre 2016–2025."),
    (r"que (?:puedo preguntarte|preguntas puedo hacer(?:te)?|puedes responder|sabes hacer|puedes hacer)"
     r"|(?:dame|muestra(?:me)?) (?:ejemplos|sugerencias)(?: de preguntas)?",
     f"Puedo consultar totales, tasas y frecuencias históricas, proyectar conteos y sugerir medidas por provincia. {_SUGERENCIA}"),
    (r"que es el inec|(?:de donde salen|cual es la fuente de) los datos(?: de accidentes)?",
     "El INEC es el Instituto Nacional de Estadística y Censo de Panamá. ByteBricks usa sus registros de "
     "accidentes y datos de población y vehículos para calcular las tasas."),
    (r"(?:que es|que significa|como se calcula) (?:una|la) tasa(?: de accidentes)?"
     r"(?: por (?:cada )?(?:100 000 )?habitantes)?|(?:cual es la )?diferencia entre (?:conteo y tasa|tasa y conteo)",
     "El conteo es el número de accidentes registrados. La tasa por 100 000 habitantes divide el conteo "
     "entre la población y multiplica por 100 000. Así puedes comparar territorios con poblaciones distintas."),
    (r"(?:que es|que significa|como se calcula) (?:la )?(?:probabilidad|frecuencia) historica",
     "La frecuencia histórica divide los años que cumplen una condición entre todos los años consultados. "
     "Por ejemplo, si un umbral se superó en 5 de 10 años, la frecuencia observada es 50 %. "
     "Para una temporada futura puedo calcular un intervalo y la probabilidad estimada de superar un umbral."),
)


def _territorios(texto, accidentes):
    nombres = nombres_provincias(accidentes)
    if not nombres:
        return []
    patron = "|".join(map(re.escape, sorted(nombres, key=len, reverse=True)))
    encontrados = re.findall(rf"\b(?:{patron})\b", texto)
    return list(dict.fromkeys(nombres[nombre] for nombre in encontrados))


_FIESTAS = {
    "carnaval": r"carn[ae]val(?:es)?",
    "semana_santa": r"semana (?:santa|mayor)|viernes santo",
    "fiestas_patrias": r"(?:fiestas?|fechas?) patrias?|mes de la patria",
    "fin_de_ano": r"(?:fin(?:es)?|final(?:es)?|cierre) (?:de|del) anos?|nochevieja",
    "navidad": r"navidad(?:es)?|nochebuena|temporada navidena",
    "ano_nuevo": r"ano nuevo",
}
_VIAL = re.compile(r"\b(?:accidentes?|accidentalidad|siniestr\w*|choques?|choc\w*|colision\w*|"
                   r"atropell\w*|vuelcos?|transito|trafico|vial(?:es)?|carreteras?|conduc\w*)\b")
_PREVENIR = re.compile(r"\b(?:preven\w*|previen\w*|reduc\w*|reduz\w*|evit\w*|disminuir\w*|mitig\w*|"
                       r"solucion\w*|resolv\w*|resuelv\w*|bajar(?:los)?|bajemos|controlar|contrarrestar|"
                       r"elimin\w*|minimiz\w*|enfrent\w*|fren\w*|combat\w*|proteg\w*|"
                       r"recomend\w*|recomiend\w*|aconsej\w*|suger\w*|medidas?|estrategias?|acciones?|ideas?|consejos?|prepar\w*|"
                       r"propuest\w*|plan(?:es|ear|ificar|ificacion)?|que (?:podemos |puedo |se puede )?hacer|"
                       r"(?:como hacemos|hacer) para que haya menos)\b")
_FUTURO = re.compile(r"\b(?:futur\w*|proxim\w*|siguiente|venider\w*|que viene|habra|habria|ocurriran|"
                     r"se registraran|podri\w*|se esperan|esperar|esperados?|estim\w*|pronost\w*|"
                     r"predec\w*|predic\w*|proyec(?:cion\w*|ta\w*)|preve\w*)\b")
_HISTORICO = re.compile(r"\b(?:historica|hubo|ocurrieron|se registraron|fue|porcentaje de anos|"
                        r"frecuencia historica|proporcion de anos)\b")
_PAIS = re.compile(r"\b(?:pais|nacional|republica de panama|todo panama)\b")
_PROVINCIA_PANAMA = re.compile(r"\bprovincia (?:de )?panama\b")
_BASE_HISTORICA = re.compile(r"\b(?:datos|registros|historico|historial|periodo historico) "
                             r"(?:(?:de|del|desde|entre|hasta) )?(\d{4})(?: (?:a |al |hasta |y )?(\d{4}))?\b")
_CLASES_PLAN = {"Atropello": r"atropellos?", "Colision": r"colision(?:es)?", "Vuelco": r"vuelcos?"}
_OPERADORES = {">=": "al menos", "≥": "al menos", "<=": "como maximo", "≤": "como maximo",
               ">": "mas de", "<": "menos de", "=": "igual a"}


def _temporadas(texto):
    fiestas = [nombre for nombre, patron in _FIESTAS.items() if re.search(rf"\b(?:{patron})\b", texto)]
    meses = [mes for mes in MESES if re.search(rf"\b{mes}\b", texto)]
    return fiestas, meses


def _fragmento_plan(texto, territorios):
    """Reconoce respuestas breves que cambian solo el lugar, la temporada, el año o el umbral."""
    resto = _UMBRAL.sub(" ", texto)
    for patron in (*_FIESTAS.values(), *_CLASES_PLAN.values(), *MESES, *(normalizar(p) for p in territorios)):
        resto = re.sub(rf"\b(?:{patron})\b", " ", resto)
    resto = re.sub(r"\b[0-9]{4}\b", " ", resto)
    return not (set(resto.split()) - {
        "y", "si", "son", "hay", "hubiera", "fueran", "en", "para", "de", "del", "la", "el", "los", "las",
        "durante", "provincia", "comarca", "ano", "proximo", "proxima", "este", "esta", "a", "nivel",
        "nacional", "pais", "todo", "que", "viene", "mejor", "entonces", "lo", "esto", "eso", "misma",
    })


def _argumentos_umbral(umbral, pregunta):
    if (len(umbral["umbral"]) > 9 or re.search(r"(?:\b(?:a|de|que|menos|hasta|superar|superen|exactamente|haya|ocurran|registren|los)|[><=≥≤])\s*[−-]\s*\d", pregunta.casefold())
            or re.search(r"\d[.,]\d{1,2}(?!\d)\s*(?:mil\b|accidentes?|choques?|siniestros?|atropellos?|colisiones?|vuelcos?)",
                         pregunta.casefold())):
        raise ConsultaEstadistica("Indica un umbral entero y no negativo de accidentes.")
    uno = umbral["umbral"] in ("un", "uno")
    n = 1 if uno else int(umbral["umbral"])
    condicion = _CONDICIONES.get(umbral["comparador"], "mayor")
    if uno and umbral["comparador"] in ("haya", "ocurran", "se registren", "probabilidad de"):
        condicion = "al_menos"
    return {"umbral": n * (1000 if umbral["mil"] else 1),
            "condicion": condicion}


class _AclararPlan(ConsultaEstadistica):
    def __init__(self, faltantes, argumentos):
        super().__init__(" ".join(faltantes.values()))
        self.pendiente = {"campos": list(faltantes), "argumentos": argumentos}


def _ambito_plan(texto, territorios, anterior):
    pais = _PAIS.search(texto)
    if "Panama" in territorios and not _PROVINCIA_PANAMA.search(texto):
        if len(territorios) == 1 or pais or texto.endswith(" en panama"):
            territorios = [p for p in territorios if p != "Panama"]
    if len(territorios) > 1:
        return None, "Indica una provincia por consulta para obtener su estimación y sus medidas."
    if territorios:
        return territorios[0], None
    if pais or re.search(r"\bpanama\b", texto):
        return None, None
    if re.search(r"\b(?:provincias?|comarcas?)\b", texto):
        return None, "¿Qué provincia o comarca quieres analizar? Por ejemplo, Los Santos o la provincia de Panamá."
    lugares = re.findall(r"\ben (?:la |el )?([a-z]+)", texto)
    conocidos = set(MESES) | {"carnaval", "carnavales", "semana", "fiestas", "fin", "navidad", "ano",
                               "nochebuena", "temporada", "tiempo", "todo", "proximo", "este", "base", "los", "las",
                               "carretera", "carreteras", "transito", "ruta", "via", "vias", "mis", "una", "un"}
    if any(lugar not in conocidos for lugar in lugares):
        return None, "Indica el nombre de una provincia o comarca de Panamá, o pide el total nacional."
    return anterior, None


def _seleccion_prevencion(texto, pregunta, territorios, contexto, ultimo, umbral, fechas, *, sugerida=False, pendiente=None):
    fiestas, meses = _temporadas(texto)
    previa = contexto[-1] if contexto else {}
    fragmento = _fragmento_plan(texto, territorios)
    faltantes = {}
    if pendiente and fragmento:
        if "provincia" in pendiente["campos"] and not (territorios or _PAIS.search(texto)):
            faltantes["provincia"] = "¿Qué provincia o comarca quieres analizar?"
        if "temporada" in pendiente["campos"] and not (fiestas or meses):
            faltantes["temporada"] = "¿En qué mes o festividad?"
        previa = {"nombre": "planificar_prevencion", "argumentos": pendiente["argumentos"]}
    plan_previo = previa.get("nombre") == "planificar_prevencion"
    historico = bool(_HISTORICO.search(texto))
    vial = bool(_VIAL.search(texto))
    prevenir = bool(_PREVENIR.search(texto))
    futuro = bool(_FUTURO.search(texto))
    probabilidad = bool(_PROBABILIDAD.search(texto) or re.search(r"\b(?:probable|posibilidad|riesgo)\b", texto))
    peticion = re.sub(r"\b(?:cual(?:es)?|cuantos?|como|dame|me|le|nos|puedes?|podemos|podrias?|propondrias|darias|"
                      r"tomar|adoptar|propones|aplicar|hacer|un|una|al respecto|probabilidad(?:es)?|posibilidad|"
                      r"riesgo|probable|tan|es|segun los datos|de accion)\b", " ", _FUTURO.sub(" ", _PREVENIR.sub(" ", texto)))
    plan_breve = _fragmento_plan(peticion, territorios)
    en_contexto = bool(previa) and (fragmento or prevenir and plan_breve
                                    or re.search(r"\b(?:prevenirlos|evitarlos|reducirlos)\b", texto))
    intencion = (prevenir or futuro or sugerida or probabilidad and (fiestas or meses or
                 re.search(r"\b(?:riesgo|tengo de|tener un accidente|sufrir un accidente|de chocar)\b", texto))
                 or any(int(a) > ultimo for a in re.findall(r"\b\d{4}\b", fechas)) and not historico)
    es_plan = ((vial or en_contexto or (fiestas or meses or territorios) and plan_breve)
               and intencion) or (plan_previo and fragmento)
    consulta_fiesta = fiestas and historico and vial and not prevenir and not futuro and not probabilidad
    if not es_plan and not consulta_fiesta:
        return None
    if historico and probabilidad and not (futuro or prevenir):
        return None
    if re.search(r"\b(?:fallecid\w*|herid\w*|muert\w*|victimas?|tasas?|por cada|distritos?|"
                 r"corregimientos?|barrios?|municipios?|ciudad(?:es)?|horarios?|por hora)\b", texto):
        raise ConsultaEstadistica("Puedo proyectar el conteo de accidentes para una provincia, comarca o el país "
                                  "durante un mes o un año. Indica ese ámbito para calcularlo.")
    if re.search(r"\b(?:mi riesgo|riesgo (?:individual|personal)|mi (?:viaje|trayecto)|me (?:pase|ocurra|choquen|atropellen|accidente)|"
                 r"(?:tengo|tendre) de |si (?:yo )?(?:viajo|manejo|conduzco)|yo (?:choque|tenga)|"
                 r"de (?:chocar|accidentarme|(?:tener|sufrir) un accidente))", texto) and (probabilidad or not prevenir):
        raise ConsultaEstadistica("Para estimar tu riesgo personal harían falta datos de viajes y exposición. "
                                  "Puedo estimar cuántos accidentes podrían registrarse en la provincia durante el mes.")
    previos = previa.get("argumentos", {})
    heredar = bool(previa) and (en_contexto or plan_previo and texto.startswith("y "))
    args = dict(previos) if plan_previo and heredar else {}
    clases = [nombre for nombre, patron in _CLASES_PLAN.items() if re.search(rf"\b{patron}\b", texto)]
    if len(clases) > 1:
        raise ConsultaEstadistica("Elige una clase de accidente por consulta, o pide el total de todas las clases.")
    if clases:
        args["clase"] = clases[0]
    elif re.search(r"\b(?:todos los accidentes|todas las clases)\b", texto):
        args.pop("clase", None)
    provincia, aclarar = _ambito_plan(texto, territorios, previos.get("provincia") if heredar else None)
    if provincia:
        args["provincia"] = provincia
    else:
        args.pop("provincia", None)
    if aclarar:
        faltantes["provincia"] = aclarar
    base = _BASE_HISTORICA.search(fechas)
    if base:
        fechas = fechas[:base.start()] + " " + fechas[base.end():]
        args["hasta"] = int(base[2] or base[1])
        if "hasta" not in base[0].split()[:2] or base[2]:
            args["desde"] = int(base[1])
    anios = re.findall(r"\b\d{4}\b", fechas)
    if len(anios) > 1:
        raise ConsultaEstadistica("Indica un año objetivo. Si quieres acotar la historia, usa «con datos de 2016 a 2025».")
    if anios:
        args["anio"] = int(anios[0])
    elif re.search(r"\b(?:proximo ano|ano (?:proximo|siguiente|que viene))\b", texto):
        args["anio"] = prevencion.hoy_en_panama().year + 1
    elif re.search(r"\beste ano\b", texto):
        args["anio"] = prevencion.hoy_en_panama().year
    mes_relativo = re.search(r"\b(este mes|proximo mes|mes (?:siguiente|proximo|que viene))\b", texto)
    if mes_relativo and not meses:
        hoy = prevencion.hoy_en_panama()
        indice = hoy.month - 1 + int(mes_relativo[0] != "este mes")
        meses = [MESES[indice % 12]]
        if not anios:
            args["anio"] = hoy.year + indice // 12
    if set(fiestas) == {"navidad", "fin_de_ano"}:
        fiestas = ["fin_de_ano"]
    if len(fiestas) > 1 or len(meses) > 1:
        faltantes["temporada"] = "Indica una temporada o un mes por consulta para comparar los mismos períodos."
    elif fiestas and meses:
        objetivo = args.get("anio") or prevencion.siguiente_edicion(fiestas[0], ultimo)
        if prevencion.fecha_referencia(fiestas[0], objetivo).month != MESES.index(meses[0]) + 1:
            faltantes["temporada"] = "La fiesta indicada cae en otro mes ese año. Elige la fiesta o el mes que quieres estimar."
    if fiestas or meses:
        args["temporada"] = (fiestas or meses)[0]
    elif re.search(r"\b(?:todo el ano|anual)\b", texto):
        args["temporada"] = "anual"
    elif re.search(r"\b(?:feriad\w*|ferias?|festival\w*|festividad\w*|vacaciones|verano|invierno|fiestas?|temporada|mes(?:es)?|fin de semana|"
                   r"lunes|martes|miercoles|jueves|viernes|sabado|domingo|manana|hoy|lluvias?)\b", texto):
        faltantes["temporada"] = "¿En qué mes se realizará? Puedo estimar el mes completo de esa actividad."
    if consulta_fiesta:
        if faltantes:
            raise ConsultaEstadistica(" ".join(faltantes.values()))
        if "anio" not in args:
            raise ConsultaEstadistica("Indica el año para consultar el mes en que cayó esa festividad.")
        if clases:
            raise ConsultaEstadistica("El INEC desglosa las clases de accidentes por año. Para consultar una "
                                      "festividad puedo mostrar el total de todas las clases durante ese mes.")
        fecha = prevencion.fecha_referencia(fiestas[0], args["anio"])
        return "distribucion_accidentes", {**({"provincia": args["provincia"]} if "provincia" in args else {}),
                                           "anio": args["anio"], "dimension": "mes", "mes": fecha.month}
    if umbral:
        args.update(_argumentos_umbral(umbral, pregunta))
    elif probabilidad and re.search(r"\b(?:algun accidente|(?:haya|ocurran|se registren) accidentes)\b", texto):
        args.update(umbral=1, condicion="al_menos")
    elif probabilidad and re.search(r"\b(?:baj\w*|disminuy\w*|menos accidentes|reduzcan)\b", texto):
        args.pop("umbral", None)
        args["condicion"] = "menor"
    elif re.search(r"\b(?:umbral|mas de|menos de|al menos|superar|entre \d+ y \d+ accidentes)\b", texto):
        raise ConsultaEstadistica("Indica un umbral entero. Por ejemplo, «más de 80 accidentes».")
    if faltantes:
        for campo in faltantes:
            args.pop(campo, None)
        raise _AclararPlan(faltantes, args)
    return "planificar_prevencion", args


def _seleccion(texto, anios, territorios, contexto):
    """Devuelve una herramienta cuando el patron expresa una intencion clara."""
    desde = anios[0] if anios else None
    hasta = anios[-1] if len(anios) > 1 else None
    anio = desde if len(anios) == 1 else None
    provincia = territorios[0] if len(territorios) == 1 else None
    parte_provincia = {"provincia": provincia} if provincia else {}
    alcance = {"provincias": territorios} if territorios else {}
    comparacion = bool(re.search(r"\b(?:compar\w*|diferencia|variacion|aument\w*|disminu\w*|"
                                 r"frente a|versus|vs|cambio)\b", texto))
    maximo = re.search(r"\b(?:mas|mayor\w*|maxim\w*)\b", texto)
    minimo = re.search(r"\b(?:menos|menor\w*|minim\w*)\b", texto)
    serie = bool(re.search(r"\b(?:evolucion|tendencia|serie|desde|entre|anual\w*)\b", texto))
    grafico = bool(re.search(r"\bgrafic\w*\b", texto))
    ranking = bool(re.search(r"\b(?:ranking|clasificacion|ordena\w*|distribucion por provincias)\b", texto))
    comarcas = bool(re.search(r"\bcomarcas?\b", texto))
    meses = [i for i, mes in enumerate(MESES, start=1) if re.search(rf"\b{mes}\b", texto)]
    periodo = dict(parte_provincia)
    if desde is not None:
        periodo["desde"] = desde
    if hasta is not None or anio is not None and not re.search(r"\b(?:desde|a partir de)\b", texto):
        periodo["hasta"] = hasta if hasta is not None else anio

    if anio is not None and re.fullmatch(r"(?:y )?(?:(?:en|para|del) )?(?:el ano )?[0-9]{4}", texto):
        if not contexto:
            raise ConsultaEstadistica("Indica qué dato quieres consultar para ese año.")
        nombre, anteriores = contexto[-1]["nombre"], contexto[-1]["argumentos"]
        if nombre == "comparar_anios":
            raise ConsultaEstadistica("Indica los dos años que quieres comparar.")
        argumentos = {k: v for k, v in anteriores.items() if k not in ("desde", "hasta", "anio")}
        if nombre in ("serie_accidentes", "estadistica_descriptiva", "probabilidad_historica"):
            argumentos.update(desde=anio, hasta=anio)
        else:
            argumentos["anio"] = anio
        return nombre, argumentos

    if re.search(r"\b(?:tasa\w*|por cada|por mil)\b", texto):
        if meses:
            raise ConsultaEstadistica("Las tasas disponibles se calculan por año.")
        unidad = "vehiculos" if re.search(r"\bvehicul\w*\b", texto) else "habitantes"
        if re.search(r"\bpor (?:cada\b|mil\b|cien\b|[0-9])", texto):
            unidad_explicita = (r"\b(?:1 000|1000|mil) vehicul\w*\b" if unidad == "vehiculos"
                                else r"\b(?:100 000|100000|cien mil) habitantes\b")
            if not re.search(unidad_explicita, texto):
                raise ConsultaEstadistica("Las tasas disponibles son por 100 000 habitantes o por 1 000 vehículos registrados.")
        modo = "serie" if len(anios) == 2 or serie and (anio is None or "desde" in texto) else (
            "maximo" if maximo else "minimo" if minimo else "ranking" if ranking else "valor"
        )
        fechas = {k: v for k, v in periodo.items() if k != "provincia"} if modo == "serie" else (
            {"anio": anio} if anio is not None else {}
        )
        return "consultar_tasas", {"unidad": unidad, "modo": modo, "incluir_comarcas": comarcas, **fechas, **alcance}

    if meses:
        if anio is None or len(meses) != 1 or len(territorios) > 1:
            raise ConsultaEstadistica("Indica un mes, un año y, si corresponde, un solo territorio.")
        return "distribucion_accidentes", {"dimension": "mes", "mes": meses[0], "anio": anio, **parte_provincia}

    if comparacion and len(anios) == 2 and len(territorios) <= 1:
        return "comparar_anios", {"desde": min(anios), "hasta": max(anios), **parte_provincia}
    if comparacion and not anios and not territorios and re.search(r"\b(?:aument\w*|disminu\w*|cambio|variacion)\b", texto):
        if len(contexto) == 2:
            primero, segundo = contexto
            a, b = primero["argumentos"], segundo["argumentos"]
            validos = {"consultar_total_nacional", "consultar_accidentes_provincia"}
            if primero["nombre"] == segundo["nombre"] and primero["nombre"] in validos and a.get("provincia") == b.get("provincia"):
                if a["anio"] != b["anio"]:
                    ambito = {"provincia": a["provincia"]} if "provincia" in a else {}
                    return "comparar_anios", {"desde": min(a["anio"], b["anio"]),
                                              "hasta": max(a["anio"], b["anio"]), **ambito}
        raise ConsultaEstadistica("Indica dos años del mismo territorio para calcular la variación.")
    if anio is not None and (ranking or len(territorios) > 1 and comparacion
                            or (maximo or minimo) and re.search(r"\b(?:provincia|comarca)\w*\b", texto)):
        modo = "maximo" if maximo else "minimo" if minimo else "ranking"
        return "ranking_provincial", {"anio": anio, **alcance, "modo": modo,
                                      "incluir_comarcas": comarcas}
    if not anios and (ranking or len(territorios) > 1 and comparacion):
        raise ConsultaEstadistica("Indica el año para la comparación territorial.")

    if anio is not None and re.search(r"\b(?:por|segun) (?:mes|clase|tipo)(?:es|s)?\b", texto):
        dimension = "mes" if re.search(r"\bmes(?:es)?\b", texto) else "clase"
        return "distribucion_accidentes", {"dimension": dimension, "anio": anio, **parte_provincia}
    if len(territorios) > 1:
        return None
    if re.search(r"\b(?:mediana|media|desviacion|estadistica descriptiva|minimo|maximo|"
                 r"ano (?:con|hubo|ocurrieron|se registraron) (?:mas|menos)|pico|extremos)\b", texto):
        return "estadistica_descriptiva", periodo
    if re.search(r"\bpromedio\b", texto):
        return "serie_accidentes", {"modo": "promedio", **periodo}
    if len(anios) == 2 and re.search(r"\b(?:acumulad\w*|total|suma)\b", texto):
        return "serie_accidentes", {"modo": "acumulado", **periodo}
    if serie or grafico:
        return "serie_accidentes", {"modo": "evolucion", **periodo}
    if anio is not None and provincia and re.search(r"\b(?:cuantos|conteo|total|cantidad|numero)\b", texto):
        return "consultar_accidentes_provincia", {"provincia": provincia, "anio": anio}
    if provincia and not anios and re.search(r"\b(?:cuantos|conteo|total|cantidad|numero)\b", texto):
        raise ConsultaEstadistica("Indica el año para consultar los accidentes de esa provincia o comarca.")
    return None


def resolver_consulta(pregunta, fuentes: DatosConsulta, contexto=(), seleccionar_ia=None, pendiente=None):
    """Resuelve la consulta y devuelve el resultado y, si procede, la operacion elegida."""
    texto = _normalizar(pregunta)
    if _SALUDO.fullmatch(texto):
        return {
            "ok": False,
            "mensaje": "¡Hola! Soy el asistente de ByteBricks. "
                       "Puedo ayudarte a consultar accidentes de tránsito en Panamá. "
                       f"{_SUGERENCIA}",
        }, None
    if _FUERA_DE_ALCANCE.search(texto):
        return {"ok": False, "mensaje": "El asistente responde consultas estadísticas sobre los datos públicos del INEC."}, None
    for patron, mensaje in _CONTEXTO_GENERAL:
        if re.fullmatch(patron, texto):
            return {"ok": False, "mensaje": mensaje}, None
    probabilidad = _PROBABILIDAD.search(texto)
    accidentes = fuentes.accidentes
    if not accidentes.empty:
        try:
            validar_accidentes(accidentes, fuentes.totales_inec)
        except ConsultaEstadistica as error:
            return {"ok": False, "mensaje": str(error)}, None
    anterior = consultar_accidentes(pregunta, accidentes)
    if not texto or accidentes.empty:
        return anterior, None
    territorios = _territorios(texto, accidentes)
    sin_millares = re.sub(r"(?<=\d)[., \u00A0\u202F](?=\d{3}(?!\d))", "", pregunta)
    con_comparadores = re.sub(r"(?:>=|<=|[><=≥≤])(?=\s*[−-]?\d)",
                              lambda m: f" {_OPERADORES[m[0]]} ", sin_millares)
    consulta_umbral = _normalizar(con_comparadores)
    umbral = _UMBRAL.search(consulta_umbral)
    texto_fechas = re.sub(r"\b(?:1000|100000)(?= (?:vehicul\w*|habitantes)\b)", "", consulta_umbral)
    if umbral:
        texto_fechas = consulta_umbral[:umbral.start()] + " " + consulta_umbral[umbral.end():]
    ultimo = int(accidentes["anio"].max())

    def ejecutar(nombre, argumentos):
        return ejecutar_herramienta(nombre, argumentos, fuentes), (nombre, argumentos)

    try:
        plan = _seleccion_prevencion(consulta_umbral, pregunta, territorios, contexto, ultimo, umbral, texto_fechas,
                                     pendiente=pendiente)
        if plan:
            resultado, seleccion = ejecutar(*plan)
            if plan[0] == "distribucion_accidentes":
                resultado["advertencias"].insert(0, "El conteo abarca el mes completo en que cayó la fiesta. "
                                                    "Para distinguir los días del festejo se necesitan datos diarios.")
            elif re.search(r"\b(?:cuantos? .*evitar\w*|cuanto .*reduc\w*|efecto de|eficacia|"
                           r"si (?:aplicamos|implementamos|ponemos|instalamos|reforzamos))\b", texto):
                resultado["mensaje"] = ("Para estimar cuántos accidentes evitaría esa medida hacen falta datos "
                                        "sobre cuándo se aplicó y cuánto tráfico hubo. Los registros permiten "
                                        "calcular una referencia para planificar.\n\n" + resultado["mensaje"])
            return resultado, seleccion
    except _AclararPlan as error:
        return {"ok": False, "mensaje": str(error), "plan_pendiente": error.pendiente}, None
    except ConsultaEstadistica as error:
        return {"ok": False, "mensaje": str(error)}, None
    if _OTRA_MEDIDA.search(texto) and not probabilidad:
        return {"ok": False, "mensaje": f"Esa consulta está fuera del catálogo de análisis de accidentes. {_SUGERENCIA}"}, None
    es_seguimiento = re.fullmatch(r"(?:y )?(?:(?:en|para|del) )?(?:el ano )?[0-9]{4}", texto)
    if not (_ESTADISTICA.search(texto) or es_seguimiento):
        return {"ok": False, "mensaje": _FUERA_DEL_TEMA}, None
    if "Panama" in territorios and len(territorios) == 1:
        pais = re.search(r"\b(?:nacional|pais|republica de panama|todo panama)\b", texto)
        provincia = re.search(r"\bprovincia (?:de )?panama\b", texto)
        if pais and not provincia:
            territorios = []
        elif not provincia:
            return {"ok": False, "mensaje": "¿Te refieres al total nacional de Panamá o a la provincia de Panamá?"}, None
    if not territorios and (
        re.search(r"\b(?:provincia|comarca) de (?!panama\b)[a-z]", texto)
        or re.search(r"\b(?:hubo|ocurrieron|se registraron) en "
                     r"(?!(?:el|un|todo|la republica|la nacion|panama)\b)[a-z]", texto)
    ):
        return {"ok": False, "mensaje": "Indica una provincia o comarca disponible en los datos del INEC."}, None

    anios = list(dict.fromkeys(int(a) for a in re.findall(r"\b[0-9]{4}\b", texto_fechas)))
    if len(anios) > 2:
        return {"ok": False, "mensaje": "Indica un año o dos extremos para el período."}, None

    try:
        if probabilidad:
            if _OTRA_MEDIDA.search(texto) or any(anio > int(accidentes["anio"].max()) for anio in anios):
                raise ConsultaEstadistica(
                    "Para una proyección, indica el territorio, el período y un umbral de accidentes. "
                    "Por ejemplo, «¿Qué probabilidad hay de superar 80 accidentes en Los Santos el próximo Carnaval?»"
                )
            if (not umbral or len(territorios) > 1 or len(umbral["umbral"]) > 9
                    or re.search(r"(?:^|\s)[−-]\d[\d., ]*\s+accidentes\b", pregunta.casefold())
                    or re.search(r"\b(?:tasas?|por cada)\b", texto)):
                raise ConsultaEstadistica(
                    "Indica un umbral de accidentes anuales y, si quieres, un solo territorio. "
                    "Por ejemplo, «¿En qué porcentaje de años hubo más de 50 000 accidentes?»"
                )
            args = _argumentos_umbral(umbral, pregunta)
            fiestas, meses = _temporadas(texto)
            if len(fiestas + meses) > 1 or (not fiestas and not meses and re.search(r"\b(?:meses?|mensual)\b", texto)):
                raise ConsultaEstadistica("Indica un mes o una sola festividad para comparar períodos equivalentes.")
            if fiestas or meses:
                args["temporada"] = (fiestas or meses)[0]
            if any(re.search(rf"\b{patron}\b", texto) for patron in _CLASES_PLAN.values()):
                raise ConsultaEstadistica("La frecuencia histórica se calcula sobre el total de accidentes. "
                                          "Para una clase específica puedes pedir una proyección anual por provincia.")
            if territorios:
                args["provincia"] = territorios[0]
            if anios:
                args["desde"] = anios[0]
                if len(anios) == 2 or not re.search(r"\b(?:desde|a partir de)\b", texto):
                    args["hasta"] = anios[-1]
            return ejecutar("probabilidad_historica", args)
        seleccion = _seleccion(texto, anios, territorios, contexto)
        if seleccion is not None:
            return ejecutar(*seleccion)
        if anterior["ok"]:
            filas = accidentes[accidentes["anio"].eq(anterior["anio"])]
            if set(filas["provincia"]) != set(accidentes["provincia"]):
                raise ConsultaEstadistica("Faltan territorios para calcular el total nacional de ese año.")
            return anterior, ("consultar_total_nacional", {"anio": anterior["anio"]})
        if len(anios) == 1 and re.search(r"\b(?:provincia|comarca|distrito) (?:de )?\w+", texto) and not territorios:
            return {"ok": False, "mensaje": "Indica una provincia o comarca disponible en los datos del INEC."}, None
        if _PREGUNTA_TOTAL.fullmatch(texto):
            return anterior, None
        if seleccionar_ia and _ESTADISTICA.search(texto):
            anios_contexto = {anio for entrada in contexto for anio in entrada["periodo"]}
            permitidos = set(anios) if anios else anios_contexto
            ambitos = territorios or [
                provincia for entrada in contexto
                for provincia in (entrada["argumentos"].get("provincia"),)
                if provincia is not None
            ]

            def aceptar(nombre, argumentos):
                if nombre == "planificar_prevencion":
                    # El modelo identifica la intención. Solo el texto del usuario aporta los parámetros.
                    plan_local = _seleccion_prevencion(consulta_umbral, pregunta, territorios, contexto, ultimo,
                                                      umbral, texto_fechas, sugerida=True)
                    if not plan_local or plan_local[0] != nombre or _HISTORICO.search(texto):
                        raise ConsultaEstadistica("Indica la temporada y el territorio que quieres planificar.")
                    return ejecutar(*plan_local)
                if nombre == "probabilidad_historica":
                    raise ConsultaEstadistica("La consulta debe indicar una condición y un umbral de accidentes.")
                for k in ("anio", "desde", "hasta"):
                    if k in argumentos and (type(argumentos[k]) is not int or argumentos[k] not in permitidos):
                        raise ConsultaEstadistica("El año no se indicó en la consulta ni en el contexto.")
                if anios and not set(anios).issubset({argumentos.get(k) for k in ("anio", "desde", "hasta")
                                                     if type(argumentos.get(k)) is int}):
                    raise ConsultaEstadistica("La herramienta omitió un año solicitado.")
                if "mes" in argumentos and (
                    type(argumentos["mes"]) is not int or not 1 <= argumentos["mes"] <= len(MESES)
                    or not re.search(rf"\b{MESES[argumentos['mes'] - 1]}\b", texto)
                ):
                    raise ConsultaEstadistica("El mes se debe indicar en la consulta.")
                propuestos = argumentos.get("provincias", [argumentos["provincia"]] if "provincia" in argumentos else [])
                if not isinstance(propuestos, list) or not all(isinstance(p, str) for p in propuestos):
                    raise ConsultaEstadistica("El territorio de la herramienta no es válido.")
                nombres = {normalizar(p) for p in ambitos}
                seleccionados = {normalizar(p).removeprefix("provincia de ").removeprefix("comarca ")
                                 for p in propuestos}
                if not seleccionados <= nombres or territorios and seleccionados != nombres:
                    raise ConsultaEstadistica("El territorio se debe indicar en la consulta o en el contexto.")
                canonicos = nombres_provincias(accidentes)
                argumentos = dict(argumentos)
                if "provincia" in argumentos and len(seleccionados) == 1:
                    argumentos["provincia"] = canonicos[next(iter(seleccionados))]
                return ejecutar(nombre, argumentos)

            respuesta = seleccionar_ia(pregunta, contexto[-2:], aceptar)
            if respuesta:
                return respuesta
    except ConsultaEstadistica as error:
        return {"ok": False, "mensaje": str(error)}, None

    if "todavía no están disponibles" in anterior["mensaje"]:
        return {"ok": False, "mensaje": f"Faltan detalles para resolver esa consulta. {_SUGERENCIA}"}, None
    if _ESTADISTICA.search(texto) and "Por ahora" in anterior["mensaje"]:
        return {"ok": False, "mensaje": f"No pude identificar el análisis solicitado. {_SUGERENCIA}"}, None
    return anterior, None


def actualizar_contexto(contexto, resultado, seleccion):
    if not resultado["ok"] or seleccion is None:
        return list(contexto)
    nombre, argumentos = seleccion
    periodo = [resultado["anio"]] if "anio" in resultado else resultado["datos"]["periodo"]
    entrada = {"nombre": nombre, "argumentos": dict(argumentos), "periodo": periodo}
    if contexto and contexto[-1] == entrada:
        return list(contexto)
    return [*contexto[-1:], entrada]
