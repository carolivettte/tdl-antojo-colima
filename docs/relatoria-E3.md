# Relatoría E3 · Observatorio Antojo Colima

Equipo: Carol Ivette Rodríguez Lepe · Avlix Eduardo Jiménez Cuevas · Periodo: 24 al 30 de noviembre de 2026 · Quality Lead: Carol

## 1. Qué nos propusimos

Resumir 7 variables de competencia por zona en dos dimensiones con nombre de negocio y probar con MANOVA si los 5 grupos de E0 difieren (α = 0.05); bajar tiempo y errores de la captura, medidos antes y después; publicar el dataset con licencia abierta, y cumplir los 6 criterios del Sello TDL con 0 hallazgos críticos abiertos.

## 2. Qué hicimos (cronología con fechas, responsable y horas)

| Fecha | Quién | Qué | Horas |
|---|---|---|---|
| 24 nov | Ambos | Plan, reparto y estimación de cada tarea | 0.6 c/u |
| 25 nov | Carol | Medición base; deduplicación, corrida incremental y lectura robusta del SNIIM | 2.7 |
| 25 nov | Avlix | Módulo multivariado y 8 pruebas | 2.0 |
| 26 nov | Carol | Scripts de medición; datasheet, licencia, cita y publicación | 2.5 |
| 26 nov | Avlix | Cuaderno de estadística y pestaña Perfiles | 2.3 |
| 27 nov | Carol | Reproducibilidad en CI, Sello y autoauditoría | 1.5 |
| 27 nov | Avlix | Retrospectiva PSP y observabilidad de datos | 1.5 |
| 29 nov | Carol | Auditoría al otro equipo; mediciones finales; cierre de la auditoría recibida; revisión final contra el PDF | 2.1 |
| 29 nov | Avlix | Mapa centrado en las zonas elegidas; cierre del hallazgo AC-01 | 0.5 |

Lo del 24 al 27 se trabajó en una rama local y se integró el 29 ([`8d0d5a1`](https://github.com/carolivettte/tdl-antojo-colima/commit/8d0d5a1), [`1e9f835`](https://github.com/carolivettte/tdl-antojo-colima/commit/1e9f835), [`13f4bca`](https://github.com/carolivettte/tdl-antojo-colima/commit/13f4bca)). Total: Carol 9.3 h, Avlix 6.8 h ([tiempo-carol.csv](../calidad/tiempo-carol.csv), [tiempo-avlix.csv](../calidad/tiempo-avlix.csv)).

## 3. Qué decidimos y por qué (alternativas descartadas)

1. **Celdas de 1 km como unidad y municipios como grupo.** *Descartado:* municipios como unidad (10 observaciones no alcanzan para 7 variables).
2. **Pillai y 4,999 permutaciones para decidir**, porque Mardia, Henze-Zirkler y Box rechazan sus supuestos. *Descartado:* concluir con Wilks o quitar las celdas atípicas, que son mercados reales.
3. **Optimizar el caso común:** 28 de 41 capturas no traían nada nuevo. *Descartado:* llevar los 4 procesos ganadores de E2 a la captura en línea (el compromiso ético es una petición a la vez); el parser ganador (`lxml`) sí se aplicó.

## 4. Qué salió mal y cómo lo corregimos (con número de defecto)

- **La corrida incremental nunca se habría usado** (43): la captura diaria pasaba `--verificar` y esa bandera forzaba la reconstrucción. Ahora solo `--forzar` reconstruye.
- **Un tercero no obtenía el mismo oro** (46, 47 y 53): Holt-Winters varía en el último decimal entre versiones y el oro versionado venía del código de E2. Tolerancia de 1 % solo en esa tabla y oro regenerado: 12 de 12 tablas idénticas.
- **El Sello marcaba disponibilidad sin dato** (54): la fiabilidad venía del script de E2; se corrió el de E3.
- **Gráficas del PCA ilegibles y un p-valor mal copiado** (49 a 51).
- **Auditoría recibida** (55 a 57): 1 hallazgo menor (AC-01, parámetro obsoleto de Streamlit), cerrado en [`f32b394`](https://github.com/carolivettte/tdl-antojo-colima/commit/f32b394); sus 4 observaciones se atendieron en [`ca7d932`](https://github.com/carolivettte/tdl-antojo-colima/commit/ca7d932). Como no hubo formularios del profesor, ambos reportes siguen el formato del PDF.

## 5. Qué aprendimos

### Ingeniería de Datos
Optimizar empieza por medir el desperdicio: sin datos nuevos, el pipeline pasó de 8.1 s a 0.5 s. También pagamos un costo a propósito: el extractor robusto es 5.8 % más lento, pero las filas mal leídas sin aviso pasaron de 5.0 % a 0 %.

### Análisis Estadístico
Sin supuestos cumplidos cambia el estadístico, no la pregunta: Pillai = 0.319 con p = 0.0004 por permutaciones. Con 7 ANOVA y Bonferroni solo 2 variables salían significativas; la MANOVA mostró que los grupos difieren en el perfil completo. El PCA le sirvió al taquero cuando sus ejes tuvieron nombre: *Centralidad comercial* y *Antojo de barrio*.

### Calidad en los Sistemas de Información
El PSP mostró que el rendimiento de las revisiones cayó en la entrega con más código (E2: Avlix 27 %, Carol 33 %) y que de E0 a E2 no estimamos; en E3 el error medio fue de 26 % y 29 %. Auditar a otro equipo nos enseñó a separar "corrió" de "es correcto": su oro coincidía con bronce, pero estaba congelado al 12 de noviembre.

## 6. Evidencias (enlaces a commits, notebooks y capturas)

- Estadística: [E3_multivariado.ipynb](../laboratorio/E3_multivariado.ipynb) · [perfiles_pca.json](../data/oro/perfiles_pca.json) · pestaña Perfiles del [tablero](https://tdl-antojo-colima.streamlit.app/) · commits [`8d0d5a1`](https://github.com/carolivettte/tdl-antojo-colima/commit/8d0d5a1), [`f1026d4`](https://github.com/carolivettte/tdl-antojo-colima/commit/f1026d4).
- Ingeniería de Datos: [optimizacion.md](E3/optimizacion.md) · [datasheet.md](E3/datasheet.md) · [Releases del dataset](https://github.com/carolivettte/tdl-antojo-colima/releases) · commits [`1e9f835`](https://github.com/carolivettte/tdl-antojo-colima/commit/1e9f835), [`47cf2e1`](https://github.com/carolivettte/tdl-antojo-colima/commit/47cf2e1).
- Calidad: [auditoria-E3.md](../calidad/auditoria-E3.md) · [modelos-proceso.md](../calidad/modelos-proceso.md) · [retrospectiva-psp.md](../calidad/retrospectiva-psp.md) · [tendencia-observabilidad.md](../calidad/tendencia-observabilidad.md) · [sello-tdl.md](../calidad/sello-tdl.md) · commits [`13f4bca`](https://github.com/carolivettte/tdl-antojo-colima/commit/13f4bca), [`f32b394`](https://github.com/carolivettte/tdl-antojo-colima/commit/f32b394), [`ca7d932`](https://github.com/carolivettte/tdl-antojo-colima/commit/ca7d932).

## Uso de IA generativa (herramienta y para qué)

Usamos un asistente de IA (Claude) como apoyo para depurar errores de código y revisar la redacción de algunos documentos. El análisis, las mediciones y las decisiones son del equipo.
