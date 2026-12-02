import altair as alt
import pandas as pd
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

from src import datos
from src.chat import EJEMPLO, actualizar_contexto, resolver_consulta, respuesta_base
from src.comun import cargar, encabezado
from src.herramientas_ia import DatosConsulta
from src.ia import (
    ConsumoSesion, MAX_CARACTERES_PREGUNTA, PresupuestoPregunta, configurar_ia, contiene_credenciales, generar_respuesta,
    seleccionar_herramienta,
)


_MOTORES = {"gemini": "Gemini", "groq": "Groq", "python": "Python"}
_PALETA = ["#1428A0", "#8FA3E8", "#2B455F", "#C5CCD6"]
cargar_tasas = st.cache_data(datos.unir_datos)
cargar_meses = st.cache_data(datos.cargar_accidentes_mes)
cargar_clases = st.cache_data(datos.cargar_accidentes_clase)


def mostrar_datos(resultado):
    desde, hasta = resultado["datos"]["periodo"]
    periodo = str(desde) if desde == hasta else f"{desde}–{hasta}"
    etiqueta = "Historial usado para la proyección" if resultado["tipo"] == "planificar_prevencion" else "Período consultado"
    st.caption(f"{etiqueta} · {periodo}")
    indicadores = resultado["indicadores"]
    if indicadores:
        columnas = st.columns(min(len(indicadores), 3))
        for i, indicador in enumerate(indicadores):
            valor = indicador["valor"]
            if isinstance(valor, (int, float)):
                valor = (f"{valor:,.2f}" if isinstance(valor, float) else f"{valor:,}")
                valor = valor.translate(str.maketrans({",": " ", ".": ","}))
            columnas[i % len(columnas)].metric(
                indicador["nombre"], f"{valor} {indicador['unidad']}".strip() if valor is not None else "Sin dato"
            )
    if resultado["tabla"]:
        tabla = pd.DataFrame(resultado["tabla"])
        st.dataframe(tabla, hide_index=True)
        grafico = resultado["grafico"]
        if grafico:
            base = alt.Chart(tabla, title=grafico["titulo"])
            serie = grafico["tipo"] == "linea"
            marca = base.mark_line(point=True, color=_PALETA[0]) if serie else base.mark_bar(color=_PALETA[0])
            eje_x = alt.X(f"{grafico['x']}:O", sort="-y" if grafico["x"] == "Territorio" else "ascending")
            ejes = {"x": eje_x, "y": alt.Y(f"{grafico['y']}:Q", scale=alt.Scale(zero=True)), "tooltip": list(tabla.columns)}
            if grafico["color"]:
                ejes["color"] = alt.Color(f"{grafico['color']}:N", scale=alt.Scale(range=_PALETA))
            st.altair_chart(marca.encode(**ejes), width="stretch")
    for aviso in resultado["advertencias"]:
        st.warning(aviso)


def mostrar_respuesta(mensaje):
    proveedor = mensaje.get("proveedor")
    if proveedor is None:
        st.markdown(mensaje["content"])
        return

    st.markdown(f"**Resultado estadístico**\n\n{mensaje['content']}")
    resultado = mensaje.get("resultado")
    if resultado and "datos" in resultado:
        mostrar_datos(resultado)
    if mensaje["ia_utilizada"]:
        st.markdown(f"**Interpretación**\n\n{mensaje['interpretacion']}")
    elif not resultado or resultado["tipo"] != "planificar_prevencion":
        st.info("La interpretación automática no está disponible. Se muestran los resultados verificados.")

    motor = _MOTORES[proveedor]
    modelo = mensaje["modelo"]
    st.caption(f"Motor de respuesta · {motor} ({modelo})" if modelo else f"Motor de respuesta · {motor}")
    enrutamiento = resultado.get("enrutamiento") if resultado else None
    if enrutamiento:
        st.caption(f"Selección de herramienta · {_MOTORES[enrutamiento['proveedor']]} ({enrutamiento['modelo']})")


def leer_configuracion():
    try:
        return configurar_ia(st.secrets)
    except StreamlitSecretNotFoundError:
        return configurar_ia()


def preparar_mensaje(pregunta, configuracion=None):
    mensaje = {"role": "assistant"}
    if len(pregunta) > MAX_CARACTERES_PREGUNTA:
        mensaje["content"] = f"Escribe una pregunta de hasta {MAX_CARACTERES_PREGUNTA} caracteres."
        return mensaje

    if configuracion is None:
        configuracion = leer_configuracion()
    sesion_ia = st.session_state.setdefault("consumo_ia", ConsumoSesion())
    presupuesto = PresupuestoPregunta(configuracion.max_llamadas)
    contexto = st.session_state.get("contexto_chat", [])

    def seleccionar(consulta, resumen, aceptar):
        return seleccionar_herramienta(consulta, resumen, aceptar, configuracion, sesion_ia, presupuesto)

    with st.spinner("Consultando los datos del INEC…"):
        try:
            accidentes, totales_inec = cargar()
            fuentes = DatosConsulta(accidentes, cargar_tasas, cargar_meses, cargar_clases, totales_inec)
            resultado, seleccion = resolver_consulta(pregunta, fuentes, contexto, seleccionar,
                                                    st.session_state.get("plan_pendiente"))
        except (OSError, ValueError):
            mensaje["content"] = "No se pudieron cargar los datos del INEC. Intenta de nuevo."
            return mensaje

    if resultado.get("plan_pendiente"):
        st.session_state.plan_pendiente = resultado["plan_pendiente"]
    else:
        st.session_state.pop("plan_pendiente", None)
    if not resultado["ok"]:
        mensaje["content"] = respuesta_base(resultado)
        return mensaje

    with st.spinner("Preparando la interpretación…"):
        respuesta = generar_respuesta(resultado, configuracion, sesion_ia, presupuesto)
    st.session_state.contexto_chat = actualizar_contexto(contexto, resultado, seleccion)
    return {
        **mensaje,
        "content": respuesta["respuesta"],
        "interpretacion": respuesta["interpretacion"],
        "proveedor": respuesta["proveedor"],
        "modelo": respuesta["modelo"],
        "ia_utilizada": respuesta["ia_utilizada"],
        "resultado": resultado,
    }


st.set_page_config(page_title="ByteBricks | Chat IA", layout="wide")
encabezado(
    "07 / Chat IA",
    "Asistente de ByteBricks",
    "Consulta los datos del INEC y planifica la prevención de accidentes por provincia y temporada.",
)

historial = st.session_state.setdefault("historial_chat", [])
if st.sidebar.button("Nueva conversación", key="nueva_conversacion_chat"):
    historial.clear()
    st.session_state.pop("contexto_chat", None)
    st.session_state.pop("plan_pendiente", None)

with st.sidebar.expander("Preguntas de ejemplo"):
    st.markdown("**Contexto general**")
    st.markdown(
        "- ¿Qué es ByteBricks?\n"
        "- ¿De dónde salen los datos?\n"
        "- ¿Qué significa la tasa por 100 000 habitantes?\n"
        "- ¿Qué significa la probabilidad histórica?"
    )
    st.markdown("**Explorar los datos**")
    st.markdown(
        "- ¿Cuántos accidentes hubo en Colón en 2025?\n"
        "- ¿Cuánto aumentaron los accidentes entre 2024 y 2025?\n"
        "- ¿Qué provincia tuvo más accidentes en 2025?\n"
        "- Compara Panamá y Panamá Oeste en 2025.\n"
        "- Muéstrame la evolución de accidentes desde 2016.\n"
        "- ¿Cuál es la tasa por cada 100 000 habitantes en Panamá Oeste?\n"
        "- ¿En qué porcentaje de años hubo más de 50 000 accidentes?"
    )
    st.markdown("**Planificar la prevención**")
    st.markdown(
        "- ¿Cómo podemos reducir los accidentes en Chiriquí este fin de año?\n"
        "- ¿Qué probabilidad hay de superar 80 accidentes en Los Santos el próximo Carnaval?\n"
        "- ¿Qué medidas recomiendas para Semana Santa en Panamá Oeste?\n"
        "- ¿Cuántos accidentes se esperan en Colón en noviembre del próximo año?"
    )

for mensaje in historial:
    with st.chat_message(mensaje["role"]):
        if mensaje["role"] == "user":
            st.text(mensaje["content"])
        else:
            mostrar_respuesta(mensaje)

pregunta = st.chat_input(EJEMPLO, key="pregunta_chat", max_chars=MAX_CARACTERES_PREGUNTA)
if pregunta is not None:
    configuracion = leer_configuracion()
    sensible = contiene_credenciales(pregunta, configuracion)
    texto_usuario = "Texto protegido" if sensible else pregunta
    with st.chat_message("user"):
        st.text(texto_usuario)

    with st.chat_message("assistant"):
        if sensible:
            mensaje = {"role": "assistant", "content": "Escribe tu consulta estadística sin incluir claves privadas."}
        else:
            mensaje = preparar_mensaje(pregunta, configuracion)
        mostrar_respuesta(mensaje)

    historial.extend([
        {"role": "user", "content": texto_usuario},
        mensaje,
    ])
