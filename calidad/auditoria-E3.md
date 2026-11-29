# Auditoría E3 · cierre de hallazgos

> **AUDITORÍA CRUZADA EN E3.** El profesor Mónico indicó que todo lo relacionado con la auditoría cruzada se movía de E2 a E3 y que él subiría los formularios para llenarla. **Al 29 de noviembre no se subió ningún formulario**, así que la auditoría se hizo con lo que pide el PDF del proyecto: un reporte de hallazgos clasificados por severidad (crítico, mayor, menor), con su evidencia y recomendaciones, con ISO/IEC 25010 e ISO/IEC 25012. Por eso cada equipo auditó la versión entregada más reciente del otro (etiqueta `e2`).

Quality Lead E3: Carol Ivette Rodríguez Lepe. Mismo proceso que en E2 (ISO 9001 cláusula 9.2 e ISO/IEC 25040), mismos niveles de severidad (ver [auditoria-E2.md](auditoria-E2.md)): **Crítico** = datos incorrectos, datos personales o secretos expuestos, o un entregable obligatorio incumplido; **Mayor** = un requisito o característica no se cumple pero se puede detectar o rodear; **Menor** = claridad, documentación o mantenimiento.

**Regla de cierre:** un hallazgo solo pasa a *Cerrado* cuando hay un commit que lo corrige **y** una evidencia que se puede volver a correr (prueba, script o medición). Para el Sello TDL se exige **0 críticos abiertos**; `python -m scripts.sello` cuenta los hallazgos de este archivo.

---

## 1. Auditoría de nuestro sistema por otro equipo

*Versión auditada:* etiqueta `e2` · *Estado:* **esperando el reporte del equipo que nos audita**

Cada hallazgo que nos entreguen se copia a esta tabla con su acción correctiva, el commit, la evidencia y su estado. Ningún hallazgo **Crítico** puede quedar abierto al crear la etiqueta `e3`.

| ID | Hallazgo recibido | Criterio | Severidad | Evidencia del auditor | Acción correctiva y commit | Evidencia del cierre | Estado |
|---|---|---|---|---|---|---|---|
| | *(se llena al recibir su reporte)* | | | | | | |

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
| AP-08 | Bronce guardaba copias idénticas: 26 de 38 capturas diarias no traían nada nuevo | ISO 25010 eficiencia | Menor | `calidad/optimizacion/bronce_deduplicacion.json` | Deduplicación por SHA-256 antes de escribir | Cerrado |
| AP-09 | El pipeline reconstruía todo aunque no hubiera datos nuevos | ISO 25010 eficiencia | Menor | `calidad/optimizacion/pipeline_resumen.json` | Corrida incremental con huella de entrada | Cerrado |
| AP-10 | Un tercero no obtenía exactamente la misma `comparacion_modelos.csv` (Holt-Winters cambia en el último decimal entre versiones de bibliotecas) | Reproducibilidad (Sello TDL) | Mayor | `calidad/reproducibilidad.json` | Tolerancia relativa del 1 % solo en esa tabla, documentada en `scripts/reproducir.py`; paso de CI que falla si no se reproduce | Cerrado |
| AP-11 | `linaje.csv` y `perfiles_celdas.csv` publicados no coincidían con la reconstrucción | Reproducibilidad · ISO 25012 trazabilidad | Mayor | Defecto 47 | Oro regenerado con el código de E3; 12 de 12 tablas reproducidas | Cerrado |
| AP-12 | Nadie revisaba saltos anormales de precio antes de que el pronóstico los usara (en noviembre el tomate saladette subió 128 %) | ISO 25012 exactitud · observabilidad | Mayor | `calidad/observabilidad.md` | `scripts/observabilidad.py` en cada captura; el salto se verificó en las fuentes: es real, no un error | Cerrado |
| AP-13 | De E0 a E2 no se registraron estimaciones; la exactitud de estimación PSP no se podía medir | ISO 9001 9.1 seguimiento y medición | Menor | `calidad/retrospectiva-psp.md` §4 | `calidad/estimaciones.csv` desde E3; la brecha se declara | Cerrado para E3 (la brecha histórica no se puede corregir) |

**Resultado de la autoauditoría E3:** 7 hallazgos (5 mayores, 2 menores), **0 críticos**; todos cerrados con evidencia.
