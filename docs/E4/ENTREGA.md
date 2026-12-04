# Entrega E4 · Demo Day, pitch y reporte final

**Observatorio Antojo Colima** · Carol Ivette Rodríguez Lepe y Avlix Eduardo Jiménez Cuevas · tag `e4`

| Entregable que pide E4 | Dónde está |
|---|---|
| Pitch de 7 minutos con demostración del observatorio en vivo | [Presentación (PDF)](pitch-antojo-colima.pdf) · [PowerPoint con notas del orador](pitch-antojo-colima.pptx) · [guion con tiempos, demo y preguntas cruzadas](guion-demo-day.pdf) |
| Observatorio en vivo para la demo | <https://carolivettte.github.io/tdl-antojo-colima/> (se actualiza solo después de cada captura) · vista técnica: <https://tdl-antojo-colima.streamlit.app/> |
| Reporte técnico ejecutivo que permite a un tercero reproducir y operar el pipeline | [docs/reporte-final.pdf](../reporte-final.pdf) ([Markdown](../reporte-final.md)): arquitectura, fuentes, reproducción paso a paso (sección 4) y operación diaria con tabla de fallas (sección 5) |
| Relatoría final de aprendizaje | Sección 10 del reporte final, con las relatorías de [E1](../relatoria-E1.md), [E2](../relatoria-E2.md) y [E3](../relatoria-E3.md) |
| Modelo de negocio y sostenibilidad | Sección 8 del reporte final |
| Tag final `e4` | Este commit |

## Qué se agregó en E4

| Cambio | Por qué | Evidencia |
|---|---|---|
| Sitio propio para el taquero (GitHub Pages): canasta en pesos, calculadora del costo del taco con ticket, simulador de promociones, reporte del mes en PDF, mapa con interpretación por municipio | Retroalimentación del docente: el índice no se entendía y el tablero se veía como los demás | [sitio-web.md](sitio-web.md) · PR [#27](https://github.com/carolivettte/tdl-antojo-colima/pull/27) |
| Fuente nueva: precio de la tortilla en Colima (SNIIM), de bronce a oro con puerta de calidad, linaje y 9 pruebas | La calculadora da el costo de un taco completo | [`3435aaf`](https://github.com/carolivettte/tdl-antojo-colima/commit/3435aaf) · [`ff6929d`](https://github.com/carolivettte/tdl-antojo-colima/commit/ff6929d) |
| Ficha técnica por fuente con limitaciones, PII, licencia y plan B | Sesiones 54 y 55 | [`4466a52`](https://github.com/carolivettte/tdl-antojo-colima/commit/4466a52) · [ficha](../E3/ficha-tecnica-fuentes.md) |
| Fondo del mapa con OpenStreetMap | CARTO empezó a pedir llave de acceso | PR [#28](https://github.com/carolivettte/tdl-antojo-colima/pull/28) |
| Pre-auditoría cruzada (4 de 4 puntos cumplen) y corrección de enlaces en la relatoría E3 | Sesiones 54 y 55 | [preauditoria-sesion55.md](../../calidad/preauditoria-sesion55.md) · [`4163b5e`](https://github.com/carolivettte/tdl-antojo-colima/commit/4163b5e) |

## Cómo lo verifica el jurado

```bash
git clone https://github.com/carolivettte/tdl-antojo-colima.git && cd tdl-antojo-colima
pip install -r requirements.txt
python -m scripts.reproducir       # "reproducible": true
pytest -q --cov=pipeline           # 78 pruebas
python -m scripts.exportar_web && python -m http.server 8000 -d web
```

La integración continua corre lo mismo en cada cambio: ruff, pruebas con cobertura ≥ 80 %, puerta de calidad, reproducibilidad, linaje, respaldo, pip-audit y gitleaks.

## Uso de IA generativa

Usamos un asistente de IA (Claude) como apoyo para depurar errores de código y revisar la redacción de algunos documentos. El análisis, las mediciones y las decisiones son del equipo.
