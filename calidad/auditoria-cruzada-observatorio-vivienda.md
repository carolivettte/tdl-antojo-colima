# Reporte de auditoría cruzada · Observatorio de Vivienda y Costos de Colima

| | |
|---|---|
| **Equipo auditado** | David Cuevas Farías · Nancy Haide Vázquez Ávalos |
| **Repositorio** | https://github.com/NancyHaideVazquez/trusted-data-lab |
| **Versión auditada** | Etiqueta `e2` (misma que `e2-v2`), commit `6d18c5b` del 24 de noviembre de 2026 |
| **Equipo auditor** | Carol Ivette Rodríguez Lepe · Avlix Eduardo Jiménez Cuevas (Observatorio Antojo Colima) |
| **Fecha** | 29 de noviembre de 2026 |
| **Normas** | ISO/IEC 25010 (calidad del producto) e ISO/IEC 25012 (calidad de los datos) |

**Por qué la etiqueta `e2`.** El PDF del proyecto pide auditar el estado de E1. La auditoría cruzada se movió a E3 por indicación del profesor Mónico, y por eso se auditó la versión entregada más reciente.

## 1. Cómo se auditó

Todo se hizo sobre una copia limpia del repositorio, sin tokens y sin modificar nada del equipo auditado. Los comandos se pueden repetir.

| # | Norma y característica | Qué se hizo |
|---|---|---|
| 1 | 25010 · Adecuación funcional | Se corrieron sus pruebas y los comandos de reproducción de E2 del README (`src.ejecutar_integracion`, `src.ejecutar_oro_e2`, `src.union_espacial`) y `pipeline.ejecutar_pipeline` |
| 2 | 25010 · Eficiencia de desempeño | Se midió la duración de cada comando de reproducción |
| 3 | 25010 · Compatibilidad | Se leyó la capa oro con pandas y se revisaron columnas, tipos y codificación |
| 4 | 25010 · Capacidad de interacción | Se abrió el tablero con `streamlit.testing` en la copia limpia y después de regenerar los datos |
| 5 | 25010 · Fiabilidad | Se recalculó la disponibilidad con su bitácora `logs/capturas.csv`, por día |
| 6 | 25010 · Seguridad | `gitleaks git` 8.21.2 sobre **todo el historial**; `pip-audit -r requirements.txt`; revisión de cómo viajan los tokens |
| 7 | 25010 · Mantenibilidad | `pytest --cov=src`; `ruff check .`; revisión de `calidad-e1.yml` |
| 8 | 25010 · Portabilidad | Instalación desde cero con su `requirements.txt` (Python 3.13; ellos declaran 3.11 y 3.12); búsqueda de rutas fijas |
| 9 | 25012 · Exactitud, completitud y consistencia | Se reconstruyeron las **564 filas de oro** directamente desde los JSON de bronce (INEGI 910402 y Banxico SF43783) y se compararon valor por valor; se buscaron vacíos, duplicados y huecos de periodos |
| 10 | 25012 · Credibilidad, actualidad y trazabilidad | Se siguió `archivo_origen` de cada fila hasta bronce y se comparó con las capturas más recientes |
| 11 | 25012 · Confidencialidad | Se buscaron correos, teléfonos y nombres en documentos, datos y bitácoras |

## 2. Fortalezas comprobadas

- **Los datos de oro son exactos.** Las 183 filas de INEGI y las 381 de Banxico, recalculadas por nosotros desde bronce, coinciden al 100 %. No hay valores vacíos, duplicados ni meses faltantes.
- **No hay secretos.** gitleaks no encontró fugas en ningún commit del historial. El token de Banxico viaja en un encabezado y no en la URL, y en los metadatos de bronce la URL de INEGI aparece con el token como `[PROTEGIDO]`.
- **Dependencias limpias.** pip-audit no encontró vulnerabilidades conocidas en lo que resuelve su `requirements.txt`.
- **Las pruebas pasan.** 163 de 163 pruebas en 23 s y ruff limpio en `src`, `tests` y `tablero`.
- **Reproducción rápida y sin tokens.** Los tres comandos de E2 regeneran plata, oro y la unión espacial en menos de 1 s cada uno.
- **El tablero es honesto con sus límites.** Abre sin excepciones, tiene 4 pestañas y advierte que las series son nacionales y que los puntos del mapa no son viviendas.
- **Sin datos personales.** La entrevista de E0 se describe por perfil, sin nombre ni contacto.

## 3. Hallazgos

Severidades: **Crítico** = datos incorrectos, datos personales o secretos expuestos, o un entregable obligatorio incumplido. **Mayor** = un requisito o característica no se cumple, pero se puede detectar o rodear. **Menor** = claridad, documentación o mantenimiento.

| ID | Hallazgo | Norma y característica | Severidad | Evidencia | Recomendación |
|---|---|---|---|---|---|
| AC-01 | La capa oro se quedó en la captura del 12 de noviembre. La captura automática guarda bronce, pero no corre el pipeline, y la trazabilidad apunta a **dos archivos fijos en el código**. Las capturas del 13 al 24 de noviembre (más de 60 archivos) nunca llegan a oro. | 25012 · Actualidad y trazabilidad | Mayor | `src/trazabilidad.py`: `RUTAS_BRONCE` con dos rutas escritas a mano. Las 564 filas de oro tienen solo 2 valores distintos de `archivo_origen`. En `captura.yml` solo hay `git add -A data/bronce logs/capturas.csv`. | Agregar al workflow de captura un paso que corra el pipeline y guarde plata y oro. Calcular `archivo_origen` a partir del archivo que realmente se leyó (el más reciente de cada serie), no de una constante. |
| AC-02 | El valor de noviembre de 2026 de la TIIE se publica como "promedio mensual", pero solo promedia del 1 al 12 de noviembre. Nada indica que el mes está incompleto. | 25012 · Exactitud y credibilidad | Mayor | Último dato de bronce: `{'fecha': '12/11/2026'}` en `SF43783_historico_130116_…json`. Fila de oro: `2026-11, banxico, SF43783, …, promedio mensual`. | Excluir el mes en curso o agregar una columna como `dias_con_dato` o `mes_completo`, y advertirlo en el tablero. |
| AC-03 | En una copia limpia de `e2` el tablero muestra **"Capa Oro E2 no disponible"**. El oro que usa el tablero (`indicadores_mensuales_e2.csv`) no está versionado porque `.gitignore` excluye `data/oro/**`, aunque el README dice que los archivos están versionados. Además hay **dos productos oro** que se generan por caminos distintos (`indicadores_mensuales.csv` desde `pipeline.ejecutar_pipeline` e `indicadores_mensuales_e2.csv` desde `src.ejecutar_oro_e2`). | 25010 · Portabilidad y adecuación funcional | Mayor | `git ls-files data/oro` en `e2`: solo `indicadores_mensuales.csv`. `tablero/app.py` línea 14: `RUTA_ORO = …indicadores_mensuales_e2.csv`. Advertencia al abrir el tablero en la copia limpia. | Un solo comando que vaya de bronce a oro y un solo oro oficial. Versionar ese oro (o generarlo en CI) y que el tablero lea siempre ese archivo. |
| AC-04 | La disponibilidad se reporta como 100 % (106 de 106), pero solo cuenta las filas que llegaron a la bitácora. Una corrida que falla antes de registrar (por ejemplo, en "Verificar configuración", que sale con `exit 1`) no deja fila, y el **9 de noviembre no hay ninguna captura**. El README dice que la captura corre cada 5 minutos, pero la bitácora muestra de 2 a 10 filas por día. | 25010 · Fiabilidad | Mayor | `logs/capturas.csv`: del 7 al 24 de noviembre hay 18 días, 17 con captura y 0 filas con `exito = 0`. Por días: 17 / 18 = **94.4 %**, debajo de la meta de 95 %. `docs/E2/calidad/iso25010.md` §6.5. | Medir contra las corridas esperadas por el horario (o el historial de Actions), registrar también las corridas que fallan y calcular MTBF y MTTR por día. Si GitHub no respeta el cron de 5 minutos, usar un horario realista. |
| AC-05 | La unión espacial de E2 siempre da 10 de 10, porque los puntos se generan a partir de los mismos polígonos con los que se unen. Las series económicas son nacionales, así que la fuente geoespacial todavía no aporta información por municipio a la pregunta del observatorio (diferencias entre Colima, Villa de Álvarez y otras zonas). El equipo declara esta limitación, y eso está bien. | 25010 · Adecuación funcional · 25012 · Credibilidad | Mayor | `src/union_espacial.py` y `data/reportes/union_espacial_municipios_e2.csv`: 10 asignaciones correctas de 10 posibles. `cobertura = nacional` en las 564 filas de oro. | Unir una variable municipal real. Los indicadores de vivienda del Censo 2020 que ya están en su propuesta de E0 (1003000011, 1003000017 a 1003000019) servirían para comparar municipios en el mapa. |
| AC-06 | Cobertura de pruebas en `e2`: **37 %** de `src`. El README dice "131 pruebas aprobadas y 65 % de cobertura" (dato de E1, con menos código), mientras su propio `iso25010.md` reporta 36.40 %. La CI no exige un mínimo. | 25010 · Mantenibilidad · 25012 · Credibilidad | Menor | `pytest --cov=src` en `e2`: 2,328 instrucciones, 1,477 sin cubrir, 37 %. README, sección "Integración continua de calidad". | Actualizar el README con el valor medido y agregar `--cov-fail-under=60` a `calidad-e1.yml`. En `main` (trabajo de E3) ya medimos **64 %** de `src`, así que al etiquetar `e3` esto quedaría cerrado si se documenta. |
| AC-07 | La CI corre ruff solo sobre `src`, `tests` y `tablero`. `ruff check .` encuentra **21 errores** en `extractores/`, `pipeline/`, `verificar_fuentes.py` y `probar_inegi_mensual.py`. `probar_inegi_mensual.py` está duplicado en la raíz y en `extractores/`. | 25010 · Mantenibilidad | Menor | Salida de `ruff check . --output-format concise`. `.github/workflows/calidad-e1.yml`. | Correr ruff sobre todo el repositorio en CI y eliminar el script duplicado. |
| AC-08 | gitleaks y pip-audit se corren a mano y no están en la CI. Su `iso25010.md` califica Seguridad como "Parcial, escaneo pendiente". Nuestro escaneo salió limpio (ver Fortalezas), pero no se repite en cada cambio. | 25010 · Seguridad | Menor | `calidad-e1.yml` no tiene esos pasos. `docs/E2/calidad/iso25010.md` línea 723. | Agregar `gitleaks/gitleaks-action` y `pip-audit -r requirements.txt` como pasos de la CI. |
| AC-09 | `docs/E1/hashes_bronce_inicial.csv` guarda rutas absolutas de una computadora (`C:\Users\Administrador\Documents\…`) y solo cubre 28 archivos de E1. Los archivos de bronce más recientes no tienen su SHA-256 en los metadatos. El sufijo del nombre (`…_754519eb.json`) no es el hash del contenido. | 25012 · Trazabilidad · 25010 · Portabilidad | Menor | El archivo citado. Un SHA-256 recalculado del JSON de Banxico empieza con `9cbefe78`. | Guardar el SHA-256 en los metadatos de cada captura con ruta relativa al repositorio, y verificarlo al construir oro. |
| AC-10 | Hay cifras y estados inconsistentes entre documentos: 131 pruebas (README E1), 145 (ENTREGA E2) y 163 (README E2, que es el medido). El README todavía dice que no se ha creado la etiqueta `e1` y que la etapa actual es "cierre de E2". | 25012 · Credibilidad de la documentación | Menor | `README.md` y `docs/E2/ENTREGA.md`. | Generar los números de README y ENTREGA con un script, o revisarlos al cerrar cada etapa. |

## 4. Resumen

| Severidad | Hallazgos |
|---|---|
| Crítico | **0** |
| Mayor | 5 (AC-01 a AC-05) |
| Menor | 5 (AC-06 a AC-10) |

**Conclusión.** Los datos que publica el observatorio son exactos y el repositorio no expone secretos ni datos personales, así que no encontramos ningún hallazgo crítico. Los problemas principales están en la **actualidad** (oro congelado al 12 de noviembre y un mes incompleto presentado como completo), en la **portabilidad** del tablero en una copia limpia y en la **medición de fiabilidad**, que hoy no puede detectar fallas. Atender AC-01 y AC-03 juntos (un solo pipeline de bronce a oro que corra en cada captura) cierra la mayor parte.

## 5. Cómo repetir esta auditoría

```bash
git clone https://github.com/NancyHaideVazquez/trusted-data-lab && cd trusted-data-lab && git checkout e2
python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
python -m pytest -q --cov=src
python -m ruff check . --output-format concise
pip-audit -r requirements.txt
gitleaks git -v --redact .
python -m src.ejecutar_integracion && python -m src.ejecutar_oro_e2 && python -m src.union_espacial
python -m pipeline.ejecutar_pipeline
```
