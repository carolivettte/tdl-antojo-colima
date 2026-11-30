# Observabilidad de datos

Generado por `python -m scripts.observabilidad` el 2026-11-30 16:30 UTC, después de cada captura. **4 de 5 pilares sanos.**

| Pilar | Estado | Qué se midió |
|---|---|---|
| Frescura | 🟢 | Último dato nuevo del SNIIM hace 1.75 días (alerta si pasan más de 5) |
| Volumen | 🟢 | La última captura con datos nuevos trajo 16 filas; mediana 16 (alerta fuera de 0.5× a 2×) |
| Esquema | 🟢 | Columnas faltantes: ninguna; nuevas: ninguna |
| Distribución | 🔴 | Cambio mensual de precio con z robusto > 3.5: cebolla 2026-11 (+48.0 %, z = 4.41), chile_jalapeno 2026-11 (+45.3 %, z = 5.42), chile_serrano 2026-11 (+127.8 %, z = 5.27), limon 2026-11 (-43.4 %, z = -4.41), tomate_saladette 2026-11 (+127.8 %, z = 6.66), tomate_verde 2026-11 (+72.7 %, z = 4.73) |
| Linaje | 🟢 | 10 de 10 archivos de bronce íntegros |

Una alerta de distribución no es un error: puede ser un cambio real del mercado. Significa que alguien debe revisarlo antes de que el pronóstico lo use como normal.
