# Entrega E4 · Observatorio Antojo Colima

Equipo: Carol Ivette Rodríguez Lepe · Avlix Eduardo Jiménez Cuevas · Etiqueta: `e4` · Tablero: <https://carolivettte.github.io/tdl-antojo-colima/> (vista técnica: <https://tdl-antojo-colima.streamlit.app/>) · Repositorio: <https://github.com/carolivettte/tdl-antojo-colima>

## Resumen en tres líneas

1. El observatorio le dice al taquero de Colima, en pesos, cuánto le cuesta hoy su taco, cuándo le conviene una promoción y cómo es la competencia de su zona, con precios oficiales del SNIIM y datos del INEGI que se capturan solos cada día.
2. Tres hallazgos: de febrero a abril los insumos están hasta 7.9 % más baratos; para enero esperamos la canasta en unos $288 (rango de $228 a $348) después del +40 % de noviembre; y la competencia difiere por municipio (Pillai = 0.32, p = 0.0004).
3. Sello TDL 6 de 6, dataset abierto CC BY 4.0, y un sitio con calculadora del taco, simulador de promociones y reporte del mes.

## Entregables de E4 (rúbrica única para las tres materias)

| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Pitch de 7 minutos con las tres preguntas del cliente | [Presentación (PDF)](pitch-antojo-colima.pdf) · [PowerPoint con notas del orador](pitch-antojo-colima.pptx) · [guion con tiempos y preguntas cruzadas](guion-demo-day.pdf) | Las diapositivas marcan cada pregunta: de dónde salen los datos, cómo sabemos que es cierto y por qué confiar |
| Demo en vivo: datos que llegan, pasan la puerta de calidad y actualizan el tablero | [Captura en Actions](https://github.com/carolivettte/tdl-antojo-colima/actions/workflows/captura.yml) → [reporte de la puerta](../../data/plata/reporte_puerta.json) → [sitio](https://carolivettte.github.io/tdl-antojo-colima/) | Plan B: el sitio corre local con la última captura y hay un video del flujo completo |
| Reporte de inteligencia de 2 páginas para el cliente | [reporte-inteligencia.pdf](reporte-inteligencia.pdf) ([Markdown](reporte-inteligencia.md)) | Tres hallazgos, qué tan seguros estamos de cada uno y 5 recomendaciones |
| Reporte técnico y relatoría final | [reporte-final.pdf](../reporte-final.pdf) ([Markdown](../reporte-final.md)) · [relatoria-final.md](../relatoria-final.md) | Reproducción paso a paso (sección 4), operación diaria con tabla de fallas (sección 5), supuestos de cada análisis (sección 7.2) |
| Modelo de negocio | [reporte-final.md §8](../reporte-final.md#8-modelo-de-negocio-y-sostenibilidad) · diapositiva 11 | Gratis, plan taquero de $149 al mes y convenio de $5,000 al mes; operar cuesta $2,600 al mes; equilibrio con 18 suscriptores |
| Bono: Sello TDL | [calidad/sello-tdl.md](../../calidad/sello-tdl.md) · sección «Datos» del sitio | 6 de 6 criterios, visibles en el sitio y en el README |
| Video de 2 minutos para el portafolio | <https://youtu.be/BEA_t-v5MGY> | Captura en Actions, puerta de calidad, sitio actualizado, calculadora, simulador, calendario, mapa y Sello |

## Ingeniería de Datos (4.2.3 Presentación de resultados)

| Criterio | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Fuente nueva: precio de la tortilla en Colima (SNIIM) de bronce a oro, con puerta de calidad, linaje y 9 pruebas | [`3435aaf`](https://github.com/carolivettte/tdl-antojo-colima/commit/3435aaf) · [`ff6929d`](https://github.com/carolivettte/tdl-antojo-colima/commit/ff6929d) · [ficha técnica](../E3/ficha-tecnica-fuentes.md) | 983 días desde 2020; alimenta la calculadora del taco |
| Producto publicado y automático | [sitio-web.md](sitio-web.md) · [pagina.yml](../../.github/workflows/pagina.yml) · PR [#27](https://github.com/carolivettte/tdl-antojo-colima/pull/27) | El sitio se publica solo después de cada captura |
| Un tercero reproduce y opera el observatorio | [reporte-final.md §4 y §5](../reporte-final.md#4-cómo-reproducir-el-observatorio-para-un-tercero) | `python -m scripts.reproducir` en cada corrida de CI |

## Análisis Estadístico (informe técnico ejecutivo y presentación oral)

| Criterio | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Hallazgos con incertidumbre comunicada honestamente | [reporte-inteligencia.md](reporte-inteligencia.md) | Cada hallazgo dice qué tan seguros estamos y qué no dice |
| Supuestos de cada análisis y cómo se revisaron | [reporte-final.md §7.2](../reporte-final.md#72-supuestos-de-cada-análisis-y-cómo-se-revisaron) | ARIMA, experimento, PCA y MANOVA, con lo que se hizo cuando un supuesto no se cumplió |
| Presentación oral | [pitch-antojo-colima.pdf](pitch-antojo-colima.pdf) · [guion-demo-day.pdf](guion-demo-day.pdf) | Ambos integrantes presentan y responden sobre las tres materias |

## Calidad en los Sistemas de Información (reporte de hallazgos y recomendaciones con base en normas)

| Criterio | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Sello TDL y mediciones ISO/IEC 25010 y 25012 | [sello-tdl.md](../../calidad/sello-tdl.md) · [iso25010.md](../../calidad/iso25010.md) · [iso25012.md](../../calidad/iso25012.md) | Se miden en cada corrida |
| Pre-auditoría cruzada de las sesiones 54 y 55 | [preauditoria-sesion55.md](../../calidad/preauditoria-sesion55.md) · [`4163b5e`](https://github.com/carolivettte/tdl-antojo-colima/commit/4163b5e) | 4 de 4 puntos cumplen; la observación se corrigió |
| PSP de E4 | [defectos-carol.csv](../../calidad/defectos-carol.csv) · [tiempo-carol.csv](../../calidad/tiempo-carol.csv) · [tiempo-avlix.csv](../../calidad/tiempo-avlix.csv) | Defectos 61 a 71 de Carol |

## Relatoría de etapa

[docs/relatoria-final.md](../relatoria-final.md): la historia completa de E0 a E4 con la reflexión de cada integrante.

## Issues de la entrega anterior

| Pendiente | Cómo se cerró | Commit |
|---|---|---|
| Retroalimentación del docente: el índice no se entendía y el tablero se parecía a los demás | Sitio propio con la canasta en pesos, calculadora del taco, promociones y reporte del mes; foco en taquerías | [`ffc4678`](https://github.com/carolivettte/tdl-antojo-colima/commit/ffc4678) |
| Pre-auditoría PA-01: commits de la relatoría E3 como texto | Los 12 identificadores se convirtieron en enlaces | [`4163b5e`](https://github.com/carolivettte/tdl-antojo-colima/commit/4163b5e) |
| El mapa pedía llave de acceso (CARTO) | Fondo de OpenStreetMap | [`5024043`](https://github.com/carolivettte/tdl-antojo-colima/commit/5024043) |

## Cómo lo verifica el jurado

```bash
git clone https://github.com/carolivettte/tdl-antojo-colima.git && cd tdl-antojo-colima
pip install -r requirements.txt
python -m scripts.reproducir       # "reproducible": true
pytest -q --cov=pipeline           # pruebas con cobertura
python -m scripts.exportar_web && python -m http.server 8000 -d web
```

La integración continua corre lo mismo en cada cambio: ruff, pruebas con cobertura ≥ 80 %, puerta de calidad, reproducibilidad, linaje, respaldo, pip-audit y gitleaks.

## Uso de IA generativa

Usamos un asistente de IA (Claude) como apoyo para depurar errores de código y revisar la redacción de algunos documentos. El análisis, las mediciones y las decisiones son del equipo.
