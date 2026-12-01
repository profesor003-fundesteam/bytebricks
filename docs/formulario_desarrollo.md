# Formulario de desarrollo: respuestas del equipo ByteBricks

Borrador para revisar y reescribir con nuestras palabras antes de cargarlo en la plataforma. La plantilla oficial de Samsung no se sube al repositorio: estas son solo nuestras respuestas.

## 1. Nombre y función de los miembros del equipo

| Nombre de los integrantes | Papel o rol a desempeñar en el equipo |
| --- | --- |
| Marian Barba | Líder de proyecto e integradora, analista estadística, calidad, documentación y entregables |
| José Brown | Analista de datos (población, vehículos y limpieza) y analista de tasas |
| Mauro González | Desarrollador del dashboard y diseñador visual |
| Artemio Rodríguez | Ingeniero de IA, pruebas de su módulo, video y ensayo del pitch |

## 2. Nombre de la prueba

TasaVial Panamá (propuesta; confirmar el nombre con el equipo y avisar al docente).

## 3. Descripción de la prueba

En Panamá hubo 53 132 accidentes de tránsito en 2025, 8,7 % más que en 2024 y 32 % más que en 2021, con 17 405 heridos y 360 muertos (INEC). Entre 2016 y 2025 los accidentes bajaron 4,2 %, pero los heridos subieron de 14 985 a 17 405.

Cuando se comparan provincias por conteo, Panamá y Panamá Oeste suman el 73 % de los accidentes de 2025 solo porque tienen más habitantes, y las provincias pequeñas parecen no tener problema. Nuestro prototipo es un dashboard interactivo hecho con Python, pandas y Streamlit que calcula tasas por cada 100 000 habitantes con datos oficiales del INEC. Así se comparan en igualdad de condiciones provincias grandes y pequeñas: Herrera pasa del puesto 7 por conteo al puesto 4 por tasa en 2025. Además muestra en qué meses ocurren más accidentes, de qué tipo son y si la lluvia se relaciona con ellos. Una IA explica los resultados en español sencillo, pero solo redacta cifras que pandas ya calculó: no inventa números.

### (1) ¿Qué valor está generando su idea?

Valor social y de interés público. Convierte datos oficiales que están en PDF en una herramienta que cualquier persona puede consultar, y muestra dónde el problema pesa más en relación con la población. También ahorra tiempo: la verificación contra los totales del INEC ya está hecha.

### (2) ¿Existen consideraciones que deban tenerse en cuenta para la comunidad?

Sí. Las comarcas (Guna Yala, Emberá y Ngäbe Buglé) tienen cifras muy pequeñas y tasas bajas que pueden deberse a menos tráfico o a menos registro, así que el dashboard no saca conclusiones de ellas y lo advierte. La tasa por vehículo se distorsiona por cómo se registran las placas y se muestra solo como comparación. Los resultados describen provincias, no culpan a personas ni a comunidades.

### (3) ¿Cómo impactará esto a la comunidad?

Positivamente: ayuda a que quienes toman decisiones (INEC, Policía Nacional, Tránsito, autoridades locales) vean qué provincias y qué épocas del año necesitan más atención, y a que la ciudadanía entienda las cifras. El riesgo es que se lea una tasa como una causa. Por eso cada resultado trae sus límites y la IA no concluye más de lo que muestran los números.

### (4) ¿Existen preguntas pendientes y/o supuestos que puedan responder sobre su idea?

Supuestos: los accidentes reportados al INEC reflejan los ocurridos; la población proyectada por el INEC es una buena aproximación de la población real (desde 2024 es proyección); y la lluvia estimada por NASA POWER sirve para la forma de la temporada seca y lluviosa, no para milímetros exactos. Ya respondimos que la suma de las provincias coincide con el total del INEC en los 10 años y que la clase de accidente y la provincia tienen una relación real pero débil (V de Cramér = 0,095).

### (5) ¿Cuáles son las preguntas más importantes sin responder?

- Por qué las comarcas tienen tasas tan bajas: ¿menos tráfico o menos registro?
- Por qué los heridos aumentan mientras los accidentes totales bajan respecto a 2016.
- Si con datos de estaciones del IMHPA, que se piden por solicitud formal, la relación con la lluvia cambiaría.
- Cómo corregir la tasa por vehículo para que no dependa del lugar donde se matricula el carro.

### (6) ¿Cuál es el objetivo principal o métrica que intenta impactar?

La métrica principal es la tasa de accidentes por cada 100 000 habitantes por provincia. El objetivo es que la comparación entre provincias deje de basarse en conteos brutos. Como métricas de calidad: que los datos coincidan con los totales del INEC en los 10 años y que las pruebas automáticas pasen en cada cambio.
