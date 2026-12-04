# Relatoría final · Observatorio Antojo Colima

Carol Ivette Rodríguez Lepe · Avlix Eduardo Jiménez Cuevas · 6 de noviembre al 4 de diciembre de 2026

Esta relatoría cuenta el proyecto completo, de E0 a E4. Integra las relatorías de etapa ([E1](relatoria-E1.md), [E2](relatoria-E2.md) y [E3](relatoria-E3.md)), que tienen el detalle de cada una, y cierra con la reflexión de cada integrante sobre las tres materias.

## 1. ¿Qué nos propusimos?

Responder con datos oficiales **en qué meses le conviene a una taquería de Colima hacer promociones o ajustar precios, según lo que le cuestan sus insumos y lo que hace su competencia** ([propuesta E0](E0/propuesta.md)). Las metas medibles de cada etapa fueron:

| Etapa | Meta | Resultado medido |
|---|---|---|
| E0 | Captura automática y ética de 2 fuentes y una serie de al menos 36 meses | SNIIM y DENUE capturados con GitHub Actions; de 67 a 80 meses por insumo |
| E1 | Bronce → plata → oro con puerta de calidad; pronóstico elegido por su error; disponibilidad ≥ 95 % | Puerta que cuadra; ARIMA(2,1,0) elegido entre 4 modelos; disponibilidad de 95.3 % |
| E2 | Fuente geoespacial sin datos personales; experimento factorial del extractor; ISO 25010 y 25012 | 1,235 escuelas y clínicas y límites municipales; la mejor configuración fue 3.46 veces más rápida; ISO medidas en cada corrida |
| E3 | PCA y MANOVA; optimización medida; dataset abierto; Sello TDL | 2 ejes con nombre (62 % de la varianza); Pillai = 0.32, p = 0.0004; 8.15 s → 0.54 s; dataset CC BY 4.0; Sello 6 de 6 |
| E4 | Un producto que el taquero entienda y use, más el Demo Day | Sitio con precios en pesos, calculadora del taco, simulador de promociones y reporte del mes; reporte de inteligencia de 2 páginas |

## 2. ¿Qué hicimos?

| Fechas | Etapa | Qué hicimos | Carol | Avlix |
|---|---|---|---|---|
| 6 al 9 nov | E0 | Elección del sector, dos entrevistas de campo (una cafetería y una taquería en Manzanillo), extractor ético del SNIIM y el DENUE, captura diaria con respaldo externo, objetivos de calidad | 13.3 h | 8.6 h |
| 10 al 13 nov | E1 | Puerta de calidad con Pandera, plata y oro, linaje, pronóstico, fiabilidad y tablero en Streamlit | 5.5 h | 3.9 h |
| 14 al 23 nov | E2 | Fuente geoespacial (afluencia y Marco Geoestadístico), experimento factorial del extractor, ISO 25010 y 25012, autoauditoría | 2.3 h | 1.2 h |
| 24 al 30 nov | E3 | PCA y MANOVA, optimización medida, dataset abierto, auditoría cruzada dada y recibida, Sello TDL | 9.3 h | 6.8 h |
| 1 al 4 dic | E4 | Sitio para el taquero por retroalimentación del docente, fuente de tortilla, pre-auditoría, pitch, reporte técnico, reporte de inteligencia y esta relatoría | 7.9 h | 4.5 h |
| | | **Total** | **38.2 h** | **25.1 h** |

Las horas salen de [tiempo-carol.csv](../calidad/tiempo-carol.csv) y [tiempo-avlix.csv](../calidad/tiempo-avlix.csv), sin contar interrupciones. Las etiquetas `e0` a `e3` se crearon en tiempo: 9, 13, 23 y 30 de noviembre.

## 3. ¿Qué decidimos y por qué?

1. **Reconstruir plata y oro desde bronce en cada corrida, con una puerta que cuadra.** Bronce = plata + cuarentena + duplicados resueltos: si un registro no aparece en ninguno, se perdió en silencio. *Descartado:* actualizar plata y oro por partes, más rápido pero imposible de auditar. En E3 agregamos la corrida incremental para no repetir trabajo cuando no llega nada nuevo, sin perder esa propiedad.
2. **Elegir cada método por su evidencia y no por su complejidad.** El pronóstico se eligió por error fuera de muestra (Holt-Winters, el más complejo, fue el peor). En la MANOVA, como no se cumplían la normalidad ni las covarianzas iguales, decidimos con Pillai y 4,999 permutaciones. *Descartado:* concluir con Wilks o quitar las celdas atípicas, que son mercados reales.
3. **No inventar datos que no existen.** El DENUE no registra puestos ambulantes ni precios, y el SNIIM no tiene la carne del taquero. Usamos un índice relativo de afluencia validado contra los semifijos registrados, y en la calculadora el taquero escribe el precio de su carne. *Descartado:* estimar puestos informales o un precio de carne «típico».
4. **Llevar el resultado al idioma del cliente.** Con la retroalimentación del docente en E4 pasamos del índice base 2021 a pesos, enfocamos el producto en taquerías (las cafeterías quedan como siguiente paso) e hicimos un sitio propio en GitHub Pages. *Descartado:* borrar el tablero de Streamlit, que queda como vista técnica y evidencia de E1 a E3.

## 4. ¿Qué salió mal y cómo lo corregimos?

| Defecto | Qué pasó | Cómo se corrigió | Costo |
|---|---|---|---|
| Carol 14 · E0 | El `schedule` de GitHub Actions no corrió el 9 de noviembre: la única falla de disponibilidad del proyecto | Disparador externo (cron-job.org) como respaldo | 5.3 h de reparación |
| Avlix 30 · E2 | Desde E0 el extractor guardaba filas mal leídas sin avisar (`html.parser` juntaba celdas) | Lo encontró el experimento; cambio a `lxml` con una prueba nueva | El defecto más valioso del proyecto |
| Carol 43 · E3 | La corrida incremental nunca se habría usado: `--verificar` forzaba la reconstrucción | Solo `--forzar` reconstruye | Sin datos nuevos: 8.15 s → 0.54 s |
| Carol 46, 47 y 53 · E3 | Un tercero no obtenía el mismo oro | Oro regenerado y tolerancia de 1 % solo para Holt-Winters | 12 de 12 tablas idénticas |
| Carol 62 y 63 · E4 | El docente no entendía el índice ni la gráfica del costo del taco | Precios en pesos y la barra «a dónde se va lo que cobras» | 1 h |
| Carol 69 · E4 | La integración continua falló en reproducibilidad: la tortilla tenía bronce pero no su oro ni su linaje | Se generaron y versionaron el oro y el linaje | El CI lo detectó antes del merge |
| Carol 71 · E4 | Faltaban el reporte de inteligencia y esta relatoría, que pide la guía | Se revisó la guía completa antes de la etiqueta `e4` | Se detectó en la revisión final |

**PSP.** Carol registró 38.2 horas y 54 defectos; Avlix, 25.1 horas y 28 defectos. Los tipos más frecuentes fueron función (24) y documentación (20). Desde E3 estimamos cada tarea antes de hacerla (error medio de 26 % y 29 %, [estimaciones.csv](../calidad/estimaciones.csv)).

## 5. ¿Qué aprendimos de cada materia?

**Ingeniería de Datos.** Un pipeline es confiable cuando se puede auditar: la puerta cuadra, cada fila de oro lleva su linaje con SHA-256 y un tercero obtiene las mismas tablas. Optimizar empieza por medir el desperdicio: 28 de 41 capturas no traían nada nuevo. Y una fuente nueva no está terminada hasta que su oro y su linaje se reproducen en una copia limpia, como nos enseñó la tortilla en E4.

**Análisis Estadístico.** Los supuestos deciden el método: el bloqueo por sesión salvó el experimento de E2, y las permutaciones sostuvieron la MANOVA cuando la normalidad no se cumplía. Un pronóstico se comunica con su rango ($228 a $348 para enero), y un PCA le sirve al cliente cuando sus ejes tienen nombre de negocio.

**Calidad en los Sistemas de Información.** La disponibilidad se calcula con la bitácora, no se declara. Medir encuentra lo que revisar no encuentra: el script de ISO 25010 y el experimento destaparon defectos que nadie vio. Y la calidad también es que el cliente entienda: el Sello 6 de 6 no bastaba si el taquero no sabía qué hacer con el índice.

### Reflexión de Carol

*Rol: ingeniera de datos y líder de calidad.*

**Ingeniería de Datos.** Lo que más me llevo de este proyecto integrador es que un pipeline no está terminado cuando corre una sola vez, sino cuando corre solo, cuadra y un tercero lo reproduce. El 9 de noviembre el `schedule` de GitHub no se disparó (defecto 14) y tuve que montar un respaldo externo; así mismo, en E4 la integración continua me detuvo, ya que la tortilla tenía bronce pero no su oro ni su linaje (defecto 69). Las dos veces el sistema me avisó antes de que el error llegara al cliente. Por eso, realizar este proyecto integrador nos ayudó mucho a llevar nuestros conocimientos a algo más tangible y real: no es lo mismo hacer actividades por tema (que también nos aportaban bastante) que integrar las 3 materias para obtener un proyecto completo en los 3 aspectos.

**Análisis Estadístico.** La mayor parte de la parte estadística la llevó mi compañero Avlix; sin embargo, al construir la calculadora y el reporte para el taquero entendí por qué un número sin su rango engaña: decir «en enero cuesta $288» suena a una simple promesa, y decir «entre $228 y $348» es honesto. Al pasar el calendario de precios al sitio también entendí por qué usamos la mediana y no el promedio: con solo seis años por mes, un año raro movería todo el resultado, como pasó con noviembre de 2026, que subió 40 %. En el simulador de promociones aprendí a leer el margen como una proporción y no solo como una resta: un 2x1 no «regala un taco», obliga a vender 766 % más tacos para ganar lo mismo. Además, aprendimos a no borrar lo raro, ya que, por ejemplo, la escasez del aguacate de 2022 era un dato real, no un error.

**Calidad en los Sistemas de Información.** Al principio registrar tiempo y defectos me parecía un trámite o algo sin tanta importancia. Con 54 defectos registrados vi que la mayoría eran de función y de documentación, y que los encontraban las pruebas, la revisión y el docente, no yo al escribir. Auditar al otro equipo me enseñó a separar «corrió» de «es correcto», y la retroalimentación de E4 me enseñó que la calidad también es que el cliente entienda.

**Lo que haría distinto.** Hablar con taqueros desde E0 (porque tardamos mucho en encontrar o localizar taqueros) y diseñar el producto para ellos desde el principio, no al final.

### Reflexión de Avlix

*Rol: estadístico de datos.*

**Ingeniería de Datos.** Aunque mi parte era la estadística, meterme al experimento me obligó a entender cómo funcionaba el pipeline por dentro. En clase vimos estos temas muy rápido y sin tiempo para analizarlos a detalle; el proyecto también fue algo apresurado y se complicó al juntarse con otras responsabilidades, pero al menos me sirvió para repasar cosas que no me habían quedado claras. Al medir el extractor contra una copia local, me di cuenta de que `html.parser` juntaba celdas sin avisar desde E0 (defecto 30) y dejaba pasar filas con datos revueltos como si estuvieran bien. Ahí entendí que medir el sistema también sirve para poner a prueba los datos.

**Análisis Estadístico.** Me quedó claro que los supuestos son los que realmente deciden qué método usar. En el experimento, si no bloqueaba por sesión, el efecto del parser se perdía entre las corridas de la mañana y la tarde (defecto 34). Con la MANOVA fue más pesado porque era un tema que no vimos en clase y al principio me costó bastante descifrarlo, pero al final pude entender cómo aplicarlo: como no había normalidad ni covarianzas iguales, opté por usar Pillai y 4,999 permutaciones en lugar de quitar las zonas atípicas, que al final eran mercados reales. También aprendí a no adelantarme a escribir la interpretación antes de ver los resultados (defecto 6).

**Calidad en los Sistemas de Información.** Llevar el PSP me mostró algo que no esperaba: en E2, que fue la entrega con más código, mis revisiones apenas atraparon el 27 % de mis defectos, pero en E3, al estimar y revisar con tiempo, subió al 100 %. Además, cerrar el hallazgo AC-01 que nos dejó la auditoría cruzada me hizo ver que dejar un parámetro obsoleto también cuenta como defecto, aunque en apariencia el tablero «funcione».

**Lo que haría distinto.** Registraría mi tiempo desde el primer día con la misma constancia y revisaría las gráficas con alguien que no conozca el análisis antes de entregarlas, para asegurarme de que de verdad se entienden.

## 6. Evidencias

- **Etiquetas:** [`e0`](https://github.com/carolivettte/tdl-antojo-colima/tree/e0) · [`e1`](https://github.com/carolivettte/tdl-antojo-colima/tree/e1) · [`e2`](https://github.com/carolivettte/tdl-antojo-colima/tree/e2) · [`e3`](https://github.com/carolivettte/tdl-antojo-colima/tree/e3) · `e4`
- **Fichas de entrega:** [E0](E0/ENTREGA.md) · [E1](E1/ENTREGA.md) · [E2](E2/ENTREGA.md) · [E3](E3/ENTREGA.md) · [E4](E4/ENTREGA.md)
- **E4:** PR [#27](https://github.com/carolivettte/tdl-antojo-colima/pull/27) (sitio, tortilla y ficha técnica: [`3435aaf`](https://github.com/carolivettte/tdl-antojo-colima/commit/3435aaf), [`ffc4678`](https://github.com/carolivettte/tdl-antojo-colima/commit/ffc4678), [`ff6929d`](https://github.com/carolivettte/tdl-antojo-colima/commit/ff6929d)) · PR [#28](https://github.com/carolivettte/tdl-antojo-colima/pull/28) (mapa) · PR [#29](https://github.com/carolivettte/tdl-antojo-colima/pull/29) (pre-auditoría, [`4163b5e`](https://github.com/carolivettte/tdl-antojo-colima/commit/4163b5e)) · PR [#30](https://github.com/carolivettte/tdl-antojo-colima/pull/30) (pitch y reporte técnico, [`773814f`](https://github.com/carolivettte/tdl-antojo-colima/commit/773814f))
- **Cuadernos:** [E1_pronostico.ipynb](../laboratorio/E1_pronostico.ipynb) · [E2_experimento.ipynb](../laboratorio/E2_experimento.ipynb) · [E3_multivariado.ipynb](../laboratorio/E3_multivariado.ipynb)
- **Calidad:** [sello-tdl.md](../calidad/sello-tdl.md) · [fiabilidad.md](../calidad/fiabilidad.md) · [auditoria-E3.md](../calidad/auditoria-E3.md) · [preauditoria-sesion55.md](../calidad/preauditoria-sesion55.md) · [retrospectiva-psp.md](../calidad/retrospectiva-psp.md)
- **Producto:** [sitio](https://carolivettte.github.io/tdl-antojo-colima/) · [video de 2 minutos](https://youtu.be/BEA_t-v5MGY) · [reporte de inteligencia](E4/reporte-inteligencia.pdf) · [reporte técnico](reporte-final.pdf) · [dataset v1.0.1](https://github.com/carolivettte/tdl-antojo-colima/releases/tag/dataset-v1.0.1)

## Uso de IA generativa

Usamos un asistente de IA (Claude) como apoyo para depurar errores de código y revisar la redacción de algunos documentos. El análisis, las mediciones y las decisiones son del equipo.
