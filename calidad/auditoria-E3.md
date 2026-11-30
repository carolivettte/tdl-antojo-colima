# Auditoría E3 · cierre de hallazgos

> **AUDITORÍA CRUZADA EN E3.** El profesor Mónico indicó que todo lo relacionado con la auditoría cruzada se movía de E2 a E3 y que él subiría los formularios para llenarla. **Al 29 de noviembre no se subió ningún formulario**, así que la auditoría se hizo con lo que pide el PDF del proyecto: un reporte de hallazgos clasificados por severidad (crítico, mayor, menor), con su evidencia y recomendaciones, con ISO/IEC 25010 e ISO/IEC 25012. Por eso cada equipo auditó la versión entregada más reciente del otro (etiqueta `e2`).

Quality Lead E3: Carol Ivette Rodríguez Lepe. Mismo proceso que en E2 (ISO 9001 cláusula 9.2 e ISO/IEC 25040), mismos niveles de severidad (ver [auditoria-E2.md](auditoria-E2.md)): **Crítico** = datos incorrectos, datos personales o secretos expuestos, o un entregable obligatorio incumplido; **Mayor** = un requisito o característica no se cumple pero se puede detectar o rodear; **Menor** = claridad, documentación o mantenimiento.

**Regla de cierre:** un hallazgo solo pasa a *Cerrado* cuando hay un commit que lo corrige **y** una evidencia que se puede volver a correr (prueba, script o medición). Para el Sello TDL se exige **0 críticos abiertos**; `python -m scripts.sello` cuenta los hallazgos de este archivo.

---

## 1. Auditoría de nuestro sistema por otro equipo

| | |
|---|---|
| Equipo auditor | David Cuevas Farías · Nancy Haide Vázquez Ávalos, *Observatorio de Vivienda y Costos de Colima* |
| Versión auditada | Etiqueta `e2`, commit `a671c26` |
| Fecha del reporte | 29 de noviembre de 2026 |
| Reporte recibido | [auditoria-recibida-observatorio-vivienda.md](auditoria-recibida-observatorio-vivienda.md) (copia sin cambios del que nos entregaron) |
| Resultado | **0 críticos, 0 mayores, 1 menor** y 4 observaciones sin no conformidad |

### 1.1 Hallazgos recibidos y su cierre

| ID | Hallazgo recibido | Criterio | Severidad | Evidencia del auditor | Acción correctiva y commit | Evidencia del cierre | Estado |
|---|---|---|---|---|---|---|---|
| AC-01 | El tablero usa `use_container_width=True`, parámetro obsoleto en Streamlit 1.67.0; genera advertencias | ISO 25010 · Mantenibilidad | Menor | `tablero/app.py` (9 usos en `e2`); advertencias en `AppTest` | Los 14 usos actuales (9 de E2 y 5 de la pestaña Perfiles de E3) se cambiaron a `width="stretch"`; `tablero/requirements.txt` ahora pide `streamlit>=1.50`, que acepta ese parámetro. Commit `f32b394` | `Select-String -Path tablero\app.py -Pattern use_container_width` ya no encuentra nada; `AppTest` abre las **6 pestañas** con 0 excepciones y sin advertencias | Cerrado |

### 1.2 Observaciones del auditor (sin no conformidad) y qué hicimos

| # | Observación | Qué hicimos | Evidencia | Estado |
|---|---|---|---|---|
| O-1 | La tasa diaria histórica fue de 14/15 = 93.3 %, debajo del 95 %; conviene evidencia de quién dispara cada corrida | El incidente del 9 de noviembre está cerrado desde E2 con el disparador externo. En Actions, el nombre de cada corrida dice su origen (*programada*, *cron externo* o *manual*; `run-name` de `captura.yml`). En la ventana del Sello (los últimos 14 días) la disponibilidad es de 14 de 14 días | `data/bitacora/fiabilidad.json` → `ultimos_14_dias`; [fiabilidad.md](fiabilidad.md); pestaña Actions del repositorio | Atendida |
| O-2 | Cobertura heterogénea: 88.79 % en `pipeline` contra 60 % al sumar extractores y laboratorio; faltan pruebas del orquestador `pipeline/ejecutar.py` | Se agregaron 5 pruebas del orquestador (orden de los pasos, corrida incremental, `--forzar`, umbral de `--verificar` y tolerancia a falla del pronóstico): `pipeline/ejecutar.py` pasa de 31 % a 84 %. Con `extractores` y `pipeline` juntos la cobertura es de 76 % | `tests/test_ejecutar.py` (commit `ca7d932`); `pytest --cov=pipeline --cov=extractores` | Atendida |
| O-3 | Una zona de `geo_zonas.csv` (celda `572_2109`) sin `municipio_clave` | El centro de esa celda cae en el mar, frente a Manzanillo. **Política nueva:** si el centro de una celda no cae en ningún municipio, se le asigna el municipio donde está la mayoría de sus negocios (que sí caen dentro del Marco); no se inventa una clave. La celda quedó en Manzanillo (06007) | `pipeline/geo.py` (commit `ca7d932`); `geo_zonas.csv` con 0 claves vacías; dataset v1.0.1 | Cerrada |
| O-4 | Distinguir la fecha y la definición de cada métrica de fiabilidad | En E3 [fiabilidad.md](fiabilidad.md) separa la tasa de éxito, MTBF/MTTR con disponibilidad y la ventana de 14 días del Sello, cada una con su periodo | [fiabilidad.md](fiabilidad.md) | Atendida |

## 2. Auditoría que hicimos al otro equipo

**Reporte completo:** [auditoria-cruzada-observatorio-vivienda.md](auditoria-cruzada-observatorio-vivienda.md)

| | |
|---|---|
| Equipo auditado | David Cuevas Farías · Nancy Haide Vázquez Ávalos, *Observatorio de Vivienda y Costos de Colima* |
| Repositorio y versión | https://github.com/NancyHaideVazquez/trusted-data-lab · etiqueta `e2` (commit `6d18c5b`) |
| Fecha | 29 de noviembre de 2026 |
| Método | Los 11 puntos de la lista de verificación de E2 sobre una copia limpia: pruebas y cobertura, ruff, pip-audit, gitleaks sobre todo el historial, reproducción de E2, tablero en copia limpia, bitácora de capturas y reconstrucción de las 564 filas de oro desde bronce |
| Resultado | **0 críticos, 5 mayores, 5 menores** |

| ID | Hallazgo (resumen) | Severidad |
|---|---|---|
| AC-01 | El oro se quedó en la captura del 12 de noviembre: la captura automática no corre el pipeline y la trazabilidad apunta a dos archivos fijos | Mayor |
| AC-02 | La TIIE de noviembre se presenta como promedio mensual con solo 12 días de datos | Mayor |
| AC-03 | En una copia limpia el tablero no tiene su capa oro y hay dos productos oro distintos | Mayor |
| AC-04 | La disponibilidad del 100 % no cuenta las corridas que fallan; por días da 94.4 % | Mayor |
| AC-05 | La unión espacial siempre da 10 de 10 y no aporta información municipal | Mayor |
| AC-06 | Cobertura medida de 37 % frente al 65 % del README (en `main` ya es 64 %) | Menor |
| AC-07 | 21 errores de ruff fuera de las carpetas que revisa la CI | Menor |
| AC-08 | gitleaks y pip-audit no están en la CI | Menor |
| AC-09 | Hashes de bronce con rutas absolutas de una computadora; sin SHA-256 en los metadatos nuevos | Menor |
| AC-10 | Número de pruebas y estado de la etapa inconsistentes entre documentos | Menor |

**Fortalezas comprobadas:** las 564 filas de oro coinciden al 100 % con bronce; no hay secretos en ningún commit; pip-audit no encontró vulnerabilidades; 163 de 163 pruebas pasan; la reproducción de E2 corre sin tokens y el tablero advierte sus límites.

---

## 3. Cierre de los hallazgos de la autoauditoría de E2

| ID | Hallazgo (resumen) | Severidad | Estado | Evidencia del cierre |
|---|---|---|---|---|
| AP-01 | `html.parser` juntaba celdas sin `</td>` sin avisar | Mayor | Cerrado | Parser `lxml` desde E2; en E3 además se detectan páginas truncadas (AP-07) · `tests/test_extractores.py` |
| AP-02 | Faltaban los centros de salud públicos | Mayor | Cerrado | Defecto 22; 1,235 puntos de afluencia |
| AP-03 | Índice de zonas con sesgo de números pequeños | Mayor | Cerrado | Defecto 24; umbral de 3 puntos |
| AP-04 | Pestaña Competencia sin explicación | Menor | Cerrado | `scripts/iso25010.py`: todas las pestañas con texto |
| AP-05 | Hora de fin en `inicio_utc` del experimento | Menor | Cerrado | `laboratorio/experimento.py` |
| AP-06 | Filas del PSP que no se leían como CSV | Menor | Cerrado | Defecto 29; `scripts/retrospectiva_psp.py` lee los cuatro CSV sin error |

## 4. Autoauditoría E3

Hecha con los criterios de E2 más los de E3 (optimización, dataset publicado, reproducibilidad). Cada hallazgo también está en el registro PSP de defectos.

| ID | Hallazgo | Criterio | Severidad | Evidencia | Acción tomada | Estado |
|---|---|---|---|---|---|---|
| AP-07 | En páginas del SNIIM cortadas o con acentos mal codificados se guardaban filas incompletas **sin avisar** (5.0 % de las filas en el banco de pruebas) | ISO 25012 exactitud · ISO 25010 corrección funcional | Mayor | `calidad/optimizacion/captura_resumen.json` | Reparación de mojibake, detección de página truncada y 3 reintentos; errores silenciosos 5.0 % → 0 % | Cerrado |
| AP-08 | Bronce guardaba copias idénticas: 28 de 41 capturas diarias no traían nada nuevo | ISO 25010 eficiencia | Menor | `calidad/optimizacion/bronce_deduplicacion.json` | Deduplicación por SHA-256 antes de escribir | Cerrado |
| AP-09 | El pipeline reconstruía todo aunque no hubiera datos nuevos | ISO 25010 eficiencia | Menor | `calidad/optimizacion/pipeline_resumen.json` | Corrida incremental con huella de entrada | Cerrado |
| AP-10 | Un tercero no obtenía exactamente la misma `comparacion_modelos.csv` (Holt-Winters cambia en el último decimal entre versiones de bibliotecas) | Reproducibilidad (Sello TDL) | Mayor | `calidad/reproducibilidad.json` | Tolerancia relativa del 1 % solo en esa tabla, documentada en `scripts/reproducir.py`; paso de CI que falla si no se reproduce | Cerrado |
| AP-11 | `linaje.csv` y `perfiles_celdas.csv` publicados no coincidían con la reconstrucción | Reproducibilidad · ISO 25012 trazabilidad | Mayor | Defecto 47 | Oro regenerado con el código de E3; 12 de 12 tablas reproducidas | Cerrado |
| AP-12 | Nadie revisaba saltos anormales de precio antes de que el pronóstico los usara (en noviembre el tomate saladette subió 128 %) | ISO 25012 exactitud · observabilidad | Mayor | `calidad/observabilidad.md` | `scripts/observabilidad.py` en cada captura; el salto se verificó en las fuentes: es real, no un error | Cerrado |
| AP-13 | De E0 a E2 no se registraron estimaciones; la exactitud de estimación PSP no se podía medir | ISO 9001 9.1 seguimiento y medición | Menor | `calidad/retrospectiva-psp.md` §4 | `calidad/estimaciones.csv` desde E3; la brecha se declara | Cerrado para E3 (la brecha histórica no se puede corregir) |

**Resultado de la autoauditoría E3:** 7 hallazgos (5 mayores, 2 menores), **0 críticos**; todos cerrados con evidencia.
