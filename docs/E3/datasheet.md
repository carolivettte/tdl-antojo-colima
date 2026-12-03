# Datasheet · Dataset Antojo Colima (versión actual: 1.0.1)

Ficha técnica con la estructura de *Datasheets for Datasets* (Gebru et al., 2021): motivación, composición, proceso de recolección, preprocesamiento, usos, distribución y mantenimiento. Autores: Carol Ivette Rodríguez Lepe y Avlix Eduardo Jiménez Cuevas. Licencia: **CC BY 4.0** ([LICENSE-DATOS.md](../../LICENSE-DATOS.md)).

Las cifras de esta ficha corresponden al corte del **29 de noviembre de 2026** (versión 1.0.1). El conteo exacto de filas, columnas y la huella SHA-256 de cada archivo de cada versión publicada están en `datapackage.json` dentro del paquete.

---

## 1. Motivación

**¿Para qué se creó?** Para que los negocios de comida de Colima (sobre todo taquerías, que en su mayoría son micronegocios) puedan **anticipar el costo de sus insumos** y **conocer su competencia**. Los precios y los negocios ya son información pública, pero están dispersos en sistemas del gobierno, en formatos que un comerciante no consulta. Este dataset los junta, los limpia y los resume en indicadores que se entienden: el Índice de Costo del Taco, su pronóstico y los perfiles de competencia por zona.

**¿Quién lo creó y con qué fondos?** Un equipo de dos estudiantes, como Proyecto Integrador académico de tres materias (Ingeniería de Datos, Análisis Estadístico y Calidad de los Sistemas de Información). No tuvo financiamiento ni fines comerciales.

**¿Qué hueco llena?** No existe un índice de costo de insumos taqueros para Colima ni una medida de la competencia por zona que combine el directorio de negocios con escuelas y centros de salud.

## 2. Composición

**¿Qué representa cada fila?** Depende de la tabla. Todas están en CSV UTF-8 (y una en GeoJSON):

| Tabla | Una fila es | Filas | Periodo / alcance |
|---|---|---|---|
| `indice_costo_taco` | Un mes del Índice de Costo del Taco (base: promedio de 2021 = 100) | 80 | 2020-04 a 2026-11 |
| `precios_mensuales` | Un insumo en un mes (mediana del precio frecuente, mínimo, máximo) | 661 | 2020-01 a 2026-11 |
| `pronostico` | Un mes observado o pronosticado del índice, con intervalo de 95 % | 83 | Hasta 2027-02 (3 meses de pronóstico) |
| `comparacion_modelos` | Un modelo de pronóstico con sus errores en 12 meses de prueba | 4 | — |
| `dim_insumo` | Uno de los 8 insumos de la canasta | 8 | — |
| `dim_municipio` | Uno de los 10 municipios de Colima | 10 | — |
| `competencia_municipio` | Un tipo de negocio de comida en un municipio | 116 | DENUE, captura del 9-nov-2026 |
| `geo_municipios` (+ `.geojson`) | Un municipio con área, densidades e indicadores espaciales | 10 | Marco Geoestadístico, dic-2025 |
| `geo_zonas` | Una celda de 1 km con afluencia, competencia e índice de zona | 254 | — |
| `geo_puntos` | Una taquería, escuela o centro de salud, **sin nombre ni domicilio** | 3,278 | 2,043 taquerías, 1,128 escuelas y 107 de salud |
| `perfiles_celdas` | Una celda de 1 km con 7 variables, sus 2 componentes principales y su perfil | 219 | Celdas con 5 o más negocios de comida |
| `linaje` | Un archivo de origen que alimenta una tabla, con su huella SHA-256 | 49 | — |

**Insumos:** aguacate Hass, cebolla bola, chile jalapeño, chile serrano, limón, papa alpha, tomate saladette y tomate verde, en kilogramos, en los *Centros de distribución de Colima*.

**¿Es una muestra?** Los precios son **todas** las publicaciones del SNIIM para esos 8 insumos en ese mercado; los negocios son **todos** los registrados en el DENUE en el subsector 722 (preparación de alimentos) en Colima. No es una muestra, pero **sí tiene huecos de cobertura** (sección 5).

**¿Hay datos faltantes?** Hay 37 meses-insumo sin publicación del SNIIM (5.6 % de `precios_mensuales`). Se rellenan por interpolación lineal en el tiempo y **quedan marcados** con `imputado = True` y `metodo = interpolacion_lineal`; nunca se rellena antes del primer dato ni después del último. Las columnas que pueden ir vacías por diseño están documentadas en el diccionario (por ejemplo, `li_95` en los meses observados del pronóstico). La completitud de las columnas obligatorias es de **100 %** (ISO/IEC 25012, [iso25012.md](../../calidad/iso25012.md)).

**¿Contiene datos personales o sensibles?** **No.** Al capturar se eliminan la razón social, el teléfono, el correo y el sitio web; en la capa de afluencia, también el nombre. El nombre comercial de los negocios se queda solo en plata y no llega a ninguna tabla del dataset publicado (detalle por fuente en la [ficha técnica](ficha-tecnica-fuentes.md)). El pipeline se detiene si llega una columna personal, y `geo_puntos` solo lleva la clave pública del DENUE (CLEE), la categoría y la coordenada. No se capturan consultorios privados, porque suelen llevar el nombre del médico. Detalle en [etica-datos.md](../etica-datos.md).

**¿Es autocontenido?** Sí. Además, cada fila trae la columna `archivos_bronce` con los archivos de origen de los que sale y su fecha de ingesta, y `linaje.csv` permite verificar que esos archivos no se alteraron.

## 3. Proceso de recolección

| Fuente | Cómo se obtuvo | Frecuencia | Permiso |
|---|---|---|---|
| SNIIM (Secretaría de Economía) | Consulta pública del sitio, con un extractor que lee `robots.txt`, se identifica, espera 1.5 s entre peticiones y reintenta con espera exponencial | Dos veces al día (GitHub Actions + disparador externo) | Rutas permitidas por su `robots.txt` |
| DENUE (INEGI), negocios 722 | API oficial con token | Fotografía (9-nov-2026) | Términos de Libre Uso del INEGI |
| DENUE (INEGI), escuelas y salud | API oficial con token, por clase SCIAN | Fotografía (20-nov-2026) | Ídem |
| Marco Geoestadístico (INEGI) | Servicio web oficial, sin token | Fotografía (20-nov-2026) | Ídem; el servidor no publica `robots.txt` |

- **Serie histórica:** precios desde enero de 2020, descargados una vez el 9 de noviembre de 2026 y complementados por la captura diaria.
- **Disponibilidad de la captura:** se mide con la bitácora de ejecuciones ([fiabilidad.md](../../calidad/fiabilidad.md)).
- **Optimización de E3:** el extractor repara acentos dañados, encuentra la tabla aunque cambie de identificador y vuelve a pedir las páginas que llegan cortadas, en lugar de guardarlas incompletas. Las capturas idénticas a la anterior ya no se escriben ([optimizacion.md](optimizacion.md)).
- **Consentimiento:** no aplica, porque no hay datos de personas. Las dos entrevistas con negocios de E0 no forman parte del dataset.

## 4. Preprocesamiento, limpieza y derivación

Arquitectura en tres capas (medallón), reconstruida completa desde los archivos crudos en cada corrida:

1. **Bronce:** el dato tal como llegó, inmutable, con un archivo `.meta.json` que guarda la fecha de captura, la URL (sin el token) y la huella SHA-256.
2. **Plata (puerta de calidad):** validación con esquemas Pandera (tipos, rangos, mínimo ≤ frecuente ≤ máximo, claves de municipio, coordenadas dentro de Colima). Lo que no pasa va a **cuarentena con su motivo**, no se corrige a mano. Los duplicados exactos se resuelven conservando la captura más reciente. Los atípicos se **marcan** con un z robusto (mediana y MAD), pero no se eliminan.
3. **Oro:**
   - Precio mensual = mediana de los precios frecuentes del mes (robusta a atípicos).
   - Índice = promedio con pesos iguales de los 8 insumos, base 2021 = 100.
   - Pronóstico = el mejor de 4 modelos (SES, Holt, Holt-Winters y ARIMA) por RMSE en 12 meses de prueba.
   - Capa geoespacial: uniones espaciales en UTM 13N (EPSG:32613) con GeoPandas, celdas de 1 km e índice de zonas validado (Spearman ρ = 0.40 con los puestos semifijos).
   - Perfiles: PCA sobre 7 variables estandarizadas, con dos componentes con nombre de negocio: *Centralidad comercial* y *Antojo de barrio*.

El código está en [`pipeline/`](../../pipeline/) y los datos crudos siguen en el repositorio (`data/bronce/`): cualquiera puede reconstruir el dataset con `python -m pipeline.ejecutar --forzar`.

## 5. Usos

**Usos recomendados**
- Ver la **tendencia** del costo de los insumos taqueros en Colima y anticipar subidas (por ejemplo, para decidir cuándo hacer una promoción y cuándo cuidar el margen).
- Comparar la **competencia relativa** entre municipios y zonas, y encontrar zonas con mucha afluencia y poca oferta registrada.
- Enseñar análisis de datos (series de tiempo, análisis espacial y multivariado) con datos reales y trazables.

**Usos NO recomendados**
- **Como precio al consumidor o de menudeo.** Son precios de mayoreo de la central de abasto, no lo que paga un taquero en la tienda.
- **Como precio de otro estado o de otro mercado.** Solo cubre los Centros de distribución de Colima.
- **Para contar puestos ambulantes.** El DENUE no los registra. El índice de zonas es **relativo** (alta, media, baja), no un conteo de puestos.
- **Para identificar, evaluar o contactar a un negocio o persona en particular.** No contiene nombres a propósito, y no debe cruzarse con otras fuentes para obtenerlos.
- **Como cifra oficial.** El índice, el pronóstico, las zonas y los perfiles son elaboración propia, no del INEGI ni de la Secretaría de Economía.
- **Para decisiones de alto riesgo sin validar,** como créditos o inversiones grandes. El pronóstico tiene un error medio de ~9 % (MAPE) y su intervalo de 95 % se abre con el horizonte.

**Sesgos conocidos** (detalle y mitigación en [etica-datos.md §5](../etica-datos.md)):
- No hay ambulantes.
- Las escuelas y clínicas privadas están subcontadas.
- Hay un solo mercado de precios.
- 1.1 % de los puntos cae en un municipio distinto al que declara el DENUE.
- El tamaño de celda de 1 km es arbitrario.
- Las celdas vecinas no son independientes, lo que importa para los análisis estadísticos.

## 6. Distribución

- **Dónde:** como *Release* del repositorio (https://github.com/carolivettte/tdl-antojo-colima/releases), con el paquete `antojo-colima-dataset-v<versión>.zip`. Las tablas vivas, que se actualizan a diario, están en `data/oro/` del mismo repositorio y se pueden ver en el sitio del observatorio (`web/`, publicado con GitHub Pages).
- **Formato:** CSV UTF-8, GeoJSON (RFC 7946, WGS84) y `datapackage.json` (estándar Frictionless Data) con el tipo y la descripción de cada columna.
- **Integridad:** `SHA256SUMS.txt` dentro del paquete.
- **Licencia:** CC BY 4.0, con atribución a las fuentes: *Fuente: SNIIM, Secretaría de Economía* y *Fuente: INEGI* ([LICENSE-DATOS.md](../../LICENSE-DATOS.md)).
- **Cómo citarlo:** [CITATION.cff](../../CITATION.cff).

## 7. Mantenimiento

- **Responsables:** los autores, mediante *issues* en el repositorio.
- **Actualización:**
  - Los precios se capturan dos veces al día; el pipeline reconstruye oro solo cuando llega un dato nuevo (ejecución incremental de E3).
  - El DENUE y el Marco se actualizan cuando el INEGI publica una nueva edición.
  - Cada publicación nueva lleva su número de versión (versionado semántico): el último número cambia con una corrección, el de en medio con datos nuevos y el primero con un cambio de columnas.
- **Calidad continua:** cada captura recalcula ISO/IEC 25012 sobre oro, y la integración continua verifica el linaje (SHA-256) y corre 69 pruebas automáticas.
- **Errores:** se reportan como *issue*. Si se encuentra un error en una versión publicada, se corrige en la siguiente y se documenta en sus notas. Las versiones anteriores no se borran.
- **Retiro de datos:** si una fuente cambia sus términos o su `robots.txt` para prohibir el uso, se deja de capturar y se anota en las notas de la versión.

**Notas de versión**

| Versión | Fecha | Cambios |
|---|---|---|
| 1.0.0 | 29-nov-2026 | Primera publicación: 12 tablas de oro. |
| 1.0.1 | 30-nov-2026 | Corrección: la celda `572_2109` de `geo_zonas` ya no tiene el municipio vacío. Su centro cae en el mar, así que se le asigna el municipio donde están la mayoría de sus negocios (Manzanillo). Era la observación O-3 de la auditoría cruzada ([auditoria-E3.md](../../calidad/auditoria-E3.md)). |
