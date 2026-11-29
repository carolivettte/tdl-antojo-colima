# Reporte de auditoría cruzada — Observatorio Antojo Colima

**Proyecto integrador:** Trusted Data Lab (TDL)  
**Equipo auditor:** Observatorio de Vivienda y Costos de Colima  
**Equipo auditado:** Observatorio Antojo Colima  
**Repositorio auditado:** https://github.com/carolivettte/tdl-antojo-colima  
**Referencia de versión:** etiqueta Git `e2`, commit `a671c26` (`a671c26966169ef4561830bbf63f86720c6e6c83`)  
**Fecha de auditoría:** 29 de noviembre de 2026  
**Normas de referencia:** ISO/IEC 25010 (calidad del producto) e ISO/IEC 25012 (calidad de los datos)  
**Ambiente de ejecución:** Windows, PowerShell, Python 3.12.10; pruebas del pipeline en clon independiente.

## 1. Objetivo y alcance

Evaluar, mediante verificaciones reproducibles y evidencia técnica, la calidad del producto de software y de los datos del Observatorio Antojo Colima, identificando fortalezas, no conformidades y oportunidades de mejora con severidad y recomendaciones.

**Alcance acordado:** avances hasta E2 (E0, E1 y E2), debido al ajuste en el calendario de auditoría. La rúbrica original del proyecto establecía revisar el estado E1; esta auditoría amplía su alcance a E2. **No se evalúan como requisitos cumplidos o incumplidos los entregables propios de E3** (PCA, MANOVA, cierre de auditoría o Sello TDL).

Se examinó la versión fija `e2`, no el estado actual de `main`. La revisión fue de caja gris: inspección de código y documentación, pruebas locales, análisis de datos y ejecución controlada del pipeline. No se realizó una auditoría de penetración ni se verificó directamente la configuración de servicios externos como cron-job.org.

## 2. Metodología y protección de la evidencia

1. Se clonó el repositorio, se seleccionó la etiqueta `e2` y se confirmó el commit `a671c26`.
2. Se creó un entorno virtual de Python 3.12.10 y se instalaron las dependencias declaradas. `pip check` indicó `No broken requirements found`.
3. Se ejecutaron pruebas automatizadas, cobertura de código, análisis estático, escaneo de secretos en el historial y auditoría de dependencias.
4. Se revisaron los CSV de Oro y las reglas de calidad, imputación y consistencia geográfica.
5. Se verificaron integridad de Bronce y linaje; se reprodujo el pipeline **únicamente en un segundo clon** ubicado fuera del repositorio original de auditoría.
6. Se probó el tablero mediante `streamlit.testing.v1.AppTest` y se investigaron las advertencias recibidas.
7. Se comprobó con `git status --short` que el clon original de auditoría conservó sus archivos versionados sin modificaciones.

**Criterio de clasificación:** *Crítico*: compromete gravemente la seguridad, privacidad o corrección sustantiva del producto; *Mayor*: incumple una función o requisito importante con impacto operativo relevante; *Menor*: problema acotado de mantenimiento, compatibilidad o claridad, sin falla funcional demostrada. Las diferencias justificadas y los incidentes históricos corregidos se separan de los hallazgos abiertos.

## 3. Resultados de ISO/IEC 25010 — Calidad del producto

| Característica | Verificación y evidencia | Resultado |
|---|---|---|
| Adecuación funcional | `pytest tests/`; ejecución completa de `pipeline.ejecutar --verificar` en clon aislado | **50/50** pruebas aprobadas; pipeline completado sin error visible |
| Eficiencia de desempeño | Ejecución local del pipeline y revisión de salida; no se hizo benchmark comparativo independiente | Pipeline operativo; **sin nueva conclusión cuantitativa de rendimiento** |
| Compatibilidad | Lectura de CSV mediante pandas y carga del tablero | Archivos consultados legibles; no se evaluaron todas las plataformas o aplicaciones externas |
| Capacidad de interacción | `AppTest.from_file("tablero/app.py")` | **5 pestañas**, **0 excepciones**; advertencias de API obsoleta (AC-01) |
| Fiabilidad | `calidad/fiabilidad.md`, `calidad/incidentes.csv`, `data/bitacora/ejecuciones.csv`, `captura.yml` | Tasa diaria histórica **14/15 = 93.3 %**, por debajo de meta **95 %**; incidente y corrección documentados |
| Seguridad | Gitleaks 8.30.1 sobre 107 commits; `pip-audit -r requirements.txt` | **0 secretos detectados** y **0 vulnerabilidades conocidas encontradas** en las dependencias resueltas |
| Mantenibilidad | `ruff check extractores pipeline laboratorio tablero tests`; pytest-cov | Ruff: **sin errores**; cobertura `pipeline`: **88.79 %**, sobre umbral CI de 80 % |
| Portabilidad | Instalación en Python 3.12.10; `pip check`; rutas relativas con `pathlib`; prueba automatizada del tablero | Instalación consistente y tablero iniciado sin excepciones en el entorno auditado; no demuestra soporte universal |

**Cobertura adicional:** al incluir `extractores`, `pipeline` y `laboratorio` se obtuvo **60 % global** (1,496 instrucciones, 598 no cubiertas). El alcance de esta medición es distinto al **88.79 % de `pipeline`** exigido por su CI. Algunos módulos (`pipeline/ejecutar.py`, extractores y scripts de laboratorio) aparecen sin cobertura directa, aunque el pipeline sí se reprodujo en una ejecución separada.

### 3.1 Fiabilidad: interpretación del incidente

La medición generada el **24 de noviembre** reporta: **40/41 ejecuciones exitosas (97.6 %)**, **14/15 días exitosos (93.3 %)**, MTBF **357.56 h**, MTTR **5.34 h** y disponibilidad calculada **98.5 %**. El incidente **I2**, del **9 de noviembre**, corresponde a una ejecución programada que no se disparó; fue recuperada mediante ejecución manual y consta como `cerrado` en `calidad/incidentes.csv`. El equipo documenta la incorporación de un disparador externo como acción correctiva. Las últimas ejecuciones examinadas continuaron en estado `ok` hasta el 24 de noviembre.

La cifra de disponibilidad **97.97 %** incluida en `calidad/iso25010.md` corresponde expresamente a una medición anterior, del **19 de noviembre**. Por eso **no constituye una contradicción matemática** frente al 98.5 % calculado posteriormente. La tasa de éxito diario y la disponibilidad MTBF/MTTR también son indicadores distintos.

**Observación sin no conformidad abierta:** conviene anexar evidencia del disparador externo y distinguir en la ficha E2 la fecha y definición de cada métrica. La bitácora local confirma continuidad de capturas, pero por sí sola **no identifica el iniciador externo de cada ejecución**.

## 4. Resultados de ISO/IEC 25012 — Calidad de los datos

### 4.1 Puerta de calidad, integridad y trazabilidad

Se ejecutó `pipeline.ejecutar --verificar` en una copia independiente de la etiqueta `e2`, con el umbral documentado de **98 %** de registros válidos por fuente.

| Fuente | Registros Bronce | Válidos Plata | Cuarentena | Tasa de validez |
|---|---:|---:|---:|---:|
| SNIIM | 5,629 | 5,154 | 3 | **99.94 %** |
| DENUE | 7,397 | 7,397 | 0 | **100 %** |
| DENUE afluencia | 1,235 | 1,235 | 0 | **100 %** |
| Marco Geoestadístico | 10 | 10 | 0 | **100 %** |

*Nota:* En SNIIM se resolvieron además **472 duplicados exactos** antes de obtener los registros válidos de Plata; los tres registros de cuarentena incumplieron `mínimo ≤ frecuente ≤ máximo`. Por eso las cifras de Bronce, duplicados, válidos y cuarentena deben interpretarse conjuntamente.

El pipeline produjo las siguientes tablas principales: `dim_insumo` (8 filas), `dim_municipio` (10), `precios_mensuales` (661), `indice_costo_taco` (80), `competencia_municipio` (116), `geo_municipios` (10), `geo_zonas` (254) y `geo_puntos` (3,278). Eligió ARIMA para el pronóstico (RMSE 10.714, MAPE 7.803 %, según su salida).

- **Trazabilidad de Oro:** **4,503/4,503** filas trazables (**100 %**) según salida del pipeline.
- **Integridad de Bronce:** **8/8** archivos íntegros mediante `python -m scripts.rastrear --verificar`; resultado repetido durante el pipeline.
- **Consistencia geográfica:** **3,278/3,278** puntos dentro de algún polígono municipal; **36** diferencias entre clave municipal de DENUE y municipio asignado por coordenadas, equivalentes a **98.9 %** de coincidencia.

Las 36 diferencias están **explícitamente reconocidas** en `docs/etica-datos.md` (riesgo S6), donde se establece que para el análisis espacial prevalece el Marco Geoestadístico. Se publica la tasa en `data/plata/reporte_geo.json` y se incluye en la medición de consistencia de `calidad/iso25012.md`. **No se clasifican como defecto omitido.**

### 4.2 Perfil estático de los CSV de Oro

Se analizaron **11 CSV** de la carpeta `data/oro`: **0 filas duplicadas exactas** y **350 celdas nulas en total**, distribuidas así:

| Archivo | Registros | Celdas nulas | Interpretación |
|---|---:|---:|---|
| `comparacion_modelos.csv` | 4 | 3 | Campo `detalle`; requiere contexto del modelo, no se demostró falla |
| `competencia_municipio.csv` | 116 | 0 | Sin nulos |
| `dim_insumo.csv` | 8 | 0 | Sin nulos |
| `dim_municipio.csv` | 10 | 0 | Sin nulos |
| `geo_municipios.csv` | 10 | 0 | Sin nulos |
| `geo_puntos.csv` | 3,278 | 0 | Sin nulos |
| `geo_zonas.csv` | 254 | 1 | Una zona con `municipio_clave` vacío; queda como punto de seguimiento, no se probó que sea un error operativo |
| `indice_costo_taco.csv` | 80 | 77 | Principalmente `insumos_imputados`, además de variaciones iniciales no disponibles |
| `linaje.csv` | 36 | 0 | Sin nulos |
| `precios_mensuales.csv` | 661 | 111 | **37** filas imputadas; tres estadísticas observadas vacías por fila |
| `pronostico.csv` | 82 | 158 | Campos de intervalos `li_95`, `ls_95`; no se demostró uso indebido |

En `precios_mensuales.csv`, las 37 filas afectadas presentan `imputado=True`, `metodo=interpolacion_lineal`, `n_registros=0` y una mediana estimada. Por tanto, la falta de promedio, mínimo y máximo **no se trata automáticamente como defecto**: el proyecto distingue valores estimados de estadísticas observadas.

La fila sin clave en `geo_zonas.csv` corresponde a la celda `572_2109`. Su presencia merece revisión de asignación por zona, pero el reporte geográfico agregado sobre los **3,278 puntos** no permite determinar por sí solo si esa celda es un error de localización. Se deja como **seguimiento técnico**, sin severidad atribuida.

## 5. Hallazgos confirmados

### Tabla resumen de hallazgos

| ID | Hallazgo | Norma y característica | Severidad | Evidencia principal | Recomendación |
|---|---|---|---|---|---|
| **AC-01** | Uso de `use_container_width=True`, parámetro obsoleto en Streamlit 1.67.0 | **ISO/IEC 25010 — Mantenibilidad** | **Menor** | `tablero/app.py`, líneas 163, 171, 183, 211, 231, 368, 381, 405 y 431; advertencias durante `AppTest` (5 pestañas, 0 excepciones) | Sustituir por `width="stretch"` o `width="content"` según el componente y repetir las pruebas del tablero. |

El detalle técnico, impacto y procedimiento de reproducción del hallazgo se presentan a continuación.

### AC-01 — Uso de un parámetro obsoleto de Streamlit

| Campo | Detalle |
|---|---|
| **Norma** | ISO/IEC 25010 |
| **Característica** | Mantenibilidad / compatibilidad futura de la interfaz |
| **Severidad** | **Menor** |
| **Estado al auditar** | Pendiente de corrección en la versión `e2` |
| **Archivo** | `tablero/app.py` |
| **Líneas** | 163, 171, 183, 211, 231, 368, 381, 405 y 431 |
| **Ambiente** | Streamlit **1.67.0**, Python 3.12.10 |
| **Evidencia** | `AppTest` devolvió **0 excepciones** y **5 pestañas**; durante la ejecución Streamlit advirtió reiteradamente: `Please replace use_container_width with width` |

**Descripción:** El tablero usa `use_container_width=True` en nueve llamadas de visualización. En la versión ensayada de Streamlit, esta opción provoca advertencias de API obsoleta y la biblioteca recomienda `width="stretch"` o `width="content"`, según la necesidad de presentación.

**Impacto:** No se observó interrupción actual; representa deuda técnica y riesgo de compatibilidad en versiones futuras.

**Recomendación:** Sustituir los nueve usos conforme al tipo de componente y ejecutar nuevamente la prueba de las cinco pestañas, verificando la ausencia de advertencias de este tipo. Incorporar el ajuste a los registros de mantenimiento del equipo.

**Resultado reproducible:** `Select-String -Path tablero/app.py -Pattern "use_container_width"` encuentra nueve referencias; `AppTest.from_file("tablero/app.py").run()` inicia sin excepciones pero emite las advertencias indicadas.

### Resumen por severidad

| Severidad | Hallazgos confirmados |
|---|---:|
| Crítico | **0** |
| Mayor | **0** |
| Menor | **1** (AC-01) |

**Importante:** «0 críticos» significa *ningún hallazgo crítico identificado dentro de las pruebas y evidencias revisadas*, no una garantía de ausencia absoluta de riesgos.

## 6. Observaciones y límites de la auditoría

- **Fiabilidad histórica:** la tasa diaria de **93.3 %** quedó debajo de su objetivo de **95 %** en la ventana documentada. El incidente causante está registrado y declarado cerrado, y existen ejecuciones posteriores exitosas. Se recomienda conservar una evidencia externa de la recuperación automática; no se presenta como un nuevo incumplimiento sin tratamiento.
- **Cobertura heterogénea:** el pipeline alcanza **88.79 %** y supera su puerta de CI (**80 %**), pero la cobertura combinada de extractores, pipeline y laboratorio es **60 %**. Conviene priorizar pruebas directas de extractores y del orquestador, sin confundir los dos denominadores.
- **Una zona geográfica con clave nula:** `geo_zonas.csv`, celda `572_2109`; requiere confirmar la política para celdas sin municipio, pero no se probó impacto en los indicadores publicados.
- **Límites de verificación:** la auditoría se hizo en un entorno local, sobre una etiqueta histórica. No se inspeccionaron credenciales reales, configuración de cron-job.org ni todos los eventos remotos de GitHub Actions; el escaneo Gitleaks y pip-audit limita sus conclusiones a lo que esas herramientas pueden detectar.

## 7. Recomendaciones priorizadas

1. **Corregir AC-01:** reemplazar `use_container_width` y repetir la prueba del tablero.
2. **Fortalecer evidencia de fiabilidad:** enlazar ejecuciones automáticas o una bitácora que distinga claramente `schedule`, disparador externo y ejecución manual; actualizar la medición diaria sobre ventanas homogéneas.
3. **Mejorar cobertura de componentes periféricos:** agregar pruebas de extractores y del punto de entrada `pipeline/ejecutar.py`, conservando el umbral del 80 % del pipeline.
4. **Documentar la política para zonas geográficas sin municipio:** decidir si se excluyen, se conservan marcadas o requieren revisión de origen, sin inventar una asignación.

## 8. Conclusión

El Observatorio Antojo Colima presentó un pipeline reproducible en la copia auditada, con **50 pruebas aprobadas**, **88.79 %** de cobertura del pipeline, análisis estático sin errores, análisis de seguridad sin hallazgos detectados, integridad de **8/8** archivos de Bronce y trazabilidad de **4,503/4,503** filas de Oro. Su puerta de calidad separa registros inválidos en Cuarentena y supera el umbral del 98 % para las cuatro fuentes evaluadas. El tablero inicia con cinco pestañas y cero excepciones.

Se confirmó **un hallazgo menor de mantenimiento** (AC-01), relacionado con una API obsoleta de Streamlit. No se identificaron hallazgos críticos o mayores dentro del alcance comprobado. La fiabilidad histórica inferior a su meta quedó registrada como limitación con acción correctiva documentada; los casos de imputación y discrepancias geográficas no se trataron como defectos sin fundamento.

Esta auditoría se entrega para que el equipo auditado pueda revisar la evidencia, aplicar la recomendación y comunicar su cierre. La revisión del reporte recibido por **nuestro** equipo y su cierre de E3 se documentarán por separado.

## 9. Comandos de reproducción y evidencia

Todos los siguientes comandos se ejecutaron en el clon de `e2`, salvo el pipeline, que se ejecutó en un **segundo clon independiente** de la misma etiqueta.

```powershell
# Integridad del entorno y pruebas
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest tests/ -q --cov=pipeline --cov-report=term-missing --cov-fail-under=80
.\.venv\Scripts\python.exe -m pytest tests/ -q --cov=extractores --cov=pipeline --cov=laboratorio --cov-report=term-missing
.\.venv\Scripts\python.exe -m ruff check extractores pipeline laboratorio tablero tests --output-format concise

# Seguridad y linaje
gitleaks git --redact --verbose .
.\.venv\Scripts\python.exe -m pip_audit -r requirements.txt
.\.venv\Scripts\python.exe -m scripts.rastrear --verificar

# En el segundo clon de la misma etiqueta; regenera Plata y Oro
..\tdl-antojo-colima\.venv\Scripts\python.exe -m pipeline.ejecutar --verificar

# Referencias al parámetro obsoleto
Select-String -Path tablero\app.py -Pattern 'use_container_width'
```

Prueba del tablero (en el segundo clon, usando el entorno virtual instalado):

```powershell
@'
from streamlit.testing.v1 import AppTest
at = AppTest.from_file('tablero/app.py', default_timeout=30).run()
print('Errores:', len(at.exception))
print('Pestañas:', [t.label for t in at.tabs])
'@ | ..\tdl-antojo-colima\.venv\Scripts\python.exe -
```

**Archivos de respaldo consultados:** `.github/workflows/{captura,ci}.yml`, `pipeline/{ejecutar,geo}.py`, `tests/test_geo.py`, `calidad/{fiabilidad.md,incidentes.csv,iso25010.md,iso25012.md}`, `docs/etica-datos.md`, `docs/E2/ENTREGA.md`, `data/plata/reporte_geo.json` y archivos de `data/oro/`.
