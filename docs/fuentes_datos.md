# Registro de fuentes de datos

Una entrada por dataset, con su estado. Verificación hecha entre el 23 y el 26 de noviembre de 2026: los archivos del INEC se descargaron y se leyeron. Estados: confirmado, parcial o no confirmado. La fecha de descarga definitiva y la licencia se completan cuando el archivo entre a `data/raw/` o `data/external/`.

## 1. Accidentes por provincia y año, 2016-2025 (confirmado, ya en el proyecto)

- Archivo: `data/raw/accidentes_provincia_anio.csv` (formato largo: anio, provincia, accidentes).
- Fuente: INEC / Contraloría General, con datos del Departamento de Operaciones del Tránsito de la Policía Nacional. Cuadro 1.
- Enlace: https://www.inec.gob.pa/archivos/P070554752026081013111101.xlsx.pdf
- Transcripción: manual desde el PDF. Un guion (-) del INEC se registró como 0.
- Verificación: la suma de provincias coincide con el total nacional del INEC en los 10 años (`data/raw/totales_inec_por_anio.csv`).
- Licencia: completar.

## 2. Población por provincia y comarca, 2016-2025 (confirmado)

- Archivo: `data/external/poblacion_provincia_anio.csv` (anio, provincia, poblacion, origen). 13 unidades por 10 años, 130 filas. Se reproduce con `python -m src.poblacion`.
- Fuente: INEC / Contraloría General, "Revisión de las estimaciones y proyecciones de la población a nivel nacional y por provincia basadas en el Censo de Población 2023". Cuadro 3, población total por provincia y comarca indígena al 1 de julio, 2000 a 2050. Hoja `RESUMEN`, primer bloque (total).
- Página: https://www.inec.gob.pa/publicaciones/Default3.aspx?ID_PUBLICACION=1374&ID_CATEGORIA=3&ID_SUBCATEGORIA=80
- Excel usado: https://www.inec.gob.pa/archivos/P053342420260123165122Cuadro%203.xlsx
- PDF de control: https://www.inec.gob.pa/archivos/P053342420260123165122Cuadro%203.pdf
- Fecha de descarga: 29 de noviembre de 2026. Copias en `data/raw/inec_poblacion/`.
- SHA-256 del Excel: ddd5dca12e667849c8f10defca5581c5c6fe6f24f745ba1752186bbfc1f97122
- SHA-256 del PDF: a3c31cb6f7f2594c77a6097c794ff9a84e41c2e11b11e5eb2a7a39c35b422504
- Licencia: no revisada.
- Serie elegida: esta revisión es la única serie. Cubre las 13 unidades en los 10 años, así que no se interpola ni se mezcla con el censo ni con proyecciones anteriores.
- Tipo de cifra: según la nota del cuadro, 2000 a 2023 son estimaciones y 2024 a 2050 son proyecciones. En el CSV todas las filas llevan origen "dato" (publicado por el INEC, sin interpolar por el equipo); eso no significa que sean conteos de población.
- Nombres: el cuadro dice "Kuna Yala" y en el proyecto se usa "Guna Yala". Se quitan las tildes.
- Verificación, hecha el 29 de noviembre de 2026: en los 10 años las 13 unidades suman el total del cuadro, y el total es igual a hombres más mujeres. Las 30 filas de 2016-2025 (total, hombres y mujeres; 420 cifras) aparecen iguales en el PDF. Excel y PDF son del mismo emisor: esto detecta errores de lectura, no es una segunda fuente. Los pares año-provincia son los mismos de la base de accidentes. Pruebas en `tests/test_poblacion.py`.
- Comparación con lo anotado antes: las cifras de 2024 coinciden con las que el equipo había visto (total 4 548 681, Bocas del Toro 186 740, Chiriquí 528 998) y las tasas de la prueba de 2024 se reproducen. Las de la proyección anterior de 2023 no coinciden (Bocas del Toro: 194 971 antes, 183 429 en esta revisión) y ya no se usan.
- Panamá Oeste aparece separada en toda la serie, así que no hay que repartir la población de Panamá.

## 3. Automóviles en circulación por provincia, 2016-2024 (confirmado, con sesgo conocido)

- Archivo: `data/external/vehiculos_provincia_anio.csv` (anio, provincia, vehiculos). 10 provincias por 9 años, 90 filas. Se reproduce con `python -m src.vehiculos`.
- Fuente: INEC / Contraloría General, publicación anual "Transporte", Cuadro 2 (automóviles en circulación por clase de placa, según provincia) y Cuadro 4 (por provincia, según tipo).
- Lista de publicaciones: https://www.inec.gob.pa/publicaciones/Default2.aspx?ID_CATEGORIA=4&ID_SUBCATEGORIA=22
- Fecha de descarga: 29 de noviembre de 2026. Copias en `data/raw/inec_vehiculos/` (18 archivos `.xls`).
- Licencia: no revisada.

| Año | Cuadro de placas | Cuadro de tipos |
|---|---|---|
| 2016 | [Cuadro 2](https://www.inec.gob.pa/archivos/P8511cuadro%202.xls) | [Cuadro 4](https://www.inec.gob.pa/archivos/P8511cuadro%204.xls) |
| 2017 | [Cuadro 2](https://www.inec.gob.pa/archivos/P9081Cuadro%202.xls) | [Cuadro 4](https://www.inec.gob.pa/archivos/P9081Cuadro%204.xls) |
| 2018 | [Cuadro 2](https://www.inec.gob.pa/archivos/P053342420200113125949Cuadro%202.xls) | [Cuadro 4](https://www.inec.gob.pa/archivos/P0705547520200113130041Cuadro%204.xls) |
| 2019 | [Cuadro 2](https://www.inec.gob.pa/archivos/P0705547520201116113522Cuadro%202.xls) | [Cuadro 4](https://www.inec.gob.pa/archivos/P0579518620201116090825Cuadro%204.xls) |
| 2020 | [Cuadro 2](https://www.inec.gob.pa/archivos/P0289562520211203112259Cuadro%202.xls) | [Cuadro 4](https://www.inec.gob.pa/archivos/P0705547520211203112617Cuadro%204.xls) |
| 2021 | [Cuadro 2](https://www.inec.gob.pa/archivos/P0579518620230314150209Cuadro%202.xls) | [Cuadro 4](https://www.inec.gob.pa/archivos/P0289562520230314150305Cuadro%204.xls) |
| 2022 | [Cuadro 2](https://www.inec.gob.pa/archivos/P053342420240228102451Cuadro%202.xls) | [Cuadro 4](https://www.inec.gob.pa/archivos/P0705547520240228102841Cuadro%204.xls) |
| 2023 | [Cuadro 2](https://www.inec.gob.pa/archivos/P0705547520241203161056Cuadro%202.xls) | [Cuadro 4](https://www.inec.gob.pa/archivos/P0705547520241203162128Cuadro%204.xls) |
| 2024 | [Cuadro 2](https://www.inec.gob.pa/archivos/P053342420251209131053Cuadro%202.xls) | [Cuadro 4](https://www.inec.gob.pa/archivos/P0705547520251209131233Cuadro%204.xls) |

- Cifra usada: el total por provincia de la publicación de cada año. Desde 2016 hasta 2018 el Cuadro 2 trae dos años y se toma el propio.
- Cifras preliminares: los cuadros por año están marcados "(P)".
- 2025: en la lista de publicaciones consultada el 29 de noviembre de 2026 la más reciente era la de 2024. No se estimó.
- Comarcas: la fuente no las incluye; no se rellenan.
- Verificación, hecha el 29 de noviembre de 2026: el Cuadro 2 y el Cuadro 4 dan el mismo total en las 90 combinaciones de provincia y año; las provincias suman el total de cada cuadro; la columna de 2016 de la publicación 2017 y la de 2017 de la publicación 2018 coinciden con las publicaciones anteriores. Los dos cuadros son del INEC: esto detecta errores de lectura, no es una segunda fuente. Pruebas en `tests/test_vehiculos.py`.
- Cómo se mide: registros de venta de placas en las tesorerías municipales. Excluye los automóviles con placa oficial.
- Cambios anuales de 25 % o más, sin explicación en lo que se revisó (no se corrigieron; de los cuadros solo se leyeron las tablas y sus notas): Coclé 2018 (+46,7 %), Darién 2020 (-35,5 %) y Herrera 2024 (-25,3 %).
- La columna "por cada 1 000 habitantes" del Cuadro 2 no se usa: en 2024 implica una población distinta de la serie de la sección 2.
- Sesgo: en 2024 Panamá Oeste aparece con 43 379 vehículos contra 712 556 de Panamá, y Darién con 91. Probablemente muchos vehículos se registran en otra provincia (hipótesis, no comprobada). Por eso la tasa por vehículo sale distorsionada: Darién 2 044 accidentes por 1 000 vehículos, Panamá Oeste 183 y Panamá 39.
- Decisión: la tasa por habitante es la principal; la tasa por vehículo se muestra solo como comparación con esta advertencia, o se descarta.

## 4. Lluvia (confirmado, con límites)

- Archivo: `data/external/lluvia_mes_provincia.csv` (anio, mes, provincia, lluvia_mm). 10 provincias por 120 meses, 2016 a 2025. No incluye comarcas por su tamaño.
- Fuente: NASA POWER, API mensual, variable PRECTOTCORR (precipitación corregida, reanálisis MERRA-2). Entrega milímetros por día y aquí se multiplican por los días del mes. https://power.larc.nasa.gov/
- Método: promedio simple de 2 o 3 puntos por provincia (cabeceras de distrito, coordenadas aproximadas en `src/lluvia.py`). Se reproduce con `python -m src.lluvia`; los datos crudos quedan en `data/raw/lluvia_nasa_power/`.
- Verificación, hecha el 26 de noviembre de 2026: se comparó con 8 estaciones del INEC de 2014 (Cuadro 121-02, https://www.inec.gob.pa/archivos/P7391121-02.pdf) usando coordenadas aproximadas. La correlación mensual con la estación va de 0,56 a 0,95 (mediana 0,73; Santiago 0,95, David 0,83, Cerro Punta 0,56). Los totales anuales no cuadran: NASA queda por debajo en Bocas del Toro (2 462 mm contra 3 532), Changuinola, David y Santiago, y por encima en Tocumen y Cerro Punta.
- Conclusión: sirve para la forma de la temporada seca y lluviosa (promedio nacional: enero 49 mm, abril 173, mayo 305, octubre 350, diciembre 132), no para milímetros exactos. Cualquier correlación con accidentes es exploratoria y debe decirlo.
- Descartado: ERA5 (Open-Meteo) se probó como control y correlacionó peor en 6 de las 8 estaciones (0,43 a 0,82), así que no se usa.
- Límites: la celda de NASA mide unos 50 km, así que Herrera y Los Santos comparten celdas y los puntos de una provincia pueden caer en la misma celda. No es lluvia de estación. Los puntos son aproximados.
- Alternativa que no se usó: datos de estaciones del IMHPA (antes ETESA), que se piden por solicitud formal (contacto público: info@imhpa.gob.pa) y no llegan a tiempo para el 5 de diciembre.

## 5. Accidentes por mes, clase y víctimas (confirmado, 2016-2025)

- Archivos: `data/external/accidentes_mes_provincia.csv` (anio, mes, provincia, valor, medida) y `data/external/accidentes_clase_provincia.csv` (anio, provincia, clase, accidentes). Se regeneran con `python -m src.extraccion_inec`, que necesita `pdftotext` (paquete `poppler-utils`).
- Fuente: INEC, publicación anual "Accidentes de Tránsito", con datos del Departamento de Operaciones del Tránsito de la Policía Nacional. Lista de años: https://www.inec.gob.pa/publicaciones/Default2.aspx?ID_CATEGORIA=5&ID_SUBCATEGORIA=40. Los nombres de los 20 PDF usados están en `src/extraccion_inec.py`.
- Mes por provincia: Cuadro 13 (2016 a 2023) y Cuadro 15 (2024 y 2025). Existe para los 10 años. `medida` toma tres valores: accidentes, heridos y muertos. El guion del INEC se registró como 0.
- Clase por provincia: Cuadro 3 (accidentes por clase, provincia, comarca, distrito y vía). Existe para los 10 años. Solo se toman las filas de provincia y comarca.
- Verificación, hecha el 26 de noviembre de 2026: los accidentes por provincia y año de los dos CSV coinciden con `data/raw/accidentes_provincia_anio.csv` en los 10 años (0 diferencias). En cada fila las provincias suman el total, y los 12 meses suman la fila anual de cada medida. Los heridos y muertos de 2023 (14 246 y 362) y de 2025 (17 405 y 360) coinciden con el INEC. Todo está en `tests/test_extraccion_inec.py`.
- Clases: para comparar los 10 años se usan cuatro, Colision, Atropello, Vuelco y Otras. Hasta 2018 el INEC no separaba la colisión con objeto fijo; desde 2019 sí, pero aquí va dentro de Colision para que las series sean comparables. Otras reúne caída de persona o cosa del vehículo, colisión y vuelco, colisión y atropello, y atropello con fuga, colisión o vuelco. Desde 2024 el INEC publica diez clases y se agrupan igual.
- Comarcas: las tablas mensuales solo traen la columna de Guna Yala desde 2019 y la de Emberá solo en 2020. Donde no hay columna no hay filas, y el total anual de la base para esa comarca es 0, así que no falta nada.
- Vacío de la fuente: el Cuadro 3 de 2020 no trae Los Santos ni en el PDF ni en el Excel. Esa provincia y año no están en `accidentes_clase_provincia.csv`; el total de 528 accidentes sí está en la base y en la tabla mensual. No se derivó restando.
- Corrección de la fuente: en el Cuadro 3 de 2017 la fila de Veraguas dice 1 593, pero omite a Soná y Mariato (139 accidentes), que quedaron en la página siguiente. Con ellos suma 1 732, igual que los Cuadros 1 y 13, y las cuatro clases cuadran con la fila TOTAL (56 847). Se sumaron esos dos distritos (ver `CORRECCIONES_CONOCIDAS` en el código).
- Aclaración sobre el Cuadro 16 de 2022 que figuraba aquí: cuenta víctimas (13 917 = heridos más muertos), no accidentes, y no se usa. Los accidentes por clase salen del Cuadro 3.
- No se extrajo el Cuadro 2 (mes y clase por distrito) porque separa Panamá, San Miguelito y Arraiján del resto del país, no por provincia.
- Cifra de 2025: se usa la final (53 132). El avance preliminar de febrero de 2026 decía 52 812.
- Comentarios anuales: 2025 (https://www.inec.gob.pa/archivos/P053342420260810130702COMENTARIO.pdf) y 2022 (https://www.inec.gob.pa/archivos/P053342420231031123622COMENTARIO.pdf).

## 6. Feriados y fechas especiales (no buscado)

- Lista propia, manual. Carnaval y Semana Santa cambian de fecha cada año, hay que calcularlas. Verificar contra una fuente oficial.

## Prueba de tasas con 2024

Con la proyección de población 2024 y los accidentes de 2024, la tasa por 100 000 habitantes cambia el ranking: Panamá 1 703, Panamá Oeste 1 093, Herrera 864 (séptima por conteo, tercera por tasa), Chiriquí 851, Colón 831. Las comarcas quedan con las tasas más bajas: Ngäbe Buglé 34, Guna Yala 21 y Emberá 0. Puede ser menos tráfico o menos registro, no se sabe y no hay que concluir nada sin más datos.

Portal de datos abiertos: https://www.datosabiertos.gob.pa

## Tasas calculadas (29 de noviembre de 2026)

Con `src/tasas.py` sobre `src.datos.unir_datos()`. Pruebas en `tests/test_tasas.py`.

- 2024: se reproducen las cifras de la prueba anterior.
- 2025, por 100 000 habitantes (población proyectada): Panamá 1 880, Panamá Oeste 1 077, Chiriquí 929, Herrera 927 (séptima por conteo, cuarta por tasa).
- De 2019 a 2025, las que más subieron su tasa: Coclé (de 461 a 583), Veraguas (de 614 a 726) y Herrera (de 822 a 927). Es una comparación de dos años: no muestra la tendencia intermedia ni explica la causa.
- Las comarcas tienen cifras muy pequeñas: sus cambios en porcentaje no permiten conclusiones.
