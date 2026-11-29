# Optimización medida del pipeline · antes vs. después

Generado por `python -m scripts.reporte_optimizacion` a partir de las mediciones en `calidad/optimizacion/`. Ningún número de este documento se escribió a mano.

## 1. Qué se optimizó y por qué

Antes de optimizar se midió dónde se iba el tiempo y dónde aparecían errores (versión *antes*: commit `52f1025`, el pipeline de E2 con el análisis multivariado de E3). De ahí salieron cuatro cambios (versión *después*: commit `334839c`):

| # | Problema medido | Cambio | Archivo |
|---|---|---|---|
| 1 | El 68.4 % de las capturas diarias del SNIIM (26 de 38) eran idénticas a la anterior: se guardaban y se volvían a validar igual | **Deduplicación por contenido**: antes de escribir, se compara el SHA-256 con la última fotografía; si es igual, no se escribe y la bitácora dice *sin cambios* | `extractores/bronce.py` |
| 2 | Aunque no llegara nada nuevo, el pipeline reconstruía plata y oro completos | **Corrida incremental**: una huella SHA-256 de todo lo que entra (bronce, código del pipeline y configuración); si no cambió, no se recalcula. Las librerías pesadas se importan solo si hay que reconstruir | `pipeline/ejecutar.py` |
| 3 | En páginas del SNIIM cortadas o con acentos mal codificados, el 5.0 % de las filas se guardaba incompleto **sin ningún aviso** | **Lectura robusta**: reparación de mojibake, localizar la tabla por su encabezado y detectar página truncada; si está truncada, se reintenta (hasta 3 veces) | `extractores/sniim.py` |
| 4 | El linaje y los perfiles se calculaban fila por fila | **Operaciones vectorizadas** por grupo | `pipeline/linaje.py`, `pipeline/multivariado.py` |

## 2. Resultados del pipeline (plata + oro)

Cada versión corrió en su propia copia (`git worktree`) con **el mismo bronce**, 3 veces por escenario, en orden aleatorio. Mediana de las corridas. Equipo: equipo no registrado.

| Escenario | Medida | Antes | Después | Cambio |
|---|---|---|---|---|
| Llega una captura con datos nuevos (reconstrucción completa) | Tiempo (s) | 3.85 | 3.04 | **−21.0 %** |
| | Memoria máxima (MB) | 329 | 334 | +1.3 % |
| | Corridas fallidas | 0 | 0 | — |
| La captura no trajo nada nuevo | Tiempo (s) | 3.35 | 0.15 | **−95.6 %** |
| | Memoria máxima (MB) | 332 | 33 | **−90.2 %** |
| | Corridas fallidas | 0 | 0 | — |
| Puerta de calidad | Registros en cuarentena | 3 | 3 | igual (los mismos errores de datos se siguen detectando) |

## 3. Resultados de la captura (lectura de páginas del SNIIM)

Banco de pruebas de 220 páginas con los defectos reales que se vieron en el SNIIM (celdas sin cierre, acentos mal codificados, páginas cortadas a la mitad), con el resultado correcto conocido. 3 repetición(es); equipo: Linux-6.18.44-fc-v880-x86_64-with-glibc2.39, 2 núcleos lógicos, Python 3.13.18, medido 2026-11-27 20:00 UTC.

| Medida | E1 (`html.parser`) | Antes (E2, `lxml`) | **Después (E3, producción)** | Cambio antes → después | E3 con 4 procesos (solo laboratorio) |
|---|---|---|---|---|---|
| Tiempo (s) | 10.26 | 7.38 | 8.10 | +9.8 % | 4.61 |
| Memoria máxima (MB) | 258 | 245 | 253 | +3.3 % | 688 |
| Filas mal leídas **sin aviso** | 8.49 % | 5.00 % | 0.00 % | **-5.00 puntos** | 0.00 % |
| Filas detectadas y enviadas a reintento | 0.00 % | 0.00 % | 3.51 % | ahora se avisa | 3.51 % |
| Filas correctas | 91.50 % | 95.00 % | 96.49 % | — | 96.49 % |

La captura real descarga una página a la vez para no cargar al servidor del SNIIM, así que la columna de producción es la que cuenta. La de 4 procesos es la combinación ganadora del experimento de E2 y muestra lo que se ganaría al releer en lote el histórico ya descargado.

## 4. Deduplicación de bronce (sobre las capturas reales de E1 y E2)

| Medida | Sin deduplicar | Con deduplicación |
|---|---|---|
| Capturas diarias guardadas | 38 | 12 |
| Bytes escritos en bronce | 77,300 | 26,982 |
| Filas que llegan a la puerta de calidad | 616 | 216 |

## 5. La optimización no cambió los resultados

Se compararon las 11 tablas de oro de las dos versiones: 10 idénticas byte por byte, 1 iguales salvo el último decimal (perfiles_celdas.csv; diferencia menor a 1e-9 por el orden de las sumas al vectorizar) y 0 distintas.

## 6. Lectura honesta

- La mayor ganancia está en el caso más común: dos de cada tres capturas no traen nada nuevo, y ahora el pipeline lo detecta en una fracción de segundo y casi sin memoria.
- Leer bien una página cuesta un poco más: el extractor de E3 tarda +9.8 % y usa +3.3 % de memoria frente al de E2, porque repara acentos y revisa que la página esté completa. Lo aceptamos a propósito: a cambio, las filas mal leídas **sin aviso** bajaron a cero. Un dato incorrecto que nadie detecta es peor que una lectura unas décimas de segundo más lenta.
- Con 4 procesos la lectura en lote sería mucho más rápida, pero usa casi el triple de memoria y en la captura real no aplica (se descarga una página a la vez).
- Los tiempos dependen del equipo; los porcentajes de cambio son lo comparable.

**Cómo repetir la medición:**

```
python -m scripts.medir_optimizacion --antes 52f1025 --despues HEAD --repeticiones 5
python -m laboratorio.optimizacion_captura
python -m scripts.reporte_optimizacion
```
