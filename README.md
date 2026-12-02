# ByteBricks: accidentes de tránsito en Panamá (2016-2025)

Proyecto 1 del Samsung Innovation Campus, Certificación en Python e Inteligencia Artificial.

## Equipo ByteBricks

- Marian Barba: líder, estadística, calidad y documentación
- José Brown: datos y tasas
- Mauro González: dashboard y diseño visual
- Artemio Rodríguez: inteligencia artificial, video y ensayo

## Planteamiento

En Panamá se registraron 53 132 accidentes de tránsito en 2025, 8,7 % más que en 2024 y 32 % más que en 2021. Ese año dejó 17 405 heridos y 360 muertos (INEC). Los conteos por provincia son fáciles de leer, pero engañan: Panamá y Panamá Oeste concentran el 73 % de los accidentes simplemente porque viven más personas allí. Con el conteo solo, las provincias pequeñas parecen no tener problema.

## Objetivos

1. Comparar las provincias y comarcas con tasas por cada 100 000 habitantes, no solo con conteos.
2. Mostrar con estadística cuándo ocurren los accidentes (meses) y de qué tipo son (colisión, atropello, vuelco), y si la lluvia se relaciona con ellos.
3. Dejar todo en un dashboard interactivo que cualquier persona pueda usar sin saber programar.
4. Explicar los totales nacionales en español sencillo con una interpretación basada en cifras calculadas por pandas.

## Herramientas

- Python, pandas y scipy para calcular todos los números.
- matplotlib y seaborn para los gráficos.
- Streamlit para el dashboard (`app.py` y `pages/`).
- pytest para las pruebas y GitHub Actions para revisarlas en cada pull request.
- API de IA (Gemini como principal, Groq como respaldo) para interpretar los totales nacionales en el chat. Detalle en `docs/decision_api_ia.md`.
- Fuentes: INEC (accidentes, población y vehículos) y NASA POWER (lluvia).

## Resultado

Un dashboard con ocho páginas:

- Tendencia nacional, provincias, y Panamá y Panamá Oeste.
- Verificación de datos: la suma de las provincias coincide con el total del INEC en los 10 años.
- Estadística: estacionalidad por mes, tipo de accidente por provincia (chi-cuadrado) y lluvia.
- Tasas por habitante (la principal) y por vehículo (solo como comparación, con advertencia).
- **Chat IA** consulta totales, comparaciones, tendencias, distribuciones y tasas. También estima cuántos accidentes podrían registrarse en una provincia y propone medidas de prevención para fin de año, Carnaval, Semana Santa, Fiestas Patrias u otro mes. Presenta el intervalo predictivo, la probabilidad de superar un umbral y su comprobación con años anteriores.
- Acerca de: fuentes, límites y relación con la UNESCO.

Lo que muestran los datos:

- La tasa cambia el ranking. En 2025 Panamá tiene 1 880 accidentes por 100 000 habitantes y Panamá Oeste 1 077. Herrera pasa del puesto 7 por conteo al 4 por tasa.
- Diciembre (índice 1,128) y octubre (1,078) son los meses con más accidentes; febrero (0,883) y enero (0,891) los de menos. El año 2020 se deja fuera porque distorsiona.
- En todas las provincias predominan las colisiones, pero la mezcla cambia: Darién tiene 13,6 % de vuelcos y Panamá 0,9 %. La relación es real pero débil (V de Cramér = 0,095).
- La lluvia no muestra una relación clara con los accidentes (correlación media 0,08). Es un análisis exploratorio.

Límites que el dashboard declara: las comarcas tienen cifras muy pequeñas y no se sacan conclusiones de ellas; la tasa por vehículo se distorsiona porque el registro de placas indica dónde se matricula un carro y no dónde circula; la lluvia es una estimación satelital, no de estaciones. Una correlación no prueba una causa.

## Estado

1. Base de accidentes por provincia y año, verificada contra los totales del INEC (listo).
2. Dashboard con filtros, páginas y tema Samsung (listo).
3. Datos extra con fuente y fecha: accidentes por mes y clase, lluvia, población y vehículos (listo).
4. Estadística: estacionalidad, chi-cuadrado y correlación con lluvia (listo).
5. Tasas por habitante y por vehículo (listo).
6. Asistente estadístico con consultas locales y selección opcional de herramientas mediante Gemini o Groq (listo).
7. Presentación (en curso).

## Cómo ejecutarlo

En Windows, desde PowerShell:

    git clone https://github.com/profesor003-fundesteam/bytebricks.git
    cd bytebricks
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m streamlit run app.py

En Linux o macOS, desde la raíz del repositorio, usa `.venv/bin/python` en los dos últimos comandos.

Para probar el asistente abre **Chat IA**. Las consultas reconocidas funcionan con los CSV del repositorio aunque no tengas claves. Usa `IA_HABILITADA = false` para desactivar la selección de herramientas por IA y las interpretaciones externas. [Arquitectura y catálogo del asistente](docs/asistente_ia.md)

- «¿Cuánto aumentaron los accidentes entre 2024 y 2025?»
- «Compara Panamá y Panamá Oeste en 2025».
- «¿Cuál es la tasa por cada 100 000 habitantes en Panamá Oeste?»
- «Muéstrame un gráfico de la evolución de accidentes desde 2016».

Después de consultar una provincia puedes preguntar «¿Y en 2024?». El chat conserva el ámbito reciente y pide aclaración cuando «Panamá» podría referirse al país o a la provincia.

### Configurar Gemini o Groq

1. Si aún no tienes el archivo privado, copia `.streamlit/secrets.example.toml` a `.streamlit/secrets.toml`. En PowerShell puedes usar `Copy-Item .streamlit/secrets.example.toml .streamlit/secrets.toml`.
2. Crea claves en proyectos del nivel gratuito. Obtén la de Gemini en [Google AI Studio](https://aistudio.google.com/api-keys) y la de Groq en [GroqCloud](https://console.groq.com/keys). Completa `IA_API_KEY` y/o `GROQ_API_KEY` en el archivo privado. Git excluye ese archivo.
3. Ajusta `IA_MODELO` y `GROQ_MODELO` a los identificadores disponibles en tus cuentas. La plantilla incluye modelos con nivel gratuito documentado. Usa `IA_PROVEEDOR = "gemini"` o `"groq"` para elegir el principal. [Precios de Gemini](https://aistudio.google.com/docs/pricing) · [Límites de Groq](https://console.groq.com/docs/rate-limits)
4. Reinicia Streamlit. También puedes configurar estas variables en el entorno. Los valores definidos en los secretos de Streamlit tienen prioridad.

El chat limita cada pregunta a 300 caracteres. `IA_MAX_LLAMADAS` permite de uno a cuatro intentos externos por pregunta entre selección e interpretación. Aplica hasta seis intentos por minuto por sesión y, por proveedor, seis por minuto y 80 por 24 horas en el proceso compartido. Ante HTTP 429, 503 o 504, pausa ese proveedor durante un minuto. Las cuotas de cada cuenta las define su proveedor.

### Preparar Streamlit Community Cloud

Cuando la rama con la implementación esté en GitHub, selecciona el repositorio y esa rama en [Streamlit Community Cloud](https://share.streamlit.io/) y elige `app.py` como archivo principal. Para activar la interpretación entra a **Advanced settings → Secrets**, pega la configuración privada en formato TOML y guarda. Con el campo vacío, sigue disponible la consulta estadística. [Gestión de secretos en Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management)

### Ejecutar las pruebas

    .\.venv\Scripts\python.exe -m pytest -v

Las pruebas automatizadas usan proveedores simulados y no consumen cuota.

Las imágenes de los gráficos para la presentación se exportan a `figures/` con `python -m src.exportar_figuras`.

Los CSV de `data/external/` se regeneran con `python -m src.poblacion`, `python -m src.vehiculos`, `python -m src.lluvia` y `python -m src.extraccion_inec`. Este último necesita `pdftotext` (paquete `poppler-utils`).

## Estructura

- `app.py`: portada del dashboard (Streamlit).
- `pages/`: las páginas del dashboard.
- `src/chat.py`, `src/ia.py` y `src/herramientas_ia.py` coordinan las consultas, los proveedores opcionales y el catálogo de cálculos autorizados.
- `src/`: lógica separada de la interfaz. `datos.py` (carga y validación), `analisis.py` (métricas), `estadistica.py`, `tasas.py`, `poblacion.py`, `vehiculos.py`, `lluvia.py`, `extraccion_inec.py`, `exportar_figuras.py`, `comun.py` y `graficos.py`.
- `tests/`: pruebas de los datos, las métricas y las páginas.
- `data/raw/`: datos originales; `data/external/`: datos extra; `data/processed/`: tablas limpias.
- `docs/`: plan del proyecto, registro de fuentes, guía de estadística, decisión sobre la API de IA y planes por rol.
- `figures/`: gráficos exportados para la presentación.

## Fuentes de datos

Todos los datos son públicos y agregados. Cada fuente, su enlace, su fecha de descarga, su verificación y sus límites están en `docs/fuentes_datos.md`.

- Accidentes por provincia, mes y clase: INEC / Contraloría General, con datos del Departamento de Operaciones del Tránsito de la Policía Nacional. Cuadro 1: https://www.inec.gob.pa/archivos/P070554752026081013111101.xlsx.pdf
- Población: INEC, estimaciones y proyecciones basadas en el Censo 2023.
- Vehículos: INEC, publicación anual "Transporte".
- Lluvia: NASA POWER (https://power.larc.nasa.gov/).

## Valores UNESCO

Usamos la Recomendación sobre la Ética de la Inteligencia Artificial (2021). Diversidad e inclusión: la base incluye las comarcas y las tasas evitan que el conteo oculte a las provincias pequeñas. Transparencia: cada dato tiene fuente y fecha. Supervisión humana: la IA redacta y las personas interpretan. Privacidad: solo datos agregados y públicos.
