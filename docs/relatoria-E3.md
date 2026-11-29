# Relatoría E3 · Capa oro, optimización y dataset publicado

Carol Ivette Rodríguez Lepe · Avlix Eduardo Jiménez Cuevas · 24 al 30 de noviembre de 2026 · Quality Lead: Carol

## 1. ¿Qué nos propusimos?

1. Darle al taquero un **mapa de perfiles de competencia**: resumir varias variables de cada zona en pocas dimensiones con nombre de negocio y probar si los municipios son distintos.
2. **Optimizar el pipeline midiendo antes y después** en tiempo, memoria, errores y calidad del resultado.
3. **Publicar el dataset** con licencia abierta y una datasheet, y reunir la evidencia del **Sello TDL**.
4. Cerrar el ciclo de calidad: cierre de auditoría, autoevaluación MoProSoft y CMMI, retrospectiva PSP con datos propios y una tendencia aplicada.

## 2. ¿Qué hicimos?

| Fecha y hora | Quién | Qué | Tiempo |
|---|---|---|---|
| 24 nov 17:10–17:50 | Carol y Avlix | Plan de E3 contra el PDF y la asignación; reparto; estimación de cada tarea | 35 min cada quien |
| 25 nov 16:40–19:40 | Carol | Medición base; diseño y código de deduplicación, corrida incremental y lectura robusta del SNIIM | 2 h 40 min |
| 25 nov 20:10–22:20 | Avlix | Módulo multivariado (Mardia, Henze-Zirkler, PCA, Box, Pillai, permutaciones) y sus 8 pruebas | 2 h |
| 26 nov 16:30–19:20 | Carol | Pruebas y scripts de medición; datasheet, licencia, cita y script de publicación | 2 h 30 min |
| 26 nov 20:00–22:30 | Avlix | Cuaderno de estadística y pestaña Perfiles del tablero | 2 h 15 min |
| 27 nov 12:30–14:10 | Carol | Reproducibilidad en CI, Sello, autoauditoría E3, revisión contra la rúbrica | 1 h 30 min |
| 27 nov 12:30–14:05 | Avlix | Retrospectiva PSP, observabilidad de datos, revisión del cuaderno y del tablero | 1 h 35 min |

Detalle: [tiempo-carol.csv](../calidad/tiempo-carol.csv) · [tiempo-avlix.csv](../calidad/tiempo-avlix.csv) · [estimaciones.csv](../calidad/estimaciones.csv). El código se escribió con apoyo de un asistente de IA (declarado en la ficha).

## 3. ¿Qué decidimos y por qué?

1. **Zonas de 1 km en lugar de municipios.** Con 10 municipios y 7 variables no hay grados de libertad para una MANOVA. Las 219 celdas con al menos 5 negocios sí los dan, y los municipios quedan como factor (Colima, Villa de Álvarez, Manzanillo, Tecomán y el resto del estado, los mismos grupos de E0).
2. **Pillai y permutaciones en vez de confiar en Wilks.** La normalidad multivariada se rechaza con Mardia y Henze-Zirkler, aun transformando y quitando atípicas, y Box rechaza la igualdad de covarianzas. Reportamos Wilks porque lo pide la rúbrica, pero la conclusión descansa en Pillai (el más robusto) y en 4,999 permutaciones, que no suponen normalidad. Así lo habíamos dicho en E0.
3. **Optimizar el caso común, no el más vistoso.** Al medir vimos que 28 de 41 capturas no traían nada nuevo. Por eso la mayor ganancia está en no repetir trabajo (−93.3 % de tiempo y −86.3 % de memoria) y no en paralelizar.
4. **Aceptar una lectura más lenta a cambio de cero errores silenciosos.** El extractor robusto tarda 5.8 % más por página. Lo dejamos así y lo decimos en el reporte. La versión con 4 procesos es más rápida, pero la captura real descarga una página a la vez para no cargar al SNIIM.
5. **Tolerancia solo donde el cálculo lo exige.** En la reproducibilidad, Holt-Winters cambia en el último decimal entre versiones de librerías. Se aceptó una tolerancia de 1 % solo en esa tabla, documentada; todo lo demás debe ser idéntico byte por byte.

## 4. ¿Qué salió mal y cómo lo corregimos?

* **La corrida incremental nunca se habría usado** (Carol 43). La captura diaria llama al pipeline con `--verificar`, y esa bandera forzaba la reconstrucción. Ahora solo `--forzar` reconstruye.
* **La optimización cambió el último decimal de una tabla** (Carol 44). Al vectorizar, el orden de las sumas cambió. La comparación ahora distingue entre "idéntica" y "equivalente por redondeo" (diferencia < 1e-9), en lugar de esconderlo.
* **La reproducibilidad salía en rojo** (Carol 46 y 47). Una parte era Holt-Winters entre versiones (decisión 5) y otra que el oro del repositorio se había generado con el código de E2. Se regeneró y ahora 12 de 12 tablas se reproducen.
* **Las gráficas del PCA no se leían** (Avlix 49 y 50). Las etiquetas del biplot y los nombres de los centroides se encimaban. Se pusieron desplazamientos y una gráfica aparte con zoom.
* **Un número mal copiado** (Avlix 51). El texto decía p = 0.0002 y el resultado era 0.0004. Desde entonces, los números del texto se generan desde el resultado.
* **No llegaron los formularios de la auditoría.** El profesor Mónico no subió formularios, así que la auditoría cruzada se hizo con el formato que pide el PDF: hallazgos con severidad, evidencia y recomendación. Al *Observatorio de Vivienda y Costos de Colima* le encontramos 0 críticos, 5 mayores y 5 menores. Lo más útil fue reconstruir sus 564 filas de oro desde bronce: todas coinciden, pero así descubrimos que su oro se quedó en la captura del 12 de noviembre.
* **La auditoría que nos hicieron.** El otro equipo nos encontró 1 hallazgo menor: un parámetro de Streamlit que ya está obsoleto. Lo cerramos y atendimos también sus 4 observaciones, aunque no eran no conformidades. De ahí salieron pruebas para el orquestador del pipeline y una regla para las celdas cuyo centro cae en el mar.
* **La primera alerta de observabilidad parecía un error y no lo era.** El tomate saladette subió de 18 a 41 pesos el kilo entre el 10 y el 13 de noviembre. Se revisó en bronce, todas las capturas coinciden, y es un cambio real del mercado.

## 5. ¿Qué aprendimos de cada materia?

**Ingeniería de Datos.** Optimizar empieza por medir dónde está el desperdicio, no por elegir una técnica. El dato que cambió el plan fue que dos de cada tres capturas eran idénticas. También aprendimos que una optimización se tiene que probar igual que una funcionalidad: comparar el oro antes y después es lo que permite decir que no cambiamos los resultados.

**Análisis Estadístico.** Con datos reales los supuestos casi nunca se cumplen, y eso no invalida el análisis: cambia qué estadístico se usa y obliga a confirmarlo por otro camino (permutaciones). El PCA solo sirvió para el negocio cuando cada componente tuvo un nombre que el taquero entiende; las cargas por sí solas no le dicen nada.

**Calidad.** El PSP con datos propios mostró algo que no veíamos: la mitad de los defectos se encontraba hasta pruebas y el rendimiento de las revisiones bajó justo en la entrega con más código (E2). También nos dimos cuenta de que no habíamos estimado nada de E0 a E2. Ahora estimamos: ninguno subestima de forma sistemática (Carol tiende a sobreestimar y Avlix no tiene sesgo claro), aunque cada tarea varía bastante. La observabilidad nos enseñó la diferencia entre "la captura corrió" y "los datos están sanos".

## 6. Evidencias

* [E3_multivariado.ipynb](../laboratorio/E3_multivariado.ipynb) · [perfiles_celdas.csv](../data/oro/perfiles_celdas.csv) · [perfiles_pca.json](../data/oro/perfiles_pca.json) · pestaña Perfiles del [tablero](https://tdl-antojo-colima.streamlit.app/).
* [optimizacion.md](E3/optimizacion.md) · [calidad/optimizacion/](../calidad/optimizacion/).
* [datasheet.md](E3/datasheet.md) · Release `dataset-v1.0.0` · [LICENSE-DATOS.md](../LICENSE-DATOS.md).
* [auditoria-E3.md](../calidad/auditoria-E3.md) · [modelos-proceso.md](../calidad/modelos-proceso.md) · [retrospectiva-psp.md](../calidad/retrospectiva-psp.md) · [tendencia-observabilidad.md](../calidad/tendencia-observabilidad.md) · [sello-tdl.md](../calidad/sello-tdl.md).
* Defectos E3: Carol 42 a 48, 53, 54 y 57; Avlix 49 a 52, 55 y 56 en los registros PSP.
