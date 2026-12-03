# Sitio web y calculadora del costo del taco (E4)

En E4 se agregó un sitio propio (`web/`), pensado para el taquero y no solo para revisar datos. Lo publica GitHub Pages después de cada captura diaria (`.github/workflows/pagina.yml`). El tablero de Streamlit se conserva como **vista técnica** (puerta de calidad, fiabilidad de la captura, plano PCA y MANOVA), que es la evidencia de E1 a E3; el sitio lo enlaza desde la sección de datos.

## Qué tiene

| Sección | Qué responde | De dónde salen los datos |
|---|---|---|
| Calculadora | ¿Cuánto me cuesta un taco y a cuánto venderlo? | Verduras y tortilla: SNIIM (oro). Carne: la pone el taquero |
| El precio, directo | ¿Cuánto cuesta la canasta de verduras del taco, en pesos? | `indice_costo_taco.costo_canasta_kg` |
| Insumo por insumo | ¿Qué está caro y qué está barato hoy? | `precios_mensuales` (contra su promedio de 3 años) |
| Cuándo promocionar | ¿En qué meses conviene la promoción? | Mediana 2020-2025 de cuánto se aleja cada mes del promedio de su año |
| Lo que viene | ¿Qué esperamos para los próximos meses? | `pronostico` (ARIMA), convertido a pesos con el costo del último mes completo |
| Dónde vender | ¿Dónde hay clientes y dónde hay competencia? | `geo_puntos`, `geo_municipios`, `perfiles_celdas` |
| Datos en los que puedes confiar | ¿Por qué creerle al sitio? | Puerta de calidad, fiabilidad de la captura y Sello TDL |

`scripts/exportar_web.py` arma `web/datos/datos.json` con la capa oro. No calcula nada nuevo, salvo reorganizar.

## Cómo calcula el costo de un taco

```
carne      = precio de la carne por kg ÷ tacos que salen de 1 kg
tortilla   = tortillas por taco × (precio del kg de tortilla ÷ tortillas que trae 1 kg)
verduras   = Σ gramos de cada verdura ÷ 1000 × precio por kg del SNIIM (último mes)
extras     = (carne + tortilla + verduras) × % de extras
costo      = carne + tortilla + verduras + extras
precio sugerido = costo ÷ % objetivo de insumos (35 % por omisión)
```

Si el taquero escribe a cuánto vende el taco, el sitio le dice cuánto le queda por taco y por cada 100 tacos, y qué porcentaje del precio se le va en insumos.

Debajo, «¿Qué mueve el costo de tu taco?» lo explica sin gráficas, en tres tarjetas: cuánto pesa la carne (y cuánto sube el taco por cada $10 que sube el kilo), cómo ha subido la tortilla desde 2020 y si la salsa está más cara que su promedio de 3 años.

## Reporte del mes para el taquero

El botón «Descargar mi reporte del mes (PDF)» arma una hoja carta con su taco: costo y desglose, precio sugerido, lo que le queda si dijo a cuánto vende, recomendaciones del mes (qué verdura usar menos o cambiar, qué conviene comprar, si el mes que entra suele ser barato o caro), lo que esperamos para el siguiente mes y los meses más baratos del año. Se imprime o se guarda en PDF desde el navegador; no se manda a ningún servidor.

## Supuestos que hay que validar

Están en `config/recetas.yaml` y el taquero los puede cambiar en la calculadora:

| Supuesto | Valor | Por qué |
|---|---|---|
| Tortillas por taco | 2 | La mayoría de las taquerías sirve doble tortilla |
| Tortillas en 1 kg | 45 | Tortilla taquera chica (~22 g) |
| Tacos por kg de carne | Asada 28, pastor 30 | ~33 a 36 g de carne cruda por taco |
| Precio de la carne | Asada $200/kg, pastor $130/kg | **Ejemplo**: el SNIIM no publica el corte que compra la taquería |
| Gramos de verdura por taco | 3 a 10 g por verdura | Salsa verde, cebolla, limón y aguacate |
| Extras | 10 % | Aceite, cilantro, sal, piña, gas y desechables |
| Insumos sobre precio | 35 % | Regla común en restaurantes (30 a 35 %) |

Antes del Demo Day conviene preguntarle a uno o dos taqueros de Colima cuántos tacos les salen de un kilo, cuánto pagan la carne y cuántas tortillas trae su kilo, y ajustar `config/recetas.yaml` con eso.

## Cómo verlo y publicarlo

```bash
python -m scripts.captura tortilla      # una vez: serie histórica de la tortilla
python -m pipeline.ejecutar             # bronce -> plata -> oro (incluye precio_tortilla_mensual)
python -m scripts.exportar_web          # oro -> web/datos/
python -m http.server 8000 -d web       # http://localhost:8000
```

En GitHub: **Settings → Pages → Source: GitHub Actions** y correr una vez el workflow «Sitio web (GitHub Pages)». Después se actualiza solo con cada captura.

Chart.js y Leaflet van copiados en `web/vendor/` (licencia MIT y BSD-2), para que el sitio no dependa de otros servidores. Solo el fondo del mapa (OpenStreetMap, sin llave de acceso) y las fuentes tipográficas vienen de internet.
