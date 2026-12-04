# Reporte técnico final · Observatorio Antojo Colima

**Proyecto integrador Trusted Data Lab · Etapa 4 (Demo Day)**  
Ingeniería de Datos, Análisis Estadístico y Calidad en los Sistemas de Información · Tecnológico de Colima · diciembre de 2026  
Equipo: Carol Ivette Rodríguez Lepe y Avlix Eduardo Jiménez Cuevas  
Repositorio: <https://github.com/carolivettte/tdl-antojo-colima> · Sitio: <https://carolivettte.github.io/tdl-antojo-colima/>

---

## Resumen ejecutivo

Antojo Colima es un observatorio de datos para taquerías de Colima. Cada día captura precios oficiales del SNIIM (Secretaría de Economía) y usa el directorio y la cartografía del INEGI. Los datos pasan por capas bronce → plata → oro con una puerta de calidad y linaje SHA-256, y se publican en un sitio que le dice al taquero **cuánto le cuesta hoy un taco, cuándo le conviene una promoción, qué esperar los próximos meses y dónde hay clientes y competencia**.

| Lo que se midió | Valor |
|---|---|
| Historia de precios | 81 meses (enero 2020 a hoy), 8 insumos de la salsa y la guarnición, más 983 días del precio de la tortilla |
| Negocios y lugares de afluencia | 7,397 negocios de comida y 1,235 escuelas y clínicas públicas (DENUE) |
| Puerta de calidad | 99.94 % de los precios válidos; 3 registros en cuarentena con su motivo |
| Disponibilidad de la captura | 24 de 25 días exitosos (99.1 %) |
| Sello TDL | 6 de 6 criterios, con un tercero que reproduce las tablas de oro desde bronce |
| Optimización | −93.3 % de tiempo y −86.3 % de memoria cuando no llegan datos nuevos; errores silenciosos de lectura de 5.0 % a 0 % |

**Tres hallazgos.** (1) De febrero a abril la canasta sale hasta 7.9 % más barata que el promedio del año: es la temporada para promociones. (2) Después del brinco de noviembre de 2026 (+40 % en un mes), el modelo espera para enero unos $288 por la canasta, 12 % menos, con un rango probable amplio ($228 a $348). (3) La competencia es distinta en cada municipio: la mitad de las zonas de Villa de Álvarez son «concurridas y taqueras» y el 30 % de las de Manzanillo son «periferia con poca oferta».

---

## 1. Qué problema resuelve y a quién

**Pregunta central.** ¿En qué meses le conviene a una taquería de Colima hacer promociones o ajustar precios, según lo que le cuestan sus insumos y lo que hace su competencia?

**Cliente.** El dueño de una taquería pequeña o mediana de Colima, sin conocimientos de análisis de datos. En E0 la propuesta incluía también cafeterías; por indicación del docente nos enfocamos primero en taquerías, porque el SNIIM sí publica sus insumos y la calculadora necesita precios oficiales. Las cafeterías quedan como siguiente paso (sección 9).

**Qué recibe el cliente.** Un sitio web que se actualiza solo después de cada captura, con: la canasta en pesos, el precio de cada insumo contra su precio normal, una calculadora del costo de un taco (con un ticket que explica cada cuenta), un simulador de promociones, un calendario de temporadas, un pronóstico, un mapa de competencia con interpretación por municipio y un reporte del mes en PDF con las secciones que elija.

---

## 2. Arquitectura

```
FUENTES OFICIALES        CAPTURA (GitHub Actions)          CAPAS DE DATOS                  SALIDAS
SNIIM precios     --+    extractor ético:                  bronce (tal cual, SHA-256)      sitio web (Pages)
SNIIM tortilla    --+--> robots.txt, pausa 1.5 s,   -->    puerta de calidad (Pandera) --> tablero técnico
DENUE (INEGI)     --+    reintentos, deduplicación         plata | cuarentena con motivo   dataset abierto
Marco Geo (INEGI) --+    diario 16:15 UTC + respaldo       oro (modelo + linaje)           reporte del mes
```
| Carpeta | Qué hay |
|---|---|
| `config/` | Parámetros de las fuentes (`fuentes.yaml`) y recetas de la calculadora (`recetas.yaml`) |
| `extractores/` | Un módulo por fuente y el extractor ético base (`base.py`) |
| `pipeline/` | Bronce → plata (puerta de calidad) → oro, capa geoespacial, perfiles PCA, pronóstico y linaje |
| `scripts/` | Captura, respaldo, fiabilidad, ISO 25010 y 25012, observabilidad, reproducibilidad, Sello, publicación del dataset y exportación del sitio |
| `data/` | `bronce/` (nunca se modifica), `plata/`, `cuarentena/`, `oro/` y `bitacora/` |
| `web/` | Sitio del observatorio (HTML, CSS y JS sin servidor; Chart.js y Leaflet incluidos en `web/vendor/`) |
| `tablero/` | Vista técnica en Streamlit: puerta de calidad, fiabilidad, plano PCA y MANOVA |
| `calidad/` | PSP, auditorías, normas ISO, modelos de proceso, Sello TDL y optimización |
| `tests/` | 78 pruebas automáticas (cobertura de 86.6 % en `pipeline/`) |

Tres flujos de GitHub Actions operan el sistema:

| Flujo | Cuándo corre | Qué hace |
|---|---|---|
| `captura.yml` | Todos los días a las 16:15 UTC; cron-job.org lo dispara de respaldo a las 10:30 de Colima | Captura → puerta de calidad → oro → respaldo → fiabilidad → ISO 25012 → observabilidad → commit de los datos |
| `ci.yml` | En cada push y Pull Request | ruff, pytest con cobertura ≥ 80 %, puerta de calidad, reproducibilidad, linaje, respaldo, pip-audit y gitleaks |
| `pagina.yml` | Después de cada captura y cuando cambia `web/` | Exporta oro a `web/datos/` y publica el sitio en GitHub Pages |

---

## 3. Fuentes de datos

| Fuente | Qué aporta | Acceso | Frecuencia | Volumen | Datos personales |
|---|---|---|---|---|---|
| SNIIM precios (Secretaría de Economía) | Precio por kilo de 8 insumos en las centrales de Colima | Consulta pública, sin token | Diaria (el SNIIM publica 2 veces por semana) | 5,813 filas desde 2020 | No tiene |
| SNIIM tortilla | Kilo de tortilla en tortillerías de Colima | Consulta pública, sin token | Diaria (publica lunes, miércoles y viernes) | 983 días desde 2020 | No tiene |
| DENUE negocios, SCIAN 722 (INEGI) | Giro, tamaño y coordenada de cada negocio de comida | API con token gratuito | Fotografía por edición | 7,397 negocios | Razón social, teléfono, correo y web: se eliminan al capturar |
| DENUE afluencia (INEGI) | Escuelas y salud pública | API con token | Fotografía | 1,235 puntos | Se elimina el nombre; se excluyen consultorios privados |
| Marco Geoestadístico (INEGI) | Límites de los 10 municipios | Servicio web, sin token | Una descarga | 10 polígonos | No tiene |

La justificación técnica, la estructura, las transformaciones, los límites de peticiones, la cobertura histórica, el cumplimiento de `robots.txt`, los términos de uso y el tratamiento de datos personales de cada fuente están en la [ficha técnica por fuente](E3/ficha-tecnica-fuentes.md). Las copias fechadas de `robots.txt` están en `docs/etica/robots/` y el análisis ético en [etica-datos.md](etica-datos.md).

---

## 4. Cómo reproducir el observatorio (para un tercero)

**Requisitos.** Git, Python 3.11 o 3.12 y conexión a internet. Un token gratuito del INEGI solo se necesita para volver a capturar el DENUE; todo lo demás funciona con los datos versionados.

```bash
git clone https://github.com/carolivettte/tdl-antojo-colima.git
cd tdl-antojo-colima
python -m venv .venv
source .venv/bin/activate              # en Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Paso 1 · Comprobar que todo reproduce (sin internet).** Reconstruye oro desde bronce en una copia limpia y compara tabla por tabla.

```bash
python -m scripts.reproducir            # debe terminar con "reproducible": true
python -m scripts.rastrear --verificar  # cada archivo de bronce coincide con su SHA-256
pytest -q --cov=pipeline                # 78 pruebas
```

**Paso 2 · Correr el pipeline.** Es incremental: si nada cambió desde la última corrida no recalcula (huella de entrada SHA-256); `--forzar` reconstruye todo.

```bash
python -m pipeline.ejecutar --forzar
```

Al terminar imprime la puerta de calidad por fuente (registros en bronce, a plata y a cuarentena, con su tasa de validez) y las tablas de oro con su número de filas.

**Paso 3 · Capturar datos nuevos.**

```bash
cp .env.example .env                    # pegar el token del INEGI en INEGI_TOKEN (no se sube a GitHub)
python -m scripts.captura diaria        # últimos 7 días del SNIIM y tortilla del mes
python -m scripts.captura historico     # serie histórica del SNIIM (una vez)
python -m scripts.captura tortilla      # serie histórica de la tortilla (una vez, ~3 minutos)
python -m scripts.captura denue         # fotografía del DENUE (requiere token)
python -m scripts.captura geo           # afluencia del DENUE y Marco Geoestadístico (requiere token)
```

**Paso 4 · Ver los resultados.**

```bash
python -m scripts.exportar_web          # oro -> web/datos/
python -m http.server 8000 -d web       # sitio en http://localhost:8000
pip install -r tablero/requirements.txt
streamlit run tablero/app.py            # vista técnica en http://localhost:8501
```

**Paso 5 · Medir la calidad.**

```bash
python -m scripts.iso25012              # calidad de los datos de oro
python -m scripts.iso25010              # calidad del sistema (corre pruebas, pipeline y revisa el sitio)
python -m scripts.observabilidad        # 5 pilares de observabilidad
python -m scripts.sello                 # evidencia del Sello TDL
```

---

## 5. Cómo operar el observatorio día a día

**Puesta en marcha en GitHub (una vez).** (1) Guardar el token en *Settings → Secrets and variables → Actions* como `INEGI_TOKEN`. (2) En *Settings → Pages → Source* elegir «GitHub Actions». (3) En cron-job.org, crear un disparador diario de respaldo que llame a `workflow_dispatch` de `captura.yml` con `origen = cron externo`.

**Revisión diaria (2 minutos).** En la pestaña *Actions*, la corrida de «Captura diaria» debe estar en verde. En el sitio, la línea «Datos actualizados el …» debe tener la fecha del día. `data/bitacora/ejecuciones.csv` registra cada captura con su estado, registros y duración; si una captura no trajo nada nuevo, lo dice («sin cambios») y no escribe bronce.

**Qué hacer cuando algo falla.**

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| La captura no corrió a su hora | El schedule de GitHub no se disparó | El respaldo de cron-job.org la corre a las 10:30; si tampoco, *Actions → Captura diaria → Run workflow* |
| Captura en rojo con error 429 o sin respuesta | El SNIIM o el INEGI saturado o caído | El extractor ya reintenta con espera; volver a correrla más tarde. El sitio sigue con la última captura buena |
| Error de token en `denue` o `geo` | Token vencido o mal copiado | Generar otro en el INEGI y actualizar el secreto `INEGI_TOKEN` |
| La puerta de calidad manda registros a cuarentena | Precio fuera de rango, regla mínimo ≤ frecuente ≤ máximo o catálogo | Revisar `data/cuarentena/` (cada registro trae su motivo); no se borran, se corrigen en la fuente o en el catálogo |
| Integración continua en rojo por reproducibilidad | Se subió bronce sin las tablas de oro que genera | Correr `python -m pipeline.ejecutar` y subir también `data/oro/` y `data/plata/` de la fuente nueva |
| El sitio no se actualiza | Pages no está activado o falló `pagina.yml` | Revisar *Actions → Sitio web*; volver a correrlo |

**Respaldo y restauración.** Cada captura genera un ZIP de bronce y prueba restaurarlo (`python -m scripts.respaldo`); la bitácora de respaldos queda en `data/bitacora/`.

**Cambios frecuentes.**

- *Agregar un insumo del SNIIM:* añadirlo al catálogo de `config/fuentes.yaml` y `pipeline/catalogos.py`, correr `captura historico` y el pipeline.
- *Ajustar la calculadora:* las recetas de referencia (gramos por taco, tacos por kilo, precios de ejemplo de la carne) están en `config/recetas.yaml`.
- *Publicar una versión nueva del dataset:* `python -m scripts.publicar_dataset` arma el paquete con la datasheet y la licencia CC BY 4.0, y se sube como Release; se niega a empaquetar si encuentra una columna personal.
- *Agregar una fuente:* un módulo en `extractores/` que herede del extractor ético, su esquema en `pipeline/esquemas.py`, su paso en `pipeline/plata.py` y `pipeline/oro.py`, sus pruebas en `tests/` y su sección en la ficha técnica. La fuente de tortilla de E4 sirve de ejemplo completo.

**Plan B para el Demo Day.** Si falla una API, se usa la última captura versionada; si falla internet, el sitio corre local (`python -m http.server 8000 -d web`); si todo falla, video grabado del flujo.

---

## 6. Calidad y confianza

- **Puerta de calidad (Pandera).** Tipos, rangos plausibles por insumo, catálogos, presentación en kilogramo, regla de negocio mínimo ≤ frecuente ≤ máximo, CLEE única, coordenadas dentro del estado y privacidad. Lo que falla va a cuarentena con su motivo; los atípicos se marcan con un z robusto, no se borran. La puerta cuadra: bronce = plata + cuarentena + duplicados resueltos.
- **Linaje.** Cada fila de oro lleva los archivos de bronce de los que sale; `scripts.rastrear` recorre oro → plata → bronce y verifica el SHA-256 de cada archivo.
- **Sello TDL: 6 de 6.** Disponibilidad, completitud de oro (100 %), cobertura de pruebas, 0 secretos expuestos, 0 hallazgos críticos abiertos y reproducibilidad por un tercero ([sello-tdl.md](../calidad/sello-tdl.md)).
- **ISO/IEC 25010 y 25012.** Mediciones automáticas del sistema y de los datos de oro en cada corrida ([calidad/](../calidad/)).
- **Optimización medida** ([optimizacion.md](E3/optimizacion.md)). Sin datos nuevos: 8.15 s → 0.54 s y 251 MB → 34 MB; reconstrucción completa: 8.06 s → 7.64 s; filas mal leídas sin aviso: 5.0 % → 0 %; 41 capturas → 13 gracias a la deduplicación; las tablas de oro no cambiaron.
- **Seguridad y privacidad.** El token vive solo como secreto; gitleaks y pip-audit corren en cada cambio; ningún nombre, teléfono, correo ni domicilio llega a oro, al sitio ni al dataset.
- **Auditorías.** Recibimos una auditoría cruzada en E3 (1 hallazgo menor, cerrado) y una pre-auditoría en las sesiones 54 y 55 (4 de 4 puntos cumplen; la observación de enlaces a commits se corrigió en `4163b5e`).

---

## 7. Resultados

**Hallazgo 1 · Cuándo promocionar.** Mediana 2020-2025 de cuánto se aleja cada mes del promedio de su año: abril −7.9 %, febrero −7.7 %, marzo −5.6 %; los más caros son diciembre (+5.9 %), julio (+4.9 %) y septiembre (+4.2 %). Es una tendencia, no una garantía: noviembre de 2026 subió 40 % cuando un noviembre normal sube menos de 1 %.

**Hallazgo 2 · Lo que viene.** Se compararon 4 modelos (ARIMA, Holt-Winters, suavizamiento simple y Holt) por su error en los últimos 12 meses; el elegido, ARIMA(2,1,0), tiene un error medio de 9.4 %. Para enero de 2027 espera un índice de 140.0 (rango 95 %: 110.7 a 169.2), que en pesos equivale a unos $288 por la canasta, 12 % menos que en noviembre (rango $228 a $348). Se comunica como guía, no como promesa.

**Hallazgo 3 · Dónde vender.** Con 7 variables por celda de 1 km (219 celdas) y un PCA, los ejes «Centralidad comercial» (37 % de la varianza) y «Antojo de barrio» (25 %) dan 4 tipos de zona. La MANOVA por permutaciones (Pillai = 0.32, p = 0.0004) confirma que los municipios difieren en el perfil completo. Villa de Álvarez tiene 50 % de zonas «concurridas y taqueras»; Manzanillo, 30 % de «periferia con poca oferta»; Colima, la mayor demanda por taquería (8.5 escuelas o clínicas por cada 10 taquerías).

**Calculadora del taco.** Para un taco de asada con los supuestos de referencia (carne a $200/kg, 28 tacos por kilo, 2 tortillas de 45 por kilo, salsa y guarnición del SNIIM, 10 % de extras), el costo es $10.87: la carne es el 66 %, la tortilla el 12 % y las verduras el 13 %. Si se vende a $25, quedan $14.13 por taco después de insumos. Los supuestos están en `config/recetas.yaml`, el taquero los cambia y la [documentación del sitio](E4/sitio-web.md) explica cada fórmula.

### 7.1 Limpieza: qué se corrige y qué no

- **Atípicos:** se marcan con un z robusto contra los 120 días anteriores y **no se borran**; se descartó el IQR global porque marcaba como error la escasez real del aguacate en 2022. A cuarentena solo va lo imposible (mínimo > máximo).
- **Meses sin publicación** (por ejemplo, junio a agosto de 2020): interpolación lineal, elegida porque al ocultar meses conocidos se equivocó 10 %, contra 13 a 24 % del arrastre, la media y la spline. Cada mes imputado queda marcado.
- **Duplicados:** la misma fecha, insumo y mercado capturados dos veces se resuelven en plata; la puerta cuadra bronce = plata + cuarentena + duplicados resueltos.
- **Lectura del SNIIM:** desde E2 el extractor usa `lxml`, porque `html.parser` juntaba celdas sin avisar (defecto 30 de Avlix), y desde E3 una lectura robusta bajó las filas mal leídas sin aviso de 5.0 % a 0 %.

### 7.2 Supuestos de cada análisis y cómo se revisaron

| Análisis | Supuesto | Cómo se revisó | Resultado | Qué se hizo |
|---|---|---|---|---|
| Calendario de precios (hallazgo 1) | El patrón por mes se repite entre años | Mediana de 6 años (2020-2025) por mes, sin suponer normalidad | Es una tendencia con 6 datos por mes | Se comunica como tendencia, no como garantía; noviembre de 2026 la rompió |
| Descomposición de la serie | Aditiva o multiplicativa | Correlación entre nivel y amplitud de cada año | −0.73: la amplitud no crece con el nivel | Modelo aditivo (STL) |
| Pronóstico ARIMA(2,1,0) (hallazgo 2) | Estacionariedad | ADF y KPSS en nivel y en primera diferencia | No estacionaria en nivel; sí en la diferencia | d = 1; p y q por AIC, elegido entre 4 modelos por error fuera de muestra |
| | Residuos sin autocorrelación | Ljung-Box (12 rezagos) | p = 0.59 | Cumple |
| | Varianza constante | ARCH de Engle y Levene (1.ª contra 2.ª mitad) | p = 0.66 y p = 0.51 | Cumple |
| | Normalidad de los residuos | Shapiro-Wilk | W = 0.970, p = 0.064 (no se rechaza al 5 %, pero está cerca) | El intervalo de 95 % se presenta como aproximado: puede quedarse corto en meses de crisis |
| Experimento factorial del extractor (E2) | Normalidad, varianza igual e independencia de los residuos | Shapiro-Wilk, Levene y Durbin-Watson; Box-Cox | En escala original: p = 0.084, 0.98 y DW = 1.71; Box-Cox λ = −0.156 | Análisis en log(tiempo) con la sesión como bloque; en el bifactorial: Shapiro p = 0.52, Levene p = 0.80, DW = 2.39. La mejora se confirmó con corridas intercaladas (predicho 3.14 a 3.59 veces, observado 3.46) |
| Índice de afluencia (E2) | Que mida demanda real | Comparación contra los puestos semifijos registrados | Spearman ρ = 0.40, p ≈ 5×10⁻¹¹ | Se publica como índice relativo; celdas con menos de 3 generadores no se clasifican |
| PCA (hallazgo 3) | Variables comparables entre sí | Estandarización (matriz de correlaciones); el PCA no exige normalidad | Kaiser: 2 componentes con autovalor > 1, 61.8 % de la varianza | Ejes con nombre de negocio: «Centralidad comercial» (37 %) y «Antojo de barrio» (25 %) |
| MANOVA (hallazgo 3) | Normalidad multivariada | Mardia, Henze-Zirkler y Q-Q de Mahalanobis | Rechazada (p < 0.001), incluso transformando y sin atípicos | Se usa la traza de Pillai, la más robusta, y se confirma con 4,999 permutaciones (p = 0.0004), que no suponen distribución |
| | Covarianzas iguales entre grupos | M de Box | Rechazada (p ≈ 2×10⁻³⁴) | Igual que arriba; las celdas atípicas son mercados reales y no se eliminan |

Detalle de cada prueba: [E1_pronostico.ipynb](../laboratorio/E1_pronostico.ipynb), [E2_experimento.ipynb](../laboratorio/E2_experimento.ipynb) y [E3_multivariado.ipynb](../laboratorio/E3_multivariado.ipynb).

---

## 8. Modelo de negocio y sostenibilidad

| Plan | Precio | Qué incluye | Para qué sirve |
|---|---|---|---|
| Gratis | $0 | Sitio con precios del día, calculadora del taco, calendario, pronóstico y mapa | Atraer taqueros y demostrar el valor |
| Plan taquero | $149 al mes | Reporte mensual de su taquería, aviso cuando sube un insumo suyo y promociones calculadas cada mes | Ingreso principal |
| Convenio | $5,000 al mes | Asociaciones de comerciantes o ayuntamientos: reportes para sus agremiados y tablero de su municipio | Ingreso estable |

**Costos.** Operar cuesta unos $2,600 al mes: dominio y servicios ($600) y 10 horas de mantenimiento a $200. La captura, el pipeline y el sitio corren sin costo en GitHub Actions y GitHub Pages, y las fuentes son gratuitas.

**Punto de equilibrio.** 18 suscriptores del plan taquero ($2,682 al mes) o un solo convenio cubren la operación.

**Sostenibilidad técnica.** Todo el proceso es automático y está documentado para que un tercero lo opere (secciones 4 y 5). Los riesgos son externos: que el SNIIM cambie su página (lo detectan las pruebas y la puerta de calidad), que el INEGI cambie su API o que GitHub cambie sus límites gratuitos. El dataset abierto y el código permiten migrar sin perder la historia.

---

## 9. Limitaciones y trabajo futuro

- **Precios de mayoreo.** El SNIIM publica precios de centrales de abasto; el taquero puede pagar más. La calculadora lo dice y deja cambiar cada precio.
- **La carne no tiene fuente oficial** del corte que compra una taquería en Colima: el taquero la escribe y los valores de la receta son ejemplos.
- **Sin precios de la competencia.** El INEGI registra dónde están los negocios, no a cuánto venden. Siguiente paso: una encuesta por zona.
- **Recetas por validar** con taqueros reales (gramos por taco y tacos por kilo).
- **Cafeterías** y **avisos por WhatsApp**: siguientes pasos del producto y del plan de pago.

---

## 10. Relatoría final de aprendizaje

La relatoría completa, con la cronología de E0 a E4, las decisiones, los defectos más caros y la reflexión de cada integrante, está en [docs/relatoria-final.md](relatoria-final.md). Aquí va el resumen.

| Etapa | Fecha (tag) | Qué entregamos |
|---|---|---|
| E0 | 9 nov (`e0`) | Propuesta, entrevista con negocios, primeras capturas del SNIIM y el DENUE con GitHub Actions |
| E1 | 13 nov (`e1`) | Pipeline bronce → plata → oro con puerta de calidad, pronóstico del Índice de Costo del Taco y disponibilidad medida |
| E2 | 23 nov (`e2`) | Fuente geoespacial (afluencia y Marco Geoestadístico), experimento factorial del extractor, ISO 25010 y 25012, auditoría |
| E3 | 30 nov (`e3`) | Análisis multivariado (PCA y MANOVA), optimización medida, dataset abierto CC BY 4.0, Sello TDL 6 de 6 |
| E4 | 4 dic (`e4`) | Sitio propio para el cliente con calculadora, promociones y reporte del mes; fuente de tortilla; pre-auditoría; reporte de inteligencia; este reporte |

**PSP.** Carol registró 38.2 horas y 54 defectos; Avlix, 25.1 horas y 28 defectos. Los defectos más frecuentes fueron de función (24) y de documentación (20). Desde E3 estimamos el tiempo antes de cada tarea (error medio de 26 % y 29 %).

**Lo que aprendimos.**

- *Ingeniería de Datos.* Una puerta de calidad solo es confiable si cuadra (bronce = plata + cuarentena + duplicados). Optimizar empieza por medir el desperdicio: dos de cada tres capturas eran repetidas. Y una fuente nueva no está terminada hasta que su oro y su linaje reproducen en una copia limpia (lo aprendimos en E4, cuando la integración continua lo detectó).
- *Análisis Estadístico.* El bloqueo y las permutaciones cambian la conclusión cuando los supuestos no se cumplen. Un PCA sirve al cliente cuando sus ejes tienen nombre. Un pronóstico se comunica con su rango, no solo con su valor.
- *Calidad.* La disponibilidad se calcula con la bitácora, no se declara. Medir encuentra lo que revisar no encuentra. Y la calidad también es que el cliente entienda: la retroalimentación del docente nos hizo pasar del índice a pesos y de un tablero técnico a un sitio para el taquero.

**Lo que haríamos distinto.** Validar la receta y el precio con taqueros desde E0, estimar el tiempo desde la primera entrega y diseñar el producto para el cliente desde el inicio, no al final.

**Uso de IA generativa.** Usamos un asistente de IA (Claude) como apoyo para depurar errores de código y revisar la redacción de algunos documentos. El análisis, las mediciones y las decisiones son del equipo.

---

## Evidencias

- Ficha técnica por fuente: [docs/E3/ficha-tecnica-fuentes.md](E3/ficha-tecnica-fuentes.md) · Ética y privacidad: [docs/etica-datos.md](etica-datos.md)
- Optimización: [docs/E3/optimizacion.md](E3/optimizacion.md) · Sello TDL: [calidad/sello-tdl.md](../calidad/sello-tdl.md)
- Relatorías: [E1](relatoria-E1.md) · [E2](relatoria-E2.md) · [E3](relatoria-E3.md) · Pre-auditoría: [calidad/preauditoria-sesion55.md](../calidad/preauditoria-sesion55.md)
- Sitio y calculadora: [docs/E4/sitio-web.md](E4/sitio-web.md) · Dataset: Release [dataset-v1.0.1](https://github.com/carolivettte/tdl-antojo-colima/releases/tag/dataset-v1.0.1)
