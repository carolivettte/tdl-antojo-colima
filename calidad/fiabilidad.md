# Fiabilidad y disponibilidad de la captura

Generado automáticamente por `scripts/fiabilidad.py` el 2027-01-01T22:13:27+00:00 a partir de `data/bitacora/ejecuciones.csv`. Se recalcula después de cada captura.

Servicio medido: captura diaria del SNIIM en bronce. Periodo: 2026-11-09 a 2027-01-01T22:13+00:00 UTC (1294.2 h).

Ventana que pide E1: 2026-11-06 a 2026-11-13. La captura programada empezó a operar el 2026-11-09: los días anteriores no había sistema que medir, así que la medición cubre 54 días y no 7.

| Métrica | Valor | Cómo se calcula |
|---|---|---|
| **Tasa de éxito por ejecución** | **98.9 %** | 176 de 178 ejecuciones de todas las fuentes terminaron sin error |
| Tasa de éxito de las ejecuciones programadas | 100.0 % | de 53 ejecuciones programadas del SNIIM |
| Días esperados | 54 | Un día por cada ventana programada cerrada (16:00–18:00 UTC) |
| Días exitosos | 53 | Ejecución programada con estado ok |
| **Tasa de éxito por día** | **98.2 %** | exitosos / esperados (objetivo ≥ 95%: cumple) |
| Fallas | 1 | Días sin ejecución programada o con error |
| **MTBF** | **1288.88 h** | tiempo en operación / fallas |
| **MTTR** | **5.34 h** | tiempo de reparación total / fallas |
| **Disponibilidad A** | **99.6 %** | MTBF / (MTBF + MTTR) |

## Últimos 14 días (criterio del Sello TDL: disponibilidad ≥ 95 %)

Del 2026-12-19 al 2027-01-01: 14 de 14 días exitosos (**100.0 %**), 0 fallas, **disponibilidad A = 100.0 %**.

## Fallas

| Día | Tipo | Hora esperada (UTC) | Restablecida (UTC) | Horas de reparación |
|---|---|---|---|---|
| 2026-11-09 | no se ejecuto | 16:15 | 2026-11-09 21:35 | 5.34 |

Causas y acciones correctivas: `calidad/incidentes.csv`.

## Día por día

| Día | Estado | Ejecuciones programadas |
|---|---|---|
| 2026-11-09 | no se ejecuto | 0 |
| 2026-11-10 | ok | 1 |
| 2026-11-11 | ok | 1 |
| 2026-11-12 | ok | 1 |
| 2026-11-13 | ok | 1 |
| 2026-11-14 | ok | 1 |
| 2026-11-15 | ok | 1 |
| 2026-11-16 | ok | 1 |
| 2026-11-17 | ok | 1 |
| 2026-11-18 | ok | 1 |
| 2026-11-19 | ok | 1 |
| 2026-11-20 | ok | 1 |
| 2026-11-21 | ok | 1 |
| 2026-11-22 | ok | 1 |
| 2026-11-23 | ok | 1 |
| 2026-11-24 | ok | 1 |
| 2026-11-25 | ok | 1 |
| 2026-11-26 | ok | 1 |
| 2026-11-27 | ok | 1 |
| 2026-11-28 | ok | 1 |
| 2026-11-29 | ok | 1 |
| 2026-11-30 | ok | 1 |
| 2026-12-01 | ok | 1 |
| 2026-12-02 | ok | 1 |
| 2026-12-03 | ok | 1 |
| 2026-12-04 | ok | 1 |
| 2026-12-05 | ok | 1 |
| 2026-12-06 | ok | 1 |
| 2026-12-07 | ok | 1 |
| 2026-12-08 | ok | 1 |
| 2026-12-09 | ok | 1 |
| 2026-12-10 | ok | 1 |
| 2026-12-11 | ok | 1 |
| 2026-12-12 | ok | 1 |
| 2026-12-13 | ok | 1 |
| 2026-12-14 | ok | 1 |
| 2026-12-15 | ok | 1 |
| 2026-12-16 | ok | 1 |
| 2026-12-17 | ok | 1 |
| 2026-12-18 | ok | 1 |
| 2026-12-19 | ok | 1 |
| 2026-12-20 | ok | 1 |
| 2026-12-21 | ok | 1 |
| 2026-12-22 | ok | 1 |
| 2026-12-23 | ok | 1 |
| 2026-12-24 | ok | 1 |
| 2026-12-25 | ok | 1 |
| 2026-12-26 | ok | 1 |
| 2026-12-27 | ok | 1 |
| 2026-12-28 | ok | 1 |
| 2026-12-29 | ok | 1 |
| 2026-12-30 | ok | 1 |
| 2026-12-31 | ok | 1 |
| 2027-01-01 | ok | 1 |

## Todas las ejecuciones por fuente, tipo y estado

| Fuente | Tipo | Estado | Ejecuciones |
|---|---|---|---|
| denue | manual | error | 1 |
| denue | manual | ok | 1 |
| denue_afluencia | manual | ok | 2 |
| inegi | manual | vacio | 1 |
| marco_geo | manual | ok | 2 |
| sniim | manual | error | 1 |
| sniim | manual | ok | 56 |
| sniim | manual | vacio | 1 |
| sniim | programada | ok | 53 |
| sniim_tortilla | manual | ok | 30 |
| sniim_tortilla | programada | ok | 30 |
