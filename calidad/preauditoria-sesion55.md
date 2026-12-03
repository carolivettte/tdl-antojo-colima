# Pre-auditoría cruzada express · Sesiones 54 y 55 (2 de diciembre de 2026)

**Equipo revisor:** David Cuevas Farias y Nancy Haide Vázquez Avalos.
**Qué revisaron:** la rama `main` en el commit [`a02d811`](https://github.com/carolivettte/tdl-antojo-colima/commit/a02d811), con los 4 puntos críticos que pidió el docente.

| Punto | Resultado | Evidencia que revisaron |
|---|---|---|
| (a) Ficha técnica y licencia del dataset | Cumple | [datasheet](../docs/E3/datasheet.md), [ficha técnica por fuente](../docs/E3/ficha-tecnica-fuentes.md), [LICENSE-DATOS.md](../LICENSE-DATOS.md) y el Release `dataset-v1.0.1` |
| (b) Tabla antes y después con métricas reales | Cumple | [optimizacion.md](../docs/E3/optimizacion.md): 8.15 → 0.54 s sin datos nuevos, 8.06 → 7.64 s en reconstrucción completa, 0 corridas fallidas, 3 registros en cuarentena en ambas versiones y filas mal leídas sin aviso de 5 % a 0 % |
| (c) Pipeline y GitHub Actions funcional | Cumple | Corrida programada del 2 de diciembre ([#51](https://github.com/carolivettte/tdl-antojo-colima/actions/runs/46895725629)): captura y bronce → plata → oro con puerta de calidad en verde |
| (d) Relatoría E3 con enlaces a commits | Cumple con una observación menor | Los identificadores de los commits estaban como texto y no como enlaces |

## Observación y corrección

| # | Observación | Corrección |
|---|---|---|
| PA-01 | En `docs/relatoria-E3.md` los 12 identificadores de commits aparecían como texto, no como enlaces a GitHub. | Se convirtieron en enlaces directos a cada commit (se verificó que los 12 existen en el historial). Registrado como defecto 66 en el PSP de Carol. |
