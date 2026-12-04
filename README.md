# Observatorio Antojo Colima

Observatorio de precios de insumos y competencia para **taquerías y cafeterías del estado de Colima**. Proyecto integrador *Trusted Data Lab* (TecNM Colima): Ingeniería de Datos, Análisis Estadístico y Calidad en los Sistemas de Información.

**Pregunta central:** ¿en qué meses le conviene a una taquería o cafetería de Colima hacer promociones o ajustar precios, según lo que le cuestan sus insumos y lo que hace su competencia?

Equipo: Carol Ivette Rodríguez Lepe · Avlix Eduardo Jiménez Cuevas

**Sitio del observatorio:** <https://carolivettte.github.io/tdl-antojo-colima/> · **Sello TDL: 6 de 6 criterios cumplidos** ([evidencia](calidad/sello-tdl.md)) · Reporte de inteligencia para el cliente: [docs/E4/reporte-inteligencia.pdf](docs/E4/reporte-inteligencia.pdf) · Reporte técnico final: [docs/reporte-final.pdf](docs/reporte-final.pdf) · [Video de 2 minutos](https://youtu.be/BEA_t-v5MGY)

## Fuentes

| Fuente | Qué aporta | Captura |
|---|---|---|
| SNIIM (Secretaría de Economía) | Precios de insumos en los Centros de distribución de Colima | Diaria, automática |
| DENUE (INEGI) | Negocios de comida del estado (sin datos personales) | Fotografía |
| Banco de Indicadores (INEGI) | INPC de loncherías, taquerías, restaurantes y café | Mensual (E1) |
| DENUE afluencia (INEGI), E2 | Escuelas, centros de salud y hospitales: generadores de afluencia (sin nombres) | Fotografía (`captura geo`) |
| Marco Geoestadístico (INEGI), E2 | Límites de los 10 municipios (GeoJSON) | Fotografía (`captura geo`) |
| SNIIM tortilla (Secretaría de Economía), E4 | Precio del kilo de tortilla en tortillerías de Colima, para la calculadora del costo del taco | Diaria, automática (serie desde 2020 con `captura tortilla`) |

Atribución: precios del SNIIM, Secretaría de Economía; DENUE, INPC y Marco Geoestadístico, INEGI. Términos, robots.txt, licencias, privacidad y sesgos: [docs/etica-datos.md](docs/etica-datos.md). Open-Meteo y NASA POWER se descartaron porque su robots.txt prohíbe el acceso.

## Estructura

```
config/        parámetros de las fuentes (fuentes.yaml)
extractores/   un módulo por fuente + extractor ético base
scripts/       captura, respaldo, fiabilidad, robots.txt, rastreo de linaje e ISO/IEC 25012
pipeline/      bronce -> plata -> oro con la puerta de calidad (Pandera), capa geoespacial y linaje
data/bronce/   datos crudos por fuente y fecha, con .meta.json (nunca se modifican)
data/plata/    datos limpios que pasaron la puerta + reporte de la puerta
data/cuarentena/ registros rechazados con su motivo
data/oro/      modelo integrado, capa geoespacial (geo_*) y catálogo de linaje (linaje.csv)
data/bitacora/ ejecuciones de la captura, puerta de calidad, respaldos y fiabilidad
laboratorio/   cuadernos: pronóstico (E1), experimento (E2) y multivariado (E3); la limpieza de E1 está en docs/E1/limpieza.ipynb
web/           sitio web del observatorio para el cliente (calculadora, promociones, reporte del mes); lo publica GitHub Pages
tablero/       vista técnica en Streamlit (calidad, fiabilidad, PCA y MANOVA): https://tdl-antojo-colima.streamlit.app/
calidad/       PSP (tiempo, defectos, estimaciones), auditorías, ISO 25010/25012, modelos de proceso, Sello TDL y optimización
docs/          fichas de entrega, propuesta, relatorías y ética
tests/         pruebas automáticas
```

## Cómo ejecutar

```bash
pip install -r requirements.txt
cp .env.example .env                    # y pega tu token en .env (no se sube a GitHub)
python -m scripts.captura historico     # serie histórica (una vez)
python -m scripts.captura diaria        # captura del día
python -m scripts.captura geo           # afluencia del DENUE + Marco Geoestadístico (E2)
python -m pipeline.ejecutar             # bronce -> plata (puerta de calidad) -> oro -> perfiles PCA -> pronóstico
                                        # (incremental: si nada cambió no recalcula; --forzar reconstruye)
python -m scripts.respaldo              # respaldo de bronce con restauración de prueba
python -m scripts.fiabilidad            # tasa de éxito, MTBF, MTTR y disponibilidad
python -m scripts.iso25012              # calidad de los datos de oro (ISO/IEC 25012)
python -m scripts.rastrear precios_mensuales --donde insumo=limon mes=2026-11   # linaje oro -> bronce
pytest -q --cov=pipeline && ruff check . && pip-audit -r requirements.txt

# E3
python -m scripts.observabilidad        # 5 pilares de observabilidad de datos
python -m scripts.reproducir            # reconstruye oro desde bronce en una copia limpia y compara
python -m scripts.sello                 # evidencia del Sello TDL
python -m scripts.retrospectiva_psp     # retrospectiva PSP de E0 a E3
python -m scripts.publicar_dataset      # empaqueta el dataset (dist/) con datasheet y licencia CC BY 4.0

# E4: sitio web del cliente (el tablero de Streamlit queda como vista técnica)
python -m scripts.captura tortilla      # serie histórica del precio de la tortilla en Colima (una vez)
python -m scripts.exportar_web          # exporta oro a web/datos/ para el sitio
python -m http.server 8000 -d web       # sitio en http://localhost:8000
pip install -r tablero/requirements.txt
streamlit run tablero/app.py            # vista técnica en http://localhost:8501
```

En GitHub, el token vive en **Settings → Secrets and variables → Actions → `INEGI_TOKEN`** y la captura corre sola todos los días (`.github/workflows/captura.yml`): captura, puerta de calidad, capa oro, respaldo, fiabilidad y observabilidad, sin intervención.

**Entrega final (E4):** [reporte técnico final](docs/reporte-final.pdf) ([versión en Markdown](docs/reporte-final.md)), [pitch del Demo Day](docs/E4/pitch-antojo-colima.pdf) y [ficha de entrega](docs/E4/ENTREGA.md). Sitio del observatorio: <https://carolivettte.github.io/tdl-antojo-colima/>.

**Datos abiertos:** la capa oro se publica como dataset con licencia CC BY 4.0 ([LICENSE-DATOS.md](LICENSE-DATOS.md), [datasheet](docs/E3/datasheet.md), [ficha técnica por fuente](docs/E3/ficha-tecnica-fuentes.md), [cómo citar](CITATION.cff)).
