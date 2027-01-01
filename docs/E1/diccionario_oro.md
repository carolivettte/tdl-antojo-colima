# Diccionario de datos · capa oro

Generado automáticamente por `pipeline/oro.py` en cada ejecución del pipeline.

## `dim_insumo.csv`

Jerarquía conceptual de insumos: insumo -> tipo -> canasta.

Filas: **8**

| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `insumo` | str | Nombre normalizado del insumo en el observatorio. | chile_jalapeno |
| `tipo` | str | Subcategoría: fruta, verdura o chile. | chile |
| `canasta` | str | Categoría: canasta del tipo de negocio al que pertenece (taquera). | taquera |
| `producto_sniim` | str | Nombre original del producto en el SNIIM (resolución de nombres). | Chile Jalapeño - Primera |
| `archivos_bronce` | str | Linaje: archivos de data/bronce de los que sale la fila (separados por ;). | sniim_diario_20261113T215740Z.csv;sniim_diario_20261117T232942Z.csv;sniim_diario_20261120T223919Z.csv;sniim_diario_20261124T163009Z.csv;sniim_diario_20261127T163009Z.csv;sniim_diario_20261201T163007Z.csv;sniim_diario_20261204T163010Z.csv;sniim_diario_20261208T163004Z.csv;sniim_diario_20261211T163005Z.csv;sniim_diario_20261215T163007Z.csv;sniim_diario_20261218T163006Z.csv;sniim_diario_20261222T163007Z.csv;sniim_diario_20261224T163002Z.csv;sniim_diario_20261229T163015Z.csv;sniim_diario_20261231T162959Z.csv;sniim_diario_20270101T163011Z.csv;sniim_historico_20261109T080451Z.csv |
| `ingesta_min` | str | Linaje: primera fecha de ingesta (UTC) de los registros de bronce usados. | 2026-11-09T08:04:51Z |
| `ingesta_max` | str | Linaje: última fecha de ingesta (UTC) de los registros de bronce usados. | 2027-01-01T16:30:11Z |

## `dim_municipio.csv`

Jerarquía geográfica municipio -> estado con lo que aporta cada fuente.

Filas: **10**

| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `municipio_clave` | str | Clave INEGI de 5 dígitos (estado 06 + municipio). | 06001 |
| `municipio` | str | Nombre oficial del municipio. | Armería |
| `estado` | str | Entidad federativa. | Colima |
| `negocios_denue` | str | Negocios de preparación de alimentos registrados en el DENUE. | 358 |
| `mercado_sniim` | str | True si el SNIIM reporta precios de un mercado en ese municipio. | False |
| `archivos_bronce` | str | Linaje: archivos de data/bronce de los que sale la fila (separados por ;). | denue_colima_722_20261109T081242Z.csv |
| `ingesta_min` | str | Linaje: primera fecha de ingesta (UTC) de los registros de bronce usados. | 2026-11-09T08:12:42Z |
| `ingesta_max` | str | Linaje: última fecha de ingesta (UTC) de los registros de bronce usados. | 2026-11-09T08:12:42Z |

## `precio_tortilla_mensual.csv`

E4: precio mensual del kilo de tortilla de maíz en tortillerías de Colima (SNIIM).

Filas: **81**

| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `mes` | str | Mes aaaa-mm. | 2020-01 |
| `ciudad` | str | Ciudad levantada por el SNIIM (Colima, capital). | Colima |
| `canal` | str | tortillerias (donde compra el taquero). | tortillerias |
| `precio_kg` | str | Mediana de los precios diarios del mes ($/kg). | 17.0 |
| `precio_min` | str | Precio diario más bajo del mes. | 17.0 |
| `precio_max` | str | Precio diario más alto del mes. | 17.0 |
| `dias_levantados` | str | Días con precio publicado en el mes. | 13 |
| `archivos_bronce` | str | Linaje: archivos de data/bronce de los que sale la fila (separados por ;). | sniim_tortilla_historico_20261202T184943Z.csv |
| `ingesta_min` | str | Linaje: primera fecha de ingesta. | 2026-12-02T18:49:43Z |
| `ingesta_max` | str | Linaje: última fecha de ingesta. | 2026-12-02T18:49:43Z |

## `precios_mensuales.csv`

Precio mensual por insumo en los Centros de distribución de Colima (reducción de diario a mensual).

Filas: **669**

| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `mes` | str | Mes en formato aaaa-mm. | 2020-01 |
| `insumo` | str | Insumo normalizado (ver dim_insumo). | aguacate |
| `tipo` | str | Subcategoría del insumo. | fruta |
| `canasta` | str | Categoría del insumo. | taquera |
| `precio_mediana` | str | Mediana mensual del precio frecuente (MXN/kg); en meses imputados, interpolación lineal. | 55.0 |
| `precio_promedio` | str | Promedio mensual del precio frecuente (MXN/kg); vacío en meses imputados. | 48.56 |
| `precio_min` | str | Mínimo de los precios mínimos del mes (MXN/kg). | 40.0 |
| `precio_max` | str | Máximo de los precios máximos del mes (MXN/kg). | 55.0 |
| `n_registros` | str | Registros diarios válidos usados en el mes. | 9 |
| `n_atipicos` | str | Registros del mes marcados como atípicos (z robusto > 3.5). | 0 |
| `imputado` | str | True si el mes no tuvo publicación y se rellenó. | False |
| `metodo` | str | observado o interpolacion_lineal. | observado |
| `archivos_bronce` | str | Linaje: archivos de data/bronce de los que sale la fila (separados por ;). | sniim_historico_20261109T080451Z.csv |
| `ingesta_min` | str | Linaje: primera fecha de ingesta (UTC) de los registros de bronce usados. | 2026-11-09T08:04:51Z |
| `ingesta_max` | str | Linaje: última fecha de ingesta (UTC) de los registros de bronce usados. | 2026-11-09T08:04:51Z |

## `indice_costo_taco.csv`

Índice de Costo del Taco: canasta de 8 insumos con pesos iguales, base promedio 2021 = 100.

Filas: **81**

| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `mes` | str | Mes en formato aaaa-mm. | 2020-04 |
| `indice` | str | Valor del índice (100 = costo promedio de 2021). | 90.85 |
| `variacion_mensual_pct` | str | Cambio porcentual contra el mes anterior. | 12.24 |
| `variacion_anual_pct` | str | Cambio porcentual contra el mismo mes del año anterior. | -3.58 |
| `costo_canasta_kg` | str | Suma de la mediana mensual de los 8 insumos (1 kg de cada uno, MXN). | 205.5 |
| `insumos_imputados` | str | Insumos cuyo precio de ese mes fue imputado. | cebolla |
| `archivos_bronce` | str | Linaje: archivos de data/bronce de los que sale la fila (separados por ;). | sniim_historico_20261109T080451Z.csv |
| `ingesta_min` | str | Linaje: primera fecha de ingesta (UTC) de los registros de bronce usados. | 2026-11-09T08:04:51Z |
| `ingesta_max` | str | Linaje: última fecha de ingesta (UTC) de los registros de bronce usados. | 2026-11-09T08:04:51Z |

## `competencia_municipio.csv`

Negocios de comida por municipio y tipo de negocio (DENUE, sin datos personales).

Filas: **116**

| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `municipio_clave` | str | Clave INEGI del municipio. | 06001 |
| `municipio` | str | Nombre del municipio. | Armería |
| `tipo_negocio` | str | Tipo de negocio derivado de la clase SCIAN. | taqueria |
| `negocios` | str | Número de establecimientos. | 97 |
| `micro` | str | Establecimientos con 0 a 10 personas. | 97 |
| `semifijos` | str | Establecimientos semifijos (puestos). | 24 |
| `pct_micro` | str | Porcentaje de micronegocios del tipo en el municipio. | 100.0 |
| `pct_del_municipio` | str | Porcentaje que representa el tipo dentro del municipio. | 27.1 |
| `archivos_bronce` | str | Linaje: archivos de data/bronce de los que sale la fila (separados por ;). | denue_colima_722_20261109T081242Z.csv |
| `ingesta_min` | str | Linaje: primera fecha de ingesta (UTC) de los registros de bronce usados. | 2026-11-09T08:12:42Z |
| `ingesta_max` | str | Linaje: última fecha de ingesta (UTC) de los registros de bronce usados. | 2026-11-09T08:12:42Z |

## `geo_municipios.csv`

Indicadores espaciales por municipio: límites del Marco Geoestadístico + puntos del DENUE.

Filas: **10**

| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `municipio_clave` | str | Clave INEGI del municipio (Marco Geoestadístico). | 06001 |
| `municipio` | str | Nombre del municipio. | Armería |
| `area_km2` | str | Área continental en km², medida en UTM 13N (EPSG:32613). | 419.1 |
| `escuela` | str | Escuelas (SCIAN 611) dentro del polígono. | 47 |
| `salud` | str | Consultorios públicos, centros sin hospitalización y hospitales dentro del polígono. | 7 |
| `taqueria_fija` | str | Taquerías fijas del DENUE dentro del polígono. | 73 |
| `taqueria_semifija` | str | Taquerías semifijas del DENUE dentro del polígono. | 24 |
| `taquerias` | str | Total de taquerías registradas. | 97 |
| `afluencia` | str | Escuelas + salud (generadores de afluencia). | 54 |
| `taquerias_km2` | str | Taquerías por km². | 0.231 |
| `afluencia_km2` | str | Generadores de afluencia por km². | 0.129 |
| `afluencia_por_taqueria` | str | Afluencia por taquería registrada. | 0.56 |
| `pct_semifijas` | str | Porcentaje de taquerías que son semifijas. | 24.7 |
| `fuente` | str | Fuente de origen con su organismo (atribución exigida por los términos del INEGI). | DENUE (taquerías y afluencia) + Marco Geoestadístico |
| `archivos_bronce` | str | Linaje: archivos de data/bronce de los que sale la fila (separados por ;). | denue_afluencia_colima_20261120T144104Z.csv;denue_colima_722_20261109T081242Z.csv;mgem_colima_20261120T144105Z.geojson |
| `capturado_utc` | str | Linaje: fecha y hora UTC de ingesta del archivo de bronce. | 2026-11-20 14:41:05.715 |

## `geo_zonas.csv`

Cuadrícula de 1 km: afluencia contra competencia registrada (índice relativo, no conteo).

Filas: **254**

| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `celda` | str | Identificador de la celda (columna_fila en km de UTM 13N). | 562_2114 |
| `municipio_clave` | str | Municipio donde cae el centro de la celda. | 06007 |
| `latitud` | str | Latitud del centro de la celda (WGS84). | 19.12261 |
| `longitud` | str | Longitud del centro de la celda (WGS84). | -104.40575 |
| `escuela` | str | Escuelas en la celda. | 4 |
| `salud` | str | Centros de salud y hospitales en la celda. | 0 |
| `afluencia` | str | Escuelas + salud. | 4 |
| `taqueria_fija` | str | Taquerías fijas en la celda. | 1 |
| `taqueria_semifija` | str | Taquerías semifijas en la celda. | 0 |
| `taquerias_registradas` | str | Fijas + semifijas. | 1 |
| `presion_demanda` | str | afluencia / (taquerías registradas + 1). | 2.0 |
| `categoria_zona` | str | alta, media o baja por terciles; afluencia insuficiente si hay menos de 3 puntos. | alta |
| `fuente` | str | Fuente de origen con su organismo (atribución exigida por los términos del INEGI). | DENUE (taquerías y afluencia) |
| `archivos_bronce` | str | Linaje: archivos de data/bronce de los que sale la fila (separados por ;). | denue_afluencia_colima_20261120T144104Z.csv;denue_colima_722_20261109T081242Z.csv;mgem_colima_20261120T144105Z.geojson |
| `capturado_utc` | str | Linaje: fecha y hora UTC de ingesta del archivo de bronce. | 2026-11-20 14:41:04+00:00 |

## `perfiles_celdas.csv`

E3: matriz multivariada por celda de 1 km (7 variables), componentes principales y perfil.

Filas: **219**

| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `celda` | str | Identificador de la celda (columna_fila en km de UTM 13N). | 563_2112 |
| `grupo` | str | Grupo de E0: Colima, Villa de Álvarez, Manzanillo, Tecomán o Resto del estado. | Manzanillo |
| `municipio_clave` | str | Municipio donde cae el centro de la celda (Marco Geoestadístico). | 06007 |
| `latitud` | str | Latitud del centro de la celda (WGS84). | 19.1045 |
| `longitud` | str | Longitud del centro de la celda (WGS84). | -104.3963 |
| `negocios` | str | Negocios de preparación de alimentos (DENUE 722) en la celda. | 16 |
| `afluencia` | str | Escuelas y centros de salud en la celda. | 0 |
| `dist_competidor_m` | str | Distancia media de cada negocio a su competidor más cercano (m). | 18.687868226494018 |
| `log_negocios` | str | ln(negocios). | 2.772588722239781 |
| `pct_micro` | str | % de negocios con 0 a 5 personas. | 43.75 |
| `log_dist_competidor` | str | ln(distancia media al competidor más cercano). | 2.927874555384549 |
| `diversidad_giros` | str | Entropía de Shannon de los tipos de negocio (0 = un solo giro). | 0.6019239717322895 |
| `log_afluencia` | str | ln(1 + afluencia). | 0.0 |
| `pct_semifijos` | str | % de negocios semifijos. | 0.0 |
| `pct_taquerias` | str | % de negocios que son taquerías. | 0.0 |
| `pc1` | str | Puntaje en el componente 1 (Centralidad comercial). | -1.7791 |
| `pc2` | str | Puntaje en el componente 2 (Antojo de barrio). | -4.2271 |
| `perfil` | str | Cuadrante del mapa de perfiles (alto o bajo en cada componente). | Centralidad comercial bajo · Antojo de barrio bajo |
| `fuente` | str | Fuente de origen con su organismo. | INEGI, DENUE y Marco Geoestadístico |
| `archivos_bronce` | str | Linaje: archivos de data/bronce de los que sale la fila (separados por ;). | denue_colima_722_20261109T081242Z.csv;denue_afluencia_colima_20261120T144104Z.csv;mgem_colima_20261120T144105Z.geojson |
| `capturado_utc` | str | Linaje: fecha y hora UTC de ingesta más reciente de los negocios de la celda. | 2026-11-09 08:12:42+00:00 |

## `geo_puntos.csv`

Puntos para el mapa, sin nombres ni domicilios.

Filas: **3,278**

| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `clee` | str | Clave única del establecimiento en el DENUE. | 06007722514005991000000000U1 |
| `categoria` | str | taqueria_fija, taqueria_semifija, escuela o salud. | taqueria_fija |
| `municipio_clave` | str | Municipio que declara el DENUE. | 06007 |
| `latitud` | str | Latitud (WGS84). | 19.12192543 |
| `longitud` | str | Longitud (WGS84). | -104.35180535 |
| `capturado_utc` | str | Linaje: fecha y hora UTC de ingesta del archivo de bronce. | 2026-11-09 08:12:42+00:00 |
| `municipio_clave_marco` | str | Municipio donde cae el punto según el Marco Geoestadístico. | 06007 |
| `municipio_marco` | str | Nombre de ese municipio. | Manzanillo |
| `fuente` | str | Fuente de origen con su organismo (atribución exigida por los términos del INEGI). | DENUE preparación de alimentos |
| `archivos_bronce` | str | Linaje: archivos de data/bronce de los que sale la fila (separados por ;). | denue_colima_722_20261109T081242Z.csv;mgem_colima_20261120T144105Z.geojson |

## `linaje.csv`

Catálogo de linaje: cada archivo de bronce que alimenta cada tabla de oro.

Filas: **102**

| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `tabla_oro` | str | Tabla de oro. | comparacion_modelos |
| `fuente` | str | Fuente del archivo de bronce. | sniim |
| `archivo_bronce` | str | Nombre del archivo de bronce. | sniim_diario_20261113T215740Z.csv |
| `ruta_bronce` | str | Ruta en el repositorio. | data/bronce/sniim/fecha=2026-11-13/sniim_diario_20261113T215740Z.csv |
| `capturado_utc` | str | Fecha y hora UTC de ingesta. | 2026-11-13T21:57:40.536907+00:00 |
| `registros_bronce` | str | Registros del archivo al capturarlo. | 24 |
| `sha256_registrado` | str | SHA-256 guardado en el .meta.json al capturar. | 268a702e70c238261055ad4ec0208a6053e344cb744ac9070c09c5d57bd982b6 |
| `sha256_actual` | str | SHA-256 recalculado en esta corrida. | 268a702e70c238261055ad4ec0208a6053e344cb744ac9070c09c5d57bd982b6 |
| `integro` | str | True si ambos SHA-256 coinciden. | True |

## `pronostico.csv`

Serie observada y pronóstico del Índice de Costo del Taco (ver contrato abajo).

Filas: **84**

| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `mes` | str | Mes aaaa-mm. | 2020-04 |
| `valor` | str | Índice observado o pronosticado. | 90.85 |
| `tipo` | str | observado o pronostico. | observado |
| `li_95` | str | Límite inferior del intervalo de 95 %. | 141.63 |
| `ls_95` | str | Límite superior del intervalo de 95 %. | 182.7 |
| `modelo` | str | Modelo elegido. | Holt-Winters |
| `derivado_de` | str | Linaje: tabla de oro de la que se deriva (hereda su archivos_bronce). | indice_costo_taco |

## `comparacion_modelos.csv`

Errores de cada modelo en los 12 meses de prueba.

Filas: **4**

| Columna | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `modelo` | str | SES, Holt, Holt-Winters o ARIMA. | Holt-Winters |
| `mae` | str | Error absoluto medio. | 14.524 |
| `rmse` | str | Raíz del error cuadrático medio. | 17.158 |
| `mape` | str | Error porcentual absoluto medio. | 10.856 |
| `aic` | str | Criterio de información de Akaike. | 547.356 |
| `detalle` | str | Orden del ARIMA. | orden (2, 1, 0) |
| `elegido` | str | True en el de menor RMSE. | True |
| `derivado_de` | str | Linaje: tabla de oro de la que se deriva. | indice_costo_taco |

## Contrato del pronóstico (lo escribe el cuaderno de pronóstico, lo lee el tablero)

`pronostico.csv`: serie objetivo `indice_costo_taco.indice`.

| Columna | Tipo | Descripción |
|---|---|---|
| `mes` | texto aaaa-mm | Mes. |
| `valor` | float | Índice observado o pronosticado. |
| `tipo` | texto | `observado` o `pronostico`. |
| `li_95` | float | Límite inferior del intervalo de 95% (vacío en observados). |
| `ls_95` | float | Límite superior del intervalo de 95% (vacío en observados). |
| `modelo` | texto | Modelo elegido (SES, Holt, Holt-Winters o ARIMA). |

`comparacion_modelos.csv`: una fila por modelo con `modelo`, `mae`, `rmse`, `mape` (sobre los 12 meses de prueba), `aic`, `detalle` (orden del ARIMA) y `elegido` (True en el de menor RMSE). Los escribe `pipeline/pronostico.py`.
