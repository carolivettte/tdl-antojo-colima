# Optimización medida del pipeline · antes vs. después

Generado por `python -m scripts.reporte_optimizacion` a partir de las mediciones en `calidad/optimizacion/`. Ningún número de este documento se escribió a mano.

## 1. Qué se optimizó y por qué

**Punto de partida: la combinación ganadora del experimento de E2.** El experimento 2³ de E2 encontró que la mejor configuración del extractor es 4 procesos + `lxml` + CSV. El parser `lxml` se aplicó a la captura desde E2: es la diferencia entre las columnas *E1* y *Antes* de la sección 3, que bajó las filas mal leídas sin aviso de 8.5 % a 5.0 %. Los 4 procesos no se aplican a la captura en línea, porque el compromiso ético de E0 es una petición a la vez con pausa; se miden en laboratorio (última columna). En E3 se atacó lo que quedaba: los errores que `lxml` todavía dejaba pasar y el trabajo repetido.

Antes de optimizar se midió dónde se iba el tiempo y dónde aparecían errores (versión *antes*: commit `8d0d5a1`, el pipeline de E2 con el análisis multivariado de E3). De ahí salieron cuatro cambios (versión *después*: commit `68d5e15`):

| # | Problema medido | Cambio | Archivo |
|---|---|---|---|
| 1 | El 68.3 % de las capturas diarias del SNIIM (28 de 41) eran idénticas a la anterior: se guardaban y se volvían a validar igual | **Deduplicación por contenido**: antes de escribir, se compara el SHA-256 con la última fotografía; si es igual, no se escribe y la bitácora dice *sin cambios* | `extractores/bronce.py` |
| 2 | Aunque no llegara nada nuevo, el pipeline reconstruía plata y oro completos | **Corrida incremental**: una huella SHA-256 de todo lo que entra (bronce, código del pipeline y configuración); si no cambió, no se recalcula. Las librerías pesadas se importan solo si hay que reconstruir | `pipeline/ejecutar.py` |
| 3 | En páginas del SNIIM cortadas o con acentos mal codificados, el 5.0 % de las filas se guardaba incompleto **sin ningún aviso** | **Lectura robusta**: reparación de mojibake, localizar la tabla por su encabezado y detectar página truncada; si está truncada, se reintenta (hasta 3 veces) | `extractores/sniim.py` |
| 4 | El linaje y los perfiles se calculaban fila por fila | **Operaciones vectorizadas** por grupo | `pipeline/linaje.py`, `pipeline/multivariado.py` |

## 2. Resultados del pipeline (plata + oro)

Cada versión corrió en su propia copia (`git worktree`) con **el mismo bronce**, 5 veces por escenario, en orden aleatorio. Mediana de las corridas. Equipo: Windows-11-10.0.26200-SP0, 12 núcleos lógicos, Python 3.12.10, medido 2026-11-29 08:52 UTC.

| Escenario | Medida | Antes | Después | Cambio |
|---|---|---|---|---|
| Llega una captura con datos nuevos (reconstrucción completa) | Tiempo (s) | 8.06 | 7.64 | **−5.2 %** |
| | Memoria máxima (MB) | 250 | 252 | +0.5 % |
| | Corridas fallidas | 0 | 0 | — |
| La captura no trajo nada nuevo | Tiempo (s) | 8.15 | 0.54 | **−93.3 %** |
| | Memoria máxima (MB) | 251 | 34 | **−86.3 %** |
| | Corridas fallidas | 0 | 0 | — |
| Puerta de calidad | Registros en cuarentena | 3 | 3 | igual (los mismos errores de datos se siguen detectando) |

## 3. Resultados de la captura (lectura de páginas del SNIIM)

Banco de pruebas de 220 páginas con los defectos reales que se vieron en el SNIIM (celdas sin cierre, acentos mal codificados, páginas cortadas a la mitad), con el resultado correcto conocido. 5 repetición(es); equipo: Windows-11-10.0.26200-SP0, 12 núcleos lógicos, Python 3.12.10, medido 2026-11-29 08:46 UTC.

| Medida | E1 (`html.parser`) | Antes (E2, `lxml`) | **Después (E3, producción)** | Cambio antes → después | E3 con 4 procesos (solo laboratorio) |
|---|---|---|---|---|---|
| Tiempo (s) | 19.88 | 14.38 | 15.22 | +5.8 % | 7.52 |
| Memoria máxima (MB) | 198 | 196 | 212 | +8.1 % | 617 |
| Filas mal leídas **sin aviso** | 8.49 % | 5.00 % | 0.00 % | **-5.00 puntos** | 0.00 % |
| Filas detectadas y enviadas a reintento | 0.00 % | 0.00 % | 3.51 % | ahora se avisa | 3.51 % |
| Filas correctas | 91.50 % | 95.00 % | 96.49 % | — | 96.49 % |

La captura real descarga una página a la vez para no cargar al servidor del SNIIM, así que la columna de producción es la que cuenta. La de 4 procesos es la combinación ganadora del experimento de E2 y muestra lo que se ganaría al releer en lote el histórico ya descargado.

## 4. Deduplicación de bronce (sobre las capturas reales de E1 y E2)

| Medida | Sin deduplicar | Con deduplicación |
|---|---|---|
| Capturas diarias guardadas | 41 | 13 |
| Bytes escritos en bronce | 83,327 | 28,991 |
| Filas que llegan a la puerta de calidad | 664 | 232 |

## 5. La optimización no cambió los resultados

Se compararon las 11 tablas de oro de las dos versiones: 10 idénticas byte por byte, 1 iguales salvo el último decimal (perfiles_celdas.csv; diferencia menor a 1e-9 por el orden de las sumas al vectorizar) y 0 distintas.

## 6. Lectura honesta

- La mayor ganancia está en el caso más común: dos de cada tres capturas no traen nada nuevo, y ahora el pipeline lo detecta en una fracción de segundo y casi sin memoria.
- Leer bien una página cuesta un poco más: el extractor de E3 tarda +5.8 % y usa +8.1 % de memoria frente al de E2, porque repara acentos y revisa que la página esté completa. Lo aceptamos a propósito: a cambio, las filas mal leídas **sin aviso** bajaron a cero. Un dato incorrecto que nadie detecta es peor que una lectura unas décimas de segundo más lenta.
- Con 4 procesos la lectura en lote sería mucho más rápida, pero usa casi el triple de memoria y en la captura real no aplica (se descarga una página a la vez).
- Los tiempos dependen del equipo; los porcentajes de cambio son lo comparable.

**Cómo repetir la medición:**

```
python -m scripts.medir_optimizacion --antes 8d0d5a1 --despues HEAD --repeticiones 5
python -m laboratorio.optimizacion_captura
python -m scripts.reporte_optimizacion
```
