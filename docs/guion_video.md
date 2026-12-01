# Guion del video de un minuto (Artemio)

Formato: horizontal, grabado desde Zoom compartiendo pantalla, un minuto. Voz de Artemio. Estructura que pide el plan: el problema, qué hicimos, una demostración corta del dashboard y el valor para quien decide. Lo revisan Marian y Artemio antes de grabar, y se ensaya con cronómetro.

Texto hablado: unas 130 palabras con el bloque de IA (unos 58 segundos a 135 palabras por minuto) o unas 112 sin él (unos 50 segundos). Todas las cifras salen de pandas y del INEC; si el dashboard cambia, se revisan antes de grabar.

## Guion con tiempos

| Tiempo | Qué se ve en pantalla | Qué se dice |
| --- | --- | --- |
| 0:00 a 0:11 | Portada del dashboard (`app.py`) | "En 2025 hubo 53 132 accidentes de tránsito en Panamá y 360 personas murieron. Pero Panamá y Panamá Oeste suman el 73 % solo porque allí vive más gente." |
| 0:11 a 0:20 | Página Provincias, gráfico por conteo | "Somos ByteBricks. Con datos oficiales del INEC, medimos cada provincia por accidentes por cada 100 000 habitantes, no por conteo." |
| 0:20 a 0:38 | Página Tasas: mover el control de año hasta 2025 y bajar al gráfico de ranking | "Aquí elegimos 2025. Panamá tiene 1 880 accidentes por 100 000 habitantes. Y miren el ranking: Herrera pasa del puesto 7 al puesto 4. Con el conteo, ese problema no se veía." |
| 0:38 a 0:46 | Página Estadística: gráfico de estacionalidad por mes | "También vemos que diciembre y octubre son los meses con más accidentes." |
| 0:46 a 0:52 | Informe de IA de una provincia (solo si Artemio ya lo tiene) | "Y una IA explica cada resultado en palabras sencillas, pero solo con cifras que pandas ya calculó." |
| 0:52 a 1:00 | Página Verificación de datos, con la tabla de coincidencia | "Así, quien decide ve dónde y cuándo actuar, con cada dato verificado contra el total del INEC. Somos ByteBricks. Gracias." |

Si la IA no está lista el día de la grabación, se corta la fila de 0:46 a 0:52 y se alarga unos segundos la demostración de las páginas de Tasas y Estadística. No se muestra ni se menciona una función que no exista.

## Texto corrido para leer

"En 2025 hubo 53 132 accidentes de tránsito en Panamá y 360 personas murieron. Pero Panamá y Panamá Oeste suman el 73 % solo porque allí vive más gente. Somos ByteBricks. Con datos oficiales del INEC, medimos cada provincia por accidentes por cada 100 000 habitantes, no por conteo. Aquí elegimos 2025. Panamá tiene 1 880 accidentes por 100 000 habitantes. Y miren el ranking: Herrera pasa del puesto 7 al puesto 4. Con el conteo, ese problema no se veía. También vemos que diciembre y octubre son los meses con más accidentes. Y una IA explica cada resultado en palabras sencillas, pero solo con cifras que pandas ya calculó. Así, quien decide ve dónde y cuándo actuar, con cada dato verificado contra el total del INEC. Somos ByteBricks. Gracias."

## Antes de grabar

- Levantar el dashboard con `streamlit run app.py` y dejar abiertas las pestañas en orden: portada, Provincias, Tasas, Estadística, Verificación de datos.
- Poner el año 2025 en Tasas antes de empezar, para no perder segundos moviendo el control.
- Subir el zoom del navegador al 125 % para que se lea en el video y cerrar notificaciones y otras pestañas.
- Grabar en horizontal, a 1080p, con micrófono cerca y sin ruido de fondo. Hacer una toma de prueba y revisar el sonido.
- Contar el tiempo con cronómetro: si pasa de un minuto, se acorta la demostración, no se acelera la voz.
- Guardar el video con un nombre claro, por ejemplo `video_bytebricks_1min.mp4`, y no subirlo al repositorio si pesa mucho: se comparte por el medio que pida el profe.

## Relación con el guion del pitch

El video es un resumen de lo que el pitch desarrolla en 5 minutos (`docs/guion_pitch.md`). Las cifras son las mismas, así que si una cambia hay que cambiarla en los dos documentos.
