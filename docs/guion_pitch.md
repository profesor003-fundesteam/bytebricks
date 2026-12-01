# Guion del pitch de ventas: Accidentes de Tránsito en Panamá 2016-2025

Duración: 5 minutos, dos oradores. Unas 560 palabras habladas (4 minutos y 15 segundos a 130 palabras por minuto) más 30 segundos del video de la demo y las pausas entre diapositivas. La presentación es la guía: cada bloque dice qué diapositiva está en pantalla. Todo lo que viene del dashboard se muestra con capturas o un video corto dentro de la presentación, así que no depende del internet. Si el internet funciona, la demo en vivo es un extra, nunca el plan principal.

Oradores: Orador 1 (Marian) y Orador 2 (por definir). El reparto de la rúbrica de gestión se explica en la diapositiva 9, aunque hablen solo dos.

## Mapa de diapositivas y rúbrica

| Diap. | Contenido | Orador | Tiempo | Criterio de la rúbrica |
| --- | --- | --- | --- | --- |
| 1 | Portada: nombre del proyecto y equipo | 1 | 0:15 | Presentación |
| 2 | Planteamiento: el problema con cifras del INEC | 1 | 0:40 | Idea (interés público) |
| 3 | Propuesta de valor: tasas en vez de conteos y lo que nos diferencia | 1 | 0:40 | Idea (novedad, diferenciación, demanda real) |
| 4 | Objetivos | 1 | 0:25 | Presentación |
| 5 | Herramientas y métodos: clase e investigación propia | 1 | 0:30 | Aplicación (30 puntos) |
| 6 | Resultado 1: tasas y ranking, con capturas o video de 30 s del dashboard | 2 | 0:50 | Resultados (visualización) |
| 7 | Resultado 2: meses, tipo de accidente y lluvia | 2 | 0:35 | Resultados (practicidad) |
| 8 | Madurez: datos verificados, pruebas y límites | 2 | 0:30 | Resultados (madurez y flujo de datos), Idea (sostenible) |
| 9 | Equipo y gestión: roles, hitos y trabajo en repositorio | 2 | 0:25 | Gestión de proyectos |
| 10 | Cierre y llamado a la acción | 2 | 0:20 | Presentación |

Total: 4:50, con 10 segundos de margen.

## Texto

### Orador 1 (2:30)

**Diapositiva 1 (0:15).** "Buenos días. Somos ByteBricks y les presentamos Accidentes de Tránsito en Panamá 2016-2025: un dashboard que cambia la forma de medir dónde y cuándo ocurren los accidentes."

**Diapositiva 2, planteamiento (0:40).** "En 2025 hubo 53 132 accidentes de tránsito en Panamá. Son 8,7 % más que en 2024 y 32 % más que en 2021. Dejaron 17 405 heridos y 360 personas murieron. Pero hay un problema al leer estos números: Panamá y Panamá Oeste suman el 73 % de los accidentes solo porque allí vive más gente. Con el conteo, las provincias pequeñas parecen no tener problema, y quien decide no sabe dónde pesa más para su población."

**Diapositiva 3, propuesta de valor (0:40).** "Nuestra propuesta es medir con tasas: accidentes por cada 100 000 habitantes. Y el ranking cambia. Herrera pasa del puesto 7 por conteo al puesto 4 por tasa. Hay herramientas que muestran conteos; nosotros comparamos en igualdad de condiciones, incluimos las comarcas y decimos con honestidad cuándo una cifra es demasiado pequeña para concluir. Esto le sirve al INEC, a la Policía Nacional y a Tránsito para priorizar dónde actuar."

**Diapositiva 4, objetivos (0:25).** "Nos propusimos cuatro cosas: comparar provincias con tasas, mostrar cuándo ocurren los accidentes y de qué tipo son, ponerlo en un dashboard que cualquiera use sin programar, y explicarlo en español sencillo con IA que no inventa cifras."

**Diapositiva 5, herramientas (0:30).** "Con lo que aprendimos en clase, Python y pandas calculan todos los números y matplotlib los grafica. Por investigación propia sumamos Streamlit para el dashboard, scipy para la prueba estadística, datos satelitales de NASA POWER para la lluvia y una API de IA que solo redacta lo que pandas ya calculó. Eso es supervisión humana: las personas interpretan."

### Orador 2 (2:30)

**Diapositiva 6, resultado 1 (0:50).** "Este es el resultado. Aquí vemos el dashboard, en este video de 30 segundos, para no depender del internet. Elegimos año y provincia, y vemos la tendencia. En 2025 Panamá tiene 1 880 accidentes por 100 000 habitantes y Panamá Oeste 1 077. Chiriquí y Herrera están casi empatadas en 929 y 927. Una provincia pequeña como Herrera, que por conteo es la séptima, aquí queda cuarta."

**Diapositiva 7, resultado 2 (0:35).** "También respondimos cuándo y cómo. Diciembre y octubre son los meses con más accidentes; enero y febrero, los de menos. Dejamos fuera 2020 porque la pandemia distorsiona el patrón. En todas las provincias dominan las colisiones, pero Darién tiene 13,6 % de vuelcos y Panamá menos del 1 %. La lluvia, en cambio, no muestra una relación clara. Y lo decimos: eso también es un resultado."

**Diapositiva 8, madurez (0:30).** "Es una propuesta madura. La suma de las provincias coincide con el total oficial del INEC en los 10 años. Tenemos 68 pruebas automáticas que corren en cada cambio, y cada dato tiene su fuente y su fecha. Y advertimos los límites: la lluvia es una estimación satelital y la tasa por vehículo se distorsiona por el registro de placas. Si el INEC publica 2026, el proyecto se actualiza regenerando los datos con los comandos del README."

**Diapositiva 9, equipo y gestión (0:25).** "Somos cuatro personas con roles claros: estadística y documentación, datos y tasas, dashboard y diseño, e inteligencia artificial. Trabajamos con ramas y revisiones en GitHub, y cumplimos los hitos del calendario."

**Diapositiva 10, cierre (0:20).** "Con este proyecto, cada provincia se mide con la misma vara, y quien decide ve dónde y cuándo actuar. El código, los datos y las fuentes están en nuestro repositorio. Les invitamos a probar el dashboard y a que nos hagan sus preguntas. Gracias."

## Si falla algo

- Sin internet: no cambia nada, todo está dentro de la presentación (capturas y video).
- Si el video no reproduce: pasar a las capturas de la misma diapositiva y narrar igual.
- Si se acaba el tiempo: saltar la diapositiva 4 (los objetivos se dijeron en la 3) y ahorrar 25 segundos.

## Material de respaldo que hay que preparar

- Capturas del dashboard en `figures/`: tendencia nacional, ranking por tasa, estacionalidad, tipo de accidente y verificación de datos.
- Un video de 30 segundos de la página de tasas, insertado en la diapositiva 6. Pesa poco si se graba a 720p.
- Una captura de la lista de pruebas pasando (68 en verde) para la diapositiva 8.

## Preguntas probables

- ¿Por qué tasa por habitante y no por vehículo? El registro de placas indica dónde se matricula un carro, no dónde circula: en 2024 Darién sale con 2 044 accidentes por 1 000 vehículos y Panamá con 39. La mostramos solo como comparación.
- ¿Por qué quedó fuera 2020? La pandemia lo distorsiona: el índice de enero pasa de 0,959 a 0,891 sin ese año.
- ¿La lluvia causa accidentes? No lo sabemos: la correlación media es 0,08 y el signo cambia entre provincias. Es exploratorio.
- ¿Los datos son confiables? La suma de provincias coincide con el total del INEC en los 10 años y las pruebas lo comprueban.
- ¿Por qué las comarcas tienen tasas tan bajas? Puede ser menos tráfico o menos registro; con las cifras que hay no concluimos nada.
- ¿La IA calcula? No. Pandas calcula y la IA solo redacta. Una persona interpreta.
