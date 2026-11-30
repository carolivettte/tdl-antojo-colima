# Entrega E3 · Observatorio Antojo Colima

*Mapa multivariado, optimización, dataset publicado y Sello TDL*

Equipo: Carol Ivette Rodríguez Lepe · Avlix Eduardo Jiménez Cuevas · Etiqueta: `e3` · Repositorio: https://github.com/carolivettte/tdl-antojo-colima · Tablero: https://tdl-antojo-colima.streamlit.app/ · Quality Lead E3: Carol

> **Auditoría cruzada.** El profesor Mónico la movió de E2 a E3 y dijo que subiría formularios, pero no subió ninguno. La hicimos con lo que pide el PDF: un reporte de hallazgos con severidad, evidencia y recomendación, bajo ISO/IEC 25010 y 25012, con el equipo del *Observatorio de Vivienda y Costos de Colima*. **Nos auditaron** la etiqueta `e2`: 0 críticos, 0 mayores y 1 menor, que ya está cerrado ([reporte recibido](../../calidad/auditoria-recibida-observatorio-vivienda.md), [cierre](../../calidad/auditoria-E3.md)). **Los auditamos** en su etiqueta `e2`: 0 críticos, 5 mayores y 5 menores ([nuestro reporte](../../calidad/auditoria-cruzada-observatorio-vivienda.md)).

## Resumen en tres líneas

1. **Mapa de perfiles de competencia:** 219 zonas de 1 km con 7 variables. Dos componentes, **Centralidad comercial** y **Antojo de barrio**, explican el 61.8 % de la varianza. La MANOVA (Pillai = 0.319; p = 0.0004 por permutaciones, porque la normalidad se rechaza) confirma que los cinco grupos de municipios tienen perfiles distintos. Todo está en la nueva pestaña **Perfiles** del tablero.
2. **Optimización medida:** cuando una captura no trae nada nuevo (dos de cada tres), el pipeline tarda **93.3 % menos** (de 8.1 s a 0.5 s) y usa **86.3 % menos memoria**. La reconstrucción completa es **5.2 % más rápida**, y las filas mal leídas **sin aviso** bajaron de 5.0 % a **0 %**. El oro es igual antes y después.
3. **Dataset publicado y Sello TDL:** 12 tablas de oro con licencia **CC BY 4.0**, datasheet, `datapackage.json` y sumas SHA-256 en un Release de GitHub. Se cumplen los **6 de 6** criterios del Sello: disponibilidad 100 % en 14 días, completitud 100 %, cobertura 86.2 %, 0 secretos, 0 críticos abiertos y reproducible por un tercero en la CI.

## Cómo se cumple "terminado"

| Condición del proyecto | Evidencia |
|---|---|
| El tablero muestra el mapa de PCA interpretado | Pestaña **Perfiles**: plano PCA por cuadrantes, centroides por municipio, mapa de zonas, recomendación por perfil y resultado de la MANOVA · [pipeline/multivariado.py](../../pipeline/multivariado.py) en cada corrida |
| Hallazgos críticos de auditoría cerrados | [auditoria-E3.md](../../calidad/auditoria-E3.md): 0 críticos. Está cerrado el único hallazgo que nos levantó el otro equipo (AC-01, menor) y se atendieron sus 4 observaciones; los 6 hallazgos de E2 y los 7 de la autoauditoría E3 también están cerrados con evidencia |
| Evidencia del Sello completa | [sello-tdl.md](../../calidad/sello-tdl.md), generado por `python -m scripts.sello` con valores medidos |

## Lista del docente (Ingeniería de Datos)

| Entregable | Dónde está |
|---|---|
| 1. Optimización medida: antes contra después en tiempo, memoria y errores | [docs/E3/optimizacion.md](optimizacion.md) (generado de [calidad/optimizacion/](../../calidad/optimizacion/)) · `scripts/medir_optimizacion.py`, `laboratorio/optimizacion_captura.py` |
| 2. Dataset con licencia abierta y datasheet | [Release `dataset-v1.0.1`](https://github.com/carolivettte/tdl-antojo-colima/releases/tag/dataset-v1.0.1) (la v1.0.0 se conserva) · [datasheet.md](datasheet.md) · [LICENSE-DATOS.md](../../LICENSE-DATOS.md) · [CITATION.cff](../../CITATION.cff) · `python -m scripts.publicar_dataset` |
| 3. Ficha y relatoría | Esta ficha · [docs/relatoria-E3.md](../relatoria-E3.md) |
| Etiqueta `e3` y formulario | Etiqueta `e3` en `main`, registrada en el formulario oficial |

## Ingeniería de Datos (rúbrica)

| Criterio | Evidencia | Nota del equipo |
|---|---|---|
| Optimización medida (50) | [optimizacion.md](optimizacion.md) | **Combinación ganadora del experimento de E2:** el parser `lxml` está en producción desde E2; los 4 procesos no se aplican a la captura en línea por el compromiso ético de una petición a la vez, pero se miden en laboratorio. Se midió antes de cambiar. Hay 4 cambios: deduplicación de bronce por SHA-256 (28 de 41 capturas eran idénticas), corrida incremental con huella de entrada, lectura robusta del SNIIM y operaciones vectorizadas. Cada versión se corre en su propio `git worktree` con el mismo bronce, en orden aleatorio, midiendo tiempo, memoria máxima (psutil), fallos y cuarentena. **Errores:** las filas mal leídas sin aviso pasan de 5.0 % a 0 %. **Calidad:** las tablas de oro son iguales en las dos versiones. **Lo que empeoró, dicho:** el extractor robusto tarda 5.8 % más por página y usa 8.1 % más memoria. Lo aceptamos a cambio de no guardar datos equivocados. |
| Dataset publicado (40) | [datasheet.md](datasheet.md) · `antojo-colima-dataset-v1.0.1.zip` en el [Release](https://github.com/carolivettte/tdl-antojo-colima/releases/tag/dataset-v1.0.1) | Datasheet con las 7 secciones de Gebru et al. (motivación, composición, recolección, preprocesamiento, usos recomendados y no recomendados, distribución, mantenimiento). Incluye licencia CC BY 4.0 con la atribución que piden INEGI y SNIIM, `datapackage.json` (Frictionless) con cada columna descrita, sumas SHA-256 y cita. El script de publicación se niega a empaquetar si hay columnas personales, columnas sin descripción o linaje roto. |
| Relatoría (10) | [relatoria-E3.md](../relatoria-E3.md) | |

## Análisis Estadístico (rúbrica)

Cuaderno: [laboratorio/E3_multivariado.ipynb](../../laboratorio/E3_multivariado.ipynb) · Código: [pipeline/multivariado.py](../../pipeline/multivariado.py) · Pruebas: [tests/test_multivariado.py](../../tests/test_multivariado.py)

| Criterio | Evidencia | Nota del equipo |
|---|---|---|
| Matriz y normalidad multivariada (15) | Cuaderno §1 y §2 | **Unidad:** celda de 1 km con al menos 5 negocios (219 celdas); con solo 10 municipios no habría grados de libertad. **7 variables:** log negocios, % micro, log distancia al competidor, diversidad de giros (Shannon), log afluencia, % semifijos y % taquerías. Se muestran las matrices S y R. **Mardia:** asimetría p = 3e-270 y curtosis b₂ = 122.9 contra 63 esperada. **Henze-Zirkler:** HZ = 3.87, p ≈ 0. En el **Q-Q de Mahalanobis** hay 9 atípicas con d² > χ²₀.₉₉₉. La normalidad se rechaza aun transformando y sin atípicas, y eso decide la MANOVA. |
| PCA (35) | Cuaderno §3 | Variables **estandarizadas** (escalas muy distintas), PCA sobre R. Por Kaiser y por el codo quedan 2 componentes con 61.8 %. **PC1 Centralidad comercial** (negocios 0.91, afluencia 0.87, diversidad 0.81) y **PC2 Antojo de barrio** (% micro 0.84, % taquerías 0.80, distancia al competidor 0.61). Hay comunalidades, biplot interpretado y regla de signo fija para que los nombres no se inviertan entre corridas. |
| MANOVA (25) | Cuaderno §4 | 5 grupos de municipios. **Wilks Λ = 0.711** (F = 2.66) y **Pillai V = 0.319** (F = 2.61), los dos con p < 0.0001. **Supuestos:** M de Box rechaza la igualdad de covarianzas (p = 2e-34) y la normalidad se rechaza, por eso se usa Pillai (el más robusto) y se confirma con **4,999 permutaciones (p = 0.0004)**. La independencia espacial se declara como límite. **Contra 7 ANOVA:** se tendría 30.2 % de probabilidad de al menos un falso positivo; con Bonferroni solo quedan negocios y diversidad. La MANOVA además usa la correlación entre variables. |
| Mapa en tablero (15) | Pestaña **Perfiles** | El taquero elige municipios y ve su zona en el plano y en el mapa, con la recomendación de cada cuadrante (por ejemplo, centralidad baja y antojo alto: barrio con demanda de antojo y poca competencia formal). |
| Relatoría (10) | [relatoria-E3.md](../relatoria-E3.md) | |

## Calidad en los Sistemas de Información (rúbrica)

| Criterio | Evidencia | Nota del equipo |
|---|---|---|
| Cierre de auditoría (30) | [auditoria-E3.md](../../calidad/auditoria-E3.md) · [reporte recibido](../../calidad/auditoria-recibida-observatorio-vivienda.md) | **0 críticos abiertos.** El otro equipo nos levantó 1 hallazgo menor (AC-01, parámetro obsoleto de Streamlit). Se cerró: se reemplazaron los 14 usos y el tablero abre sus 6 pestañas sin advertencias. También atendimos sus 4 observaciones: 5 pruebas nuevas del orquestador (`pipeline/ejecutar.py` pasa de 31 % a 84 %), una política para celdas cuyo centro cae en el mar (la celda `572_2109` quedó en Manzanillo), la ventana de 14 días de fiabilidad y el origen de cada corrida. Además, los 6 hallazgos de E2 y los 7 de la autoauditoría E3 (5 mayores, 2 menores) están cerrados con commit y evidencia. |
| MoProSoft y CMMI (25) | [modelos-proceso.md](../../calidad/modelos-proceso.md) | MoProSoft proceso por proceso (DIR, GES y OPE): global nivel 1, con OPE.1, OPE.2 y GES.1 en nivel 2. CMMI V3.0 con 11 áreas, incluidas Data Quality y Data Management. Brechas concretas por proceso y las 3 prioritarias. Tabla comparativa de ISO 9001, MoProSoft, SPICE/ISO 33000, CMMI y PSP/TSP. |
| Retrospectiva PSP (25) | [retrospectiva-psp.md](../../calidad/retrospectiva-psp.md) · `python -m scripts.retrospectiva_psp` | Con los registros propios de E0 a E3 (71 defectos): horas por fase, defectos inyectados y eliminados por fase, rendimiento de revisión por persona y entrega (cayó hasta E2 y se recuperó en E3) y minutos por corrección. **Exactitud de estimación:** error medio absoluto de 26 % (Carol) y 29 % (Avlix); la brecha de E0 a E2 se declara. Incluye plan de mejora con metas. |
| Tendencia (10) | [tendencia-observabilidad.md](../../calidad/tendencia-observabilidad.md) · [observabilidad.md](../../calidad/observabilidad.md) | **Observabilidad de datos (DataOps).** Los 5 pilares (frescura, volumen, esquema, distribución y linaje) se miden en cada captura. En la primera corrida detectó la subida de 128 % del tomate saladette; se verificó en bronce que es un cambio real del mercado. |
| Sello TDL | [sello-tdl.md](../../calidad/sello-tdl.md) | 6 de 6 criterios con valor medido y enlace a la evidencia. La reproducibilidad es un paso de la CI que reconstruye oro desde bronce en una copia limpia y lo compara. |
| Relatoría (10) | [relatoria-E3.md](../relatoria-E3.md) | |

## Cómo verificarlo (un tercero, desde cero)

```
git clone https://github.com/carolivettte/tdl-antojo-colima && cd tdl-antojo-colima && git checkout e3
pip install -r requirements.txt
python -m pytest --cov=pipeline -q          # pruebas
python -m scripts.reproducir                # reconstruye oro desde bronce y lo compara
python -m scripts.sello                     # criterios del Sello
```

## Relatoría

[docs/relatoria-E3.md](../relatoria-E3.md)

## Issues de la entrega anterior

La E2 se calificó con 100 y los docentes no dejaron issues abiertos. Lo pendiente de E2 y lo que nos señaló la auditoría cruzada se cerró así:

| Pendiente | Cómo se cerró | Commit |
|---|---|---|
| Auditoría cruzada movida de E2 a E3 | Reporte hecho al otro equipo y reporte recibido de ellos, con el formato del PDF | `1e9f835`, `ca7d932` |
| AC-01: parámetro obsoleto de Streamlit en el tablero | 14 usos cambiados a `width="stretch"`; el tablero abre sin advertencias | `f32b394` |
| Observaciones del auditor: pruebas del orquestador, celda sin municipio, fiabilidad | 5 pruebas nuevas de `pipeline/ejecutar.py`, regla para celdas en el mar y ventana de 14 días | `ca7d932` |
| Hallazgos AP-01 a AP-06 de la autoauditoría E2 | Todos cerrados con evidencia ([auditoria-E3.md §3](../../calidad/auditoria-E3.md)) | E2 y `1e9f835` |

## Uso de IA

Usamos un asistente de IA (Claude) como apoyo para depurar errores de código y revisar la redacción de algunos documentos. El análisis, las mediciones y las decisiones son del equipo.
