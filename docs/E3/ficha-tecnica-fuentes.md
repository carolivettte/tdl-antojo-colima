# Ficha técnica por fuente · Observatorio Antojo Colima

Esta ficha documenta cada fuente del dataset publicado: por qué se usa, cómo está estructurada, qué transformaciones se le aplican, cuáles son sus limitaciones reales, qué campos personales tenía y qué se hizo con ellos. Complementa la [datasheet del dataset](datasheet.md), el [diccionario de la capa oro](../E1/diccionario_oro.md) y el [análisis ético y legal](../etica-datos.md).

**Licencia del dataset publicado:** [CC BY 4.0](../../LICENSE-DATOS.md), con la atribución que piden el INEGI y la Secretaría de Economía. Release vigente: [`dataset-v1.0.1`](https://github.com/carolivettte/tdl-antojo-colima/releases/tag/dataset-v1.0.1).

## Resumen

| Fuente | Qué aporta | Acceso | Frecuencia | Cobertura | Registros (1-dic-2026) | Campos personales |
|---|---|---|---|---|---|---|
| SNIIM (Secretaría de Economía) | Precio de 8 insumos de la canasta taquera en Colima | Consulta pública del sitio, sin registro | Diaria (el SNIIM publica 2 veces por semana) | Enero 2020 a hoy | 5,178 en plata (de 5,813 en bronce) | No tiene |
| DENUE (INEGI), negocios SCIAN 722 | Cada negocio de comida: giro, tamaño, ubicación | API oficial con token | Fotografía | Edición vigente al 9-nov-2026 | 7,397 | Razón social, teléfono, correo y sitio web: **se eliminan al capturar** |
| DENUE (INEGI), afluencia | Escuelas y clínicas públicas, donde se concentra la gente | API oficial con token | Fotografía | Edición vigente al 20-nov-2026 | 1,235 | Nombre, razón social, teléfono: **se eliminan al capturar** |
| Marco Geoestadístico (INEGI) | Límites de los 10 municipios | Servicio web oficial, sin token | Fotografía | Versión vigente del servicio `wscatgeo/v2` | 10 polígonos | No tiene |
| SNIIM tortilla (Secretaría de Economía), E4 | Precio del kilo de tortilla en tortillerías de Colima | Consulta pública del sitio, sin registro | Diaria (el SNIIM publica lunes, miércoles y viernes) | Enero 2020 a hoy | ~980 días (serie histórica) | No tiene |

## 1. SNIIM · Precios de frutas y hortalizas

- **Justificación técnica.** Es la única fuente oficial con precio diario por kilogramo de los insumos de taquería en los centros de distribución de Colima. Sin ella no hay índice de costo del taco ni pronóstico. Se descartaron el INPC (no baja a insumos de taquería en Colima) y Open-Meteo (su `robots.txt` prohíbe el acceso).
- **Estructura.** Plata: `sniim_precios.csv`, una fila por fecha, insumo y origen, con `precio_min`, `precio_max` y `precio_frec` en $/kg. Oro: `precios_mensuales.csv` (mediana mensual por insumo) e `indice_costo_taco.csv`. Diccionario: [diccionario_oro.md](../E1/diccionario_oro.md).
- **Transformaciones.**
    1. **Bronce:** se guarda la página tal cual, con su huella SHA-256 y sus metadatos. Si la captura es idéntica a la anterior, no se escribe (deduplicación).
    2. **Lectura robusta:** se reparan acentos mal codificados y se detectan páginas truncadas; si una página llega cortada, se reintenta hasta 3 veces.
    3. **Puerta de calidad (Pandera):** revisa tipos, el rango plausible del precio, el catálogo de insumos, la presentación en kilogramo y la regla de negocio *mínimo ≤ frecuente ≤ máximo*. Lo que falla va a cuarentena con su motivo; hoy son 3 registros. También se resuelven 632 duplicados exactos y se marcan como atípicos (sin borrarlos) los precios con un z robusto alto.
    4. **Oro:** se calcula la mediana mensual por insumo. Los 37 meses-insumo sin publicación se interpolan y quedan marcados `imputado = True`. Con eso se arma el índice: 8 insumos con el mismo peso, base 2021 = 100.
- **Limitaciones reales.**
    - **Peticiones:** el SNIIM no publica un límite de peticiones. El extractor espera al menos 1.5 s entre peticiones, respeta `Crawl-delay` y `Retry-After` ante un 429, y reintenta con espera exponencial.
    - **Consultas:** el filtro de destino del sitio no funciona, así que se piden todos los mercados en bloques de 92 días y se conservan solo las filas de Colima.
    - **Cobertura histórica:** desde enero de 2020. El SNIIM no publica todos los días: hay huecos de días y algunos meses sin dato.
    - **`robots.txt`:** permite las rutas de consulta que usamos y prohíbe `/Analisis/`, `/Sicia/` y los `.xls`, que no tocamos. Hay copias fechadas en [docs/etica/robots](../etica/robots/).
    - **Términos:** información pública del Gobierno de México, citada como «Fuente: SNIIM, Secretaría de Economía».
- **Datos personales.** No tiene: son precios por producto y mercado.

## 2. DENUE · Negocios de comida (SCIAN 722)

- **Justificación técnica.** Es el directorio oficial de negocios de México. Da el giro (taquería, antojitos, cafetería…), el tamaño por personal ocupado y la coordenada de cada negocio, que son la base de la competencia, el mapa y los perfiles por zona.
- **Estructura.** Plata: `denue_negocios.csv` (clave CLEE, giro SCIAN, tamaño, municipio y coordenadas). Oro: `competencia_municipio.csv`, `geo_puntos.csv`, `geo_zonas.csv` y `perfiles_celdas.csv`.
- **Transformaciones.**
    1. **Captura:** la API (`BuscarAreaAct`) se consulta para todo el estado, en páginas de 1,000 registros, y se eliminan las columnas personales antes de escribir bronce.
    2. **Puerta de calidad:** revisa que la CLEE sea única y completa, que el giro y el tamaño estén en el catálogo, la clave del municipio y que la coordenada esté dentro del estado.
    3. **Unión espacial:** cada punto se asigna a su municipio con el Marco Geoestadístico; el 98.9 % coincide con la clave del DENUE, y para el análisis espacial prevalece el Marco.
    4. **Celdas de 1 km:** se arman celdas de 1 km en UTM 13N. Si el centro de una celda cae fuera de todo municipio (por ejemplo, en el mar), toma el municipio donde están la mayoría de sus negocios.
- **Limitaciones reales.**
    - **Peticiones:** la API exige un token personal gratuito, que vive solo como secreto de GitHub. El INEGI no publica un límite de peticiones; aplicamos la misma pausa de 1.5 s y el manejo de 429.
    - **Cobertura:** es una **fotografía**. El DENUE se actualiza por ediciones, no a diario, así que los negocios que abren o cierran entre ediciones no se ven. Los puestos ambulantes sin domicilio fijo casi no aparecen.
    - **`robots.txt`:** el de `inegi.org.mx` permite `/app`, donde vive la API.
    - **Términos:** los Términos de Libre Uso del INEGI permiten redistribuir con atribución.
- **Datos personales y su tratamiento.** El DENUE trae razón social, teléfono, correo y sitio web. **Se eliminan al capturar**, antes de escribir bronce (`config/fuentes.yaml`, `columnas_personales`). El **nombre comercial** se conserva solo en plata, como se decidió en E0 para poder revisar la competencia. **No aparece en ninguna tabla de oro ni en el dataset publicado**: `scripts/publicar_dataset.py` se niega a empaquetar si encuentra una columna personal. Además, la puerta de privacidad (`pipeline/esquemas.py::verificar_privacidad`) detiene el pipeline si llega una columna personal, y las pruebas lo verifican en cada cambio.

## 3. DENUE · Generadores de afluencia (fuente especializada)

- **Justificación técnica.** Las escuelas y los centros de salud públicos concentran gente todos los días, y eso es clientela para un puesto de comida. Es una de las 7 variables de los perfiles por zona.
- **Estructura.** Plata: `denue_afluencia.csv` (CLEE, tipo de afluencia, tamaño, municipio y coordenadas): 1,128 escuelas y 107 de salud.
- **Transformaciones.** Mismo proceso que los negocios. Se cuentan los generadores de afluencia cercanos a cada celda, en escala logarítmica.
- **Limitaciones reales.**
    - **Qué se incluye:** solo consultorios del sector público y hospitales. Los consultorios privados se excluyen a propósito, porque su nombre suele ser el del médico.
    - **Cobertura y peticiones:** es una fotografía, con los mismos límites de peticiones del DENUE.
- **Datos personales y su tratamiento.** Se eliminan también el nombre y la razón social: solo quedan la clave, la clase, el tamaño y la coordenada.

## 4. Marco Geoestadístico (INEGI)

- **Justificación técnica.** Da los límites oficiales de los 10 municipios. Con él se asigna cada negocio a su municipio y se dibuja el mapa.
- **Estructura.** Plata: `marco_municipios.geojson`. Oro: `geo_municipios.csv` y `dim_municipio.csv`.
- **Transformaciones.** Se reproyecta de EPSG:4326 a UTM 13N (EPSG:32613) para medir distancias en metros, y se calcula el área de cada municipio.
- **Limitaciones reales.**
    - **Cobertura:** es una fotografía de la versión vigente del servicio. Los límites municipales cambian muy poco.
    - **`robots.txt`:** el servidor `gaia.inegi.org.mx` no publica uno (respondió 404 el 20-nov-2026, con copia guardada). Lo tratamos con las mismas reglas que el resto del INEGI: pausa, identificación y una sola descarga.
- **Datos personales.** No tiene.

## 5. SNIIM · Precio de la tortilla (E4)

- **Justificación técnica.** La calculadora del sitio da el costo de **un taco**, y la tortilla es parte de él. El SNIIM levanta el precio del kilo de tortilla de maíz en tortillerías y autoservicios de 52 ciudades; en el estado solo levanta la ciudad de Colima. Es la misma institución y el mismo sitio que ya usamos.
- **Estructura.** Bronce: una fila por día con `fecha`, `dia_sniim`, `estado`, `ciudad`, `canal` y `precio` (texto tal como viene). Plata: `sniim_tortilla.csv` con `precio_kg` numérico. Oro: `precio_tortilla_mensual.csv` (mediana mensual, mínimo, máximo y días levantados, con linaje).
- **Transformaciones.**
    1. **Captura:** se pide la página «Tortilla por días del mes» (`TortillaMesPorDia.asp`), un mes por petición, canal tortillerías y resumen por ciudad. La tabla trae una columna por día; se pasa a formato largo y se conservan solo las filas de Colima. El estado viene vacío en la segunda ciudad de cada estado y se hereda de la fila anterior.
    2. **Puerta de calidad (Pandera):** fecha válida, precio numérico dentro de un rango plausible (5 a 80 $/kg), ciudad Colima, canal tortillerías y un solo precio por día. Lo que falla va a cuarentena con su motivo.
    3. **Oro:** mediana mensual de los días levantados. Los meses sin levantamiento **no se rellenan**: la calculadora usa el último mes observado y dice de qué mes es.
- **Limitaciones reales.**
    - **No existe la tortilla «taquera»:** el SNIIM publica el kilo de tortilla de maíz, sin distinguir el tamaño. Por eso la calculadora pide cuántas tortillas trae un kilo y deja cambiar el precio.
    - **Cobertura histórica:** el SNIIM suspendió el levantamiento de junio a agosto de 2020 por la contingencia sanitaria, y algunos días no hay dato (celda vacía). No se inventan.
    - **Una sola ciudad:** Colima capital. Para Manzanillo o Tecomán se usa el mismo precio y se avisa.
    - **Peticiones:** sin límite publicado; mismo extractor ético (pausa de 1.5 s, reintentos, `Retry-After`). La serie histórica son ~84 peticiones, una sola vez.
    - **`robots.txt`:** la página `/TortillaMesPorDia.asp` no está en las rutas prohibidas (se prohíben `/Analisis/`, `/Sicia/` y los `.xls`; tampoco usamos la opción «Exportar a Excel»).
    - **Términos:** información pública del Gobierno de México, citada como «Fuente: SNIIM, Secretaría de Economía».
- **Datos personales.** No tiene: son precios promedio por ciudad.

## 6. Plan B técnico si una fuente falla en vivo

| Qué falla | Qué hace el sistema | Qué hacemos en la demo |
|---|---|---|
| El SNIIM no responde o devuelve 429 | Reintenta con espera; si sigue fallando, registra la falla en la bitácora y no toca bronce | Se usa la última captura buena: el pipeline y el sitio funcionan sin internet con el bronce versionado |
| La API del DENUE no responde o el token falla | El DENUE es una fotografía y no se recaptura a diario; el oro sigue vigente | No afecta la demo |
| GitHub Actions no corre a su hora | Lo cubre el disparador externo de respaldo (cron-job.org) | Se muestra la última corrida en verde y se ejecuta el pipeline local |
| Todo falla | — | Video grabado del flujo completo |
