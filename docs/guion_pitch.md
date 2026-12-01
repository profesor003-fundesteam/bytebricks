# Guion del pitch de ventas: TasaVial Panamá

Duración aproximada: 2 minutos y medio (unas 330 palabras a ritmo tranquilo). Cada bloque indica quién lo dice y qué se muestra. Ajustar los nombres si el equipo cambia el reparto, y confirmar con el docente el tiempo exacto.

## 1. Gancho (Marian, 15 s)

"En 2025 hubo 53 132 accidentes de tránsito en Panamá y 360 personas murieron. Y aun así, la mayoría de las provincias pequeñas aparece como si no tuviera problema. Eso es un error de medición, y lo corregimos."

Pantalla: portada del dashboard.

## 2. Problema (Marian, 30 s)

"Hoy las cifras del INEC vienen en PDF y se comparan por conteo. Panamá y Panamá Oeste suman el 73 % de los accidentes simplemente porque viven más personas. Con el conteo, quien decide no ve dónde el problema pesa más para su gente."

Pantalla: gráfico de provincias por conteo.

## 3. Solución (Mauro, 45 s)

"TasaVial Panamá convierte esos PDF en un dashboard interactivo. Calcula la tasa por cada 100 000 habitantes, y el ranking cambia: Herrera pasa del puesto 7 al 4. También muestra en qué meses ocurren más accidentes, diciembre y octubre, y de qué tipo son, con estadística, no con intuición."

Pantalla: página de Tasas y página de Estadística.

## 4. Inteligencia artificial (Artemio, 20 s)

"Una IA explica cada resultado en español sencillo. Pero hay una regla: pandas calcula todos los números y la IA solo los redacta. No inventa cifras."

Pantalla: informe por provincia. Si la IA no está lista, decir "estamos terminando" y mostrar la plantilla sin IA.

## 5. Beneficios (José, 25 s)

"Para el INEC, la Policía Nacional y Tránsito: priorizar dónde actuar. Para la ciudadanía: entender las cifras sin ser experta. Y cada dato tiene su fuente y está verificado contra el total oficial en los 10 años."

Pantalla: página de Verificación de datos.

## 6. Lo que nos diferencia (Marian, 25 s)

"Primero, usamos tasas, no conteos. Segundo, incluimos las comarcas y decimos con honestidad cuándo sus cifras son muy pequeñas para concluir. Tercero, advertimos los límites de cada dato: la lluvia es estimada y la tasa por vehículo se distorsiona. Y cuarto, la IA nunca calcula."

Pantalla: página Acerca de.

## 7. Cierre (todos, 10 s)

"Somos ByteBricks. Con TasaVial Panamá, cada provincia se mide con la misma vara. Gracias."

## Preguntas probables

- ¿Por qué tasa por habitante y no por vehículo? Porque el registro de placas indica dónde se matricula un carro, no dónde circula: en 2024 Darién sale con 2 044 accidentes por 1 000 vehículos y Panamá con 39. La mostramos solo como comparación.
- ¿Por qué quedó fuera 2020? La pandemia lo distorsiona: el índice de enero pasa de 0,959 a 0,891 sin ese año.
- ¿La lluvia causa accidentes? No lo sabemos: la correlación media es 0,08 y el signo cambia entre provincias. Es exploratorio.
- ¿Los datos son confiables? La suma de provincias coincide con el total del INEC en los 10 años y las pruebas lo comprueban.
- ¿Cómo se sostiene en el tiempo? Los CSV se regeneran con un comando por fuente y cada módulo tiene pruebas.
