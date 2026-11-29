# Retrospectiva PSP · E0 a E3

Generado por `python -m scripts.retrospectiva_psp` con los registros individuales (`calidad/tiempo-*.csv`, `calidad/defectos-*.csv`, `calidad/estimaciones.csv`). Cada registro se asigna a la entrega cuya fecha de cierre no ha pasado: E0 hasta 2026-11-09, E1 hasta 2026-11-13, E2 hasta 2026-11-23, E3 hasta 2026-11-30.

## 1. Indicadores por persona y entrega

| persona | entrega | horas | defectos | defectos_por_hora | yield_revision_pct | min_correccion_prom | pct_tiempo_planeacion | pct_tiempo_revision |
|---|---|---|---|---|---|---|---|---|
| Avlix | E0 | 8.6 | 4 | 0.5 | 100.0 | 13.8 | 42.1 | 31.1 |
| Avlix | E1 | 3.9 | 7 | 1.8 | 57.1 | 16.4 | 0.0 | 44.7 |
| Avlix | E2 | 1.2 | 11 | 8.8 | 27.3 | 8.7 | 0.0 | 26.7 |
| Avlix | E3 | 6.8 | 6 | 0.9 | 100.0 | 7.7 | 8.5 | 11.0 |
| Carol | E0 | 13.3 | 14 | 1.1 | 50.0 | 17.1 | 49.7 | 27.6 |
| Carol | E1 | 5.5 | 7 | 1.3 | 42.9 | 17.9 | 12.2 | 75.6 |
| Carol | E2 | 2.3 | 9 | 4.0 | 33.3 | 8.1 | 22.1 | 21.3 |
| Carol | E3 | 8.6 | 10 | 1.2 | 40.0 | 6.5 | 6.8 | 19.3 |

*Rendimiento de las revisiones (yield)*: % de los defectos de esa entrega que se eliminaron en una fase de revisión, antes de pruebas o integración. *Defectos por hora*: defectos registrados entre horas registradas.

![Tendencias](psp/tendencias.png)

## 2. Horas por fase

| persona | entrega | planeacion | diseno | codificacion | revision | integracion | pruebas |
|---|---|---|---|---|---|---|---|
| Avlix | E0 | 3.6 | 0.0 | 0.0 | 2.7 | 0.8 | 1.5 |
| Avlix | E1 | 0.0 | 0.0 | 0.0 | 1.8 | 2.2 | 0.0 |
| Avlix | E2 | 0.0 | 0.2 | 0.0 | 0.3 | 0.0 | 0.7 |
| Avlix | E3 | 0.6 | 0.0 | 4.8 | 0.8 | 0.0 | 0.7 |
| Carol | E0 | 6.6 | 0.0 | 0.0 | 3.7 | 1.8 | 1.2 |
| Carol | E1 | 0.7 | 0.0 | 0.0 | 4.1 | 0.0 | 0.7 |
| Carol | E2 | 0.5 | 0.0 | 0.7 | 0.5 | 0.0 | 0.6 |
| Carol | E3 | 0.6 | 1.2 | 3.8 | 1.7 | 0.0 | 1.4 |

## 3. Defectos inyectados y eliminados por fase

**Inyectados (fase en que nació el defecto)**

| persona | entrega | codificacion | diseno | integracion | planeacion | pruebas | revision |
|---|---|---|---|---|---|---|---|
| Avlix | E0 | 0 | 0 | 1 | 2 | 0 | 1 |
| Avlix | E1 | 4 | 3 | 0 | 0 | 0 | 0 |
| Avlix | E2 | 6 | 4 | 0 | 1 | 0 | 0 |
| Avlix | E3 | 6 | 0 | 0 | 0 | 0 | 0 |
| Carol | E0 | 2 | 4 | 5 | 2 | 1 | 0 |
| Carol | E1 | 3 | 4 | 0 | 0 | 0 | 0 |
| Carol | E2 | 4 | 3 | 0 | 0 | 0 | 2 |
| Carol | E3 | 5 | 2 | 3 | 0 | 0 | 0 |

**Eliminados (fase en que se encontró y corrigió)**

| persona | entrega | integracion | planeacion | pruebas | revision |
|---|---|---|---|---|---|
| Avlix | E0 | 0 | 0 | 0 | 4 |
| Avlix | E1 | 0 | 0 | 3 | 4 |
| Avlix | E2 | 0 | 0 | 8 | 3 |
| Avlix | E3 | 0 | 0 | 0 | 6 |
| Carol | E0 | 1 | 1 | 5 | 7 |
| Carol | E1 | 0 | 0 | 4 | 3 |
| Carol | E2 | 0 | 0 | 6 | 3 |
| Carol | E3 | 0 | 0 | 6 | 4 |

![Defectos por fase](psp/defectos_por_fase.png)

**Por tipo de defecto**

| tipo | Avlix | Carol |
|---|---|---|
| datos | 3 | 10 |
| documentacion | 9 | 3 |
| entorno | 1 | 9 |
| funcion | 10 | 12 |
| pruebas | 0 | 2 |
| requisitos | 2 | 2 |
| sintaxis | 3 | 2 |

## 4. Exactitud de las estimaciones

| persona | entrega | tarea | estimado_min | real_min | error_rel_pct |
|---|---|---|---|---|---|
| Carol | E3 | Plan de E3 y estimaciones | 30 | 35.0 | 16.7 |
| Carol | E3 | Diseno y codigo de la optimizacion | 180 | 160.0 | -11.1 |
| Carol | E3 | Pruebas y medicion de la optimizacion | 60 | 70.0 | 16.7 |
| Carol | E3 | Dataset y datasheet | 120 | 80.0 | -33.3 |
| Carol | E3 | Reproducibilidad; sello y autoauditoria | 90 | 60.0 | -33.3 |
| Carol | E3 | Revision de optimizacion y dataset | 30 | 30.0 | 0.0 |
| Carol | E3 | Medicion final en la PC y documento de optimizacion | 60 | 13.0 | -78.3 |
| Carol | E3 | Auditoria cruzada al otro equipo y cierre de la recibida | 90 | 70.0 | -22.2 |
| Avlix | E3 | Plan de E3 y variables | 30 | 35.0 | 16.7 |
| Avlix | E3 | Modulo multivariado | 120 | 80.0 | -33.3 |
| Avlix | E3 | Pruebas del modulo multivariado | 30 | 40.0 | 33.3 |
| Avlix | E3 | Cuaderno de estadistica | 120 | 85.0 | -29.2 |
| Avlix | E3 | Pestana Perfiles del tablero | 60 | 50.0 | -16.7 |
| Avlix | E3 | Retrospectiva PSP y observabilidad | 60 | 45.0 | -25.0 |
| Avlix | E3 | Revision de cuaderno; tablero y retrospectiva | 30 | 45.0 | 50.0 |

| persona | tareas | error_medio_abs_pct | sesgo_pct |
|---|---|---|---|
| Avlix | 7 | 29.2 | -0.6 |
| Carol | 8 | 26.5 | -18.1 |

*Error relativo* = (real − estimado) / estimado. Positivo: tardamos más de lo estimado.

**Brecha de E0 a E2:** no se registraron estimaciones antes de cada tarea, solo tiempos reales. La exactitud de estimación solo puede medirse desde E3, cuando se empezó a anotar la estimación antes de empezar.

## 5. Lectura y plan de mejora

- **Dónde nacen y dónde se encuentran.** El 74 % de los 68 defectos nació en diseño o codificación, pero el 47 % se encontró hasta pruebas. Cada defecto que llega a pruebas cuesta más porque ya hay código encima.
- **El rendimiento de las revisiones cayó de E0 a E2 y se recuperó en E3.** Avlix: 100 % → 27 % → 100 %; Carol: 50 % → 33 % → 40 %. En E2 hubo más código nuevo (experimento y capa geoespacial) y menos tiempo de revisión antes de probar; en E3 se revisó con ruff y contra la rúbrica antes de correr las pruebas.
- **Corregir es más rápido.** El tiempo promedio por defecto bajó de 17 a 6 min (Carol) y de 14 a 8 min (Avlix): las pruebas automáticas y la CI señalan el lugar exacto.
- **Tipos que se repiten.** Carol: defectos de entorno (instalación, rutas, Windows) y de datos; Avlix: documentación de gráficas y función. Son los dos puntos de la lista de revisión de E3.
- **Estimaciones de E3.** Error medio absoluto: Carol 26 %, Avlix 29 %. Sesgo (negativo = tardamos menos de lo estimado): Carol -18 %, tiende a sobreestimar; Avlix -1 %, sin sesgo claro. Ninguno subestima de forma sistemática, pero cada tarea por separado varía bastante: las de documentos y auditoría se sobreestimaron y las de pruebas y revisión se subestimaron.

**Plan de mejora (proceso PSP del equipo):**

1. Revisión personal con lista de verificación **antes** de correr pruebas (ruff, rúbrica, entorno Windows, textos de gráficas). Meta: rendimiento de revisión ≥ 60 % por persona.
2. Estimar cada tarea antes de empezarla en `calidad/estimaciones.csv` y usar las tareas reales de E3 como base histórica (estimación por analogía, como PROBE). Meta: error medio absoluto ≤ 20 %.
3. Registrar el defecto en el momento en que se encuentra, no al final de la sesión.
