# Asistente estadístico de ByteBricks

## Flujo de consulta

~~~mermaid
flowchart TD
    A[Pregunta en Chat IA] --> B{Validación y contexto de sesión}
    B -->|Inválida o ambigua| C[Mensaje de aclaración]
    B -->|Consulta reconocida| D[Procesador local]
    B -->|Intención estadística sin resolver| E[Gemini o Groq selecciona una herramienta]
    E -->|Sin selección válida| C
    E -->|Herramienta y argumentos válidos| F[Catálogo autorizado de Python]
    D --> F
    F --> G[Resultado, fuente y límites calculados]
    G --> H[Interpretación opcional validada]
    G --> I[Indicadores, tabla y gráfico en Streamlit]
    H --> I
~~~

`src/chat.py` reconoce consultas conocidas y resuelve referencias recientes. `src/ia.py` adapta los SDK oficiales de Gemini y Groq, con el proveedor alternativo si falla el principal. `src/herramientas_ia.py` valida argumentos y ejecuta los análisis con pandas y los módulos estadísticos existentes. `pages/7_Chat_IA.py` presenta los resultados, indicadores, tablas, gráficos y advertencias. Los resultados nacionales de un solo año conservan el contrato de las fases anteriores.

## Catálogo autorizado

| Herramienta | Parámetros y resultado | Ejemplo |
|---|---|---|
| probabilidad_historica | Umbral, condición, período, temporada y territorio opcionales. Divide los años que cumplen entre los años observados. | ¿En qué porcentaje de años hubo más de 50 000 accidentes? |
| planificar_prevencion | Territorio, temporada, año objetivo y umbral opcionales. Estima el conteo, su intervalo y la probabilidad de cumplir la condición. Sugiere medidas y muestra los años usados. | ¿Qué probabilidad hay de superar 80 accidentes en Los Santos el próximo Carnaval? |
| `consultar_total_nacional` | Año. Total nacional de accidentes. | ¿Cuántos accidentes hubo en 2025? |
| `consultar_accidentes_provincia` | Provincia o comarca y año. Conteo de ese territorio. | ¿Cuántos accidentes hubo en Colón en 2025? |
| `serie_accidentes` | Extremos del período, territorio opcional y modo. Serie, acumulado o promedio anual. | Muéstrame la evolución de accidentes desde 2016. |
| `comparar_anios` | Año inicial, año final y territorio opcional. Variaciones absoluta y porcentual. | ¿Cuánto aumentaron los accidentes entre 2024 y 2025? |
| `ranking_provincial` | Año, territorios opcionales y modo. Ranking, comparación, máximo o mínimo con sus empates. | Compara Panamá y Panamá Oeste en 2025. |
| `consultar_tasas` | Denominador, año o intervalo y territorios opcionales. Valores, series, ranking y extremos. | ¿Cuál es la tasa por cada 100 000 habitantes en Panamá Oeste? |
| `estadistica_descriptiva` | Período y territorio opcional. Media, mediana, desviación estándar muestral, mínimos y máximos anuales. | Dame la mediana de los accidentes de Colón. |
| `distribucion_accidentes` | Año, dimensión mensual o por clase y territorio opcional. Puede filtrar un mes. | ¿Cuál fue la distribución de accidentes por clase en 2025? |

## Contexto y cobertura

La sesión recuerda las dos operaciones exitosas más recientes y sus parámetros estadísticos. «¿Y en 2024?» cambia el año de la operación activa. «¿Cuánto aumentaron?» puede comparar dos conteos del mismo territorio. Las comparaciones temporales se expresan del año inicial al final. **Nueva conversación** borra el historial y el contexto estadístico. Las cuotas y la caché de interpretaciones permanecen durante la sesión.

- Accidentes y población cubren **2016–2025**. Las tasas poblacionales se expresan por cada **100 000 habitantes**. Desde 2024 se usan proyecciones del INEC.
- Las tasas vehiculares cubren **2016–2024** y se expresan por cada **1 000 vehículos registrados**. El agregado vehicular usa solo los conteos de las provincias con registro. La matrícula indica el lugar de registro del vehículo.
- Los rankings de provincias excluyen las comarcas por omisión. Se pueden incluir explícitamente. Los conteos nacionales incluyen las comarcas.
- Los desgloses mensuales y por clase tienen cobertura variable según el año y el territorio. Se informa cuando su suma difiere del total anual.
- Una variación porcentual requiere un conteo inicial mayor que cero. Un denominador faltante o igual a cero genera un aviso. Una desviación estándar muestral requiere al menos dos observaciones. Las tendencias son descriptivas.
- La frecuencia histórica indica cuántos años cumplieron la condición. La proyección de prevención calcula la probabilidad para un período futuro y permite contrastarla con esa frecuencia.

### Proyecciones y prevención vial

Indica una provincia o comarca, el país o «la provincia de Panamá». Puedes preguntar por un mes, el año completo, fin de año, Navidad, Año Nuevo, Fiestas Patrias, Carnaval o Semana Santa. Sin año explícito se usa la edición actual o siguiente en la hora de Panamá y posterior al último registro. «¿Y en Chiriquí?» cambia el territorio del plan anterior. Si el chat necesita la provincia o el mes, puedes responder solo con ese dato. «Con datos de 2018 a 2025» acota el historial. Para un objetivo ya observado, una simulación retrospectiva solo usa los años anteriores.

Los cuadros del INEC cuentan meses completos. Para Carnaval se usa el mes del martes de Carnaval de cada año y para Semana Santa el del Viernes Santo. Así se comparan las ediciones aunque cambien de mes. Fin de año usa diciembre, Año Nuevo usa enero y Fiestas Patrias usa noviembre. Las columnas mensuales se contrastan con los totales anuales de cada territorio. Una columna ausente solo puede aportar cero cuando el total anual oficial también es cero. Se conservan los años atípicos, incluido 2020, si pertenecen al período elegido. [Calendario de la Embajada de Panamá](https://embajadadepanamaenespana.gob.pa/fechas-importantes/)

El modelo supone que los conteos de períodos equivalentes mantienen una distribución parecida. En Python se ajusta una distribución predictiva t sobre el logaritmo de uno más el conteo. Usa la media de esos logaritmos, su desviación estándar muestral multiplicada por √(1 + 1/n) y n − 1 grados de libertad. La mediana y los percentiles 10 y 90 se transforman otra vez a conteos enteros no negativos. La probabilidad se calcula con el mismo modelo, en los límites entre conteos enteros. Si se omite el umbral, se estima la probabilidad de superar el último conteo comparable. Se necesitan cuatro períodos completos, variación y al menos tres observaciones positivas. Con registros más escasos, se presentan los conteos disponibles. [Intervalo predictivo para una observación futura, NIST](https://www.itl.nist.gov/div898/software/dataplot/refman1/auxillar/predlimi.htm)

La comprobación temporal repite la estimación para cada año histórico con datos de entrenamiento anteriores, respetando la misma distancia en años que la proyección solicitada. La respuesta muestra cuántos intervalos incluyeron el conteo real y el error absoluto medio. El nivel del 80 % depende de los supuestos del modelo. Los cambios de movilidad, de infraestructura y de registro pueden alterar los resultados.

Las medidas se apoyan en las clases de accidentes del último año con desglose completo del territorio y en orientaciones de seguridad vial. También puedes centrar la consulta en atropellos, colisiones o vuelcos. Los conteos por clase permiten una proyección anual. En una fiesta, el chat usa el perfil anual para sugerir medidas y explica que falta el cruce entre mes y clase. Para ubicar los puntos de intervención o medir el efecto durante el festejo hacen falta partes diarios y aforos locales. [Orientaciones de la OMS](https://www.who.int/es/news-room/fact-sheets/detail/road-traffic-injuries) · [Campaña panameña de Carnaval de la ATTT](https://transito.gob.pa/2026/02/13/en-estos-carnavales-toma-buenas-decisiones-attt-impulsa-conciencia-vial/)

## Proveedores y seguridad

Copia `.streamlit/secrets.example.toml` a `.streamlit/secrets.toml` y configura claves de proyectos gratuitos. `IA_PROVEEDOR` admite `gemini` y `groq`. La plantilla propone `gemini-3.5-flash-lite` y `openai/gpt-oss-120b`. `IA_HABILITADA = false` activa el procesamiento local. Para instrucciones de instalación y Streamlit Community Cloud consulta el [README](../README.md). Para las capacidades de herramientas consulta [Gemini](https://ai.google.dev/gemini-api/docs/function-calling) y [Groq](https://console.groq.com/docs/tool-use).

La selección externa recibe únicamente la pregunta acotada y el contexto estadístico reciente. Si la pregunta contiene una clave configurada o un formato de clave reconocido, se protege el texto antes de mostrarlo o guardarlo. La interpretación recibe agregados, indicadores y unidades calculados. Los SDK devuelven una propuesta de llamada. Python verifica el nombre, el esquema y el ámbito de sus argumentos. Se acepta como máximo una herramienta de solo lectura por pregunta. El modelo elige frases de interpretación validadas. La aplicación genera las tablas, los gráficos y los resultados numéricos con Python.

El presupuesto de llamadas es común a la selección y a la interpretación. Los errores HTTP 429, 503 y 504 activan una pausa para el proveedor afectado. El otro proveedor puede responder si dispone de cuota. Cuando el análisis local no reconoce una consulta y la selección externa falla, el chat ofrece ejemplos de sintaxis compatible. Los registros técnicos guardan el proveedor y el código HTTP disponible. Las credenciales se mantienen en el entorno o en `st.secrets`.

## Pruebas

Ejecuta `python -m pytest -v` desde la raíz usando el entorno virtual del proyecto. La suite verifica las cifras contra los datos reales y las funciones del dashboard.
