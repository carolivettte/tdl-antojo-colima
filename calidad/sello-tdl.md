# Solicitud del Sello TDL · Observatorio Antojo Colima

Generado por `python -m scripts.sello` el 2026-11-29 08:28 UTC con la evidencia medida más reciente del repositorio. Ningún valor se escribe a mano.

| Criterio | Umbral mínimo | Valor medido | Cumple | Evidencia |
|---|---|---|---|---|
| Disponibilidad medida de la captura | ≥ 95 % en los últimos 14 días | 100 % | Sí | 14 de 14 días exitosos del 2026-11-14 al 2026-11-27; tasa de éxito 100.0 % ([fiabilidad.md](fiabilidad.md)) |
| Completitud de la capa oro (ISO/IEC 25012) | ≥ 95 % | 100 % | Sí | Celdas obligatorias llenas en todas las tablas de oro. Con faltantes: geo_zonas 99.97% ([iso25012.md](iso25012.md)) |
| Cobertura de pruebas automáticas | ≥ 60 % | 88.79 % | Sí | Cobertura de líneas de pipeline/ con pytest-cov: 88.79 %. Hallazgos de ruff (estilo y errores comunes): 0. CI exige ≥ 80 %. |
| Secretos expuestos en el repositorio | 0 | 0 | Sí | Revisados 152 archivos de texto versionados: 0 cadenas con forma de token (sin contar 1 token ficticio de las pruebas) y `.env` no está en git. Las URL de los .meta.json guardan el token como ***. En CI, gitleaks revisa todo el historial. ([iso25010.md](iso25010.md)) |
| Hallazgos críticos de auditoría abiertos | 0 | 0 | Sí | 13 hallazgos registrados, 0 críticos, 0 críticos abiertos ([auditoria-E3.md](auditoria-E3.md)) |
| Reproducibilidad | Un tercero clona el repositorio y obtiene los mismos resultados | Sí | Sí | Commit 3211781: copia limpia, oro reconstruido desde bronce; 12 tablas idénticas byte por byte, 0 equivalentes, 0 distintas ([reproducibilidad.json](reproducibilidad.json), paso de CI `python -m scripts.reproducir`) |

**6 de 6 criterios cumplidos.**

El conteo de críticos incluye la autoauditoría E3 y, cuando se llenen, los hallazgos de la auditoría cruzada con los formularios del profesor Mónico. Antes de crear la etiqueta `e3` se vuelve a correr este script.

**Cómo lo comprueba un tercero:** `git clone`, `pip install -r requirements.txt`, `python -m scripts.reproducir` (reconstruye oro desde bronce en una copia limpia y compara) y `python -m scripts.sello`.
