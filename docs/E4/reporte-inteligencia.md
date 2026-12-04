# Reporte de inteligencia · Antojo Colima

**Para:** taquerías y negocios de antojitos del estado de Colima · **Fecha:** diciembre de 2026 · **Datos al:** 3 de diciembre de 2026
**Elaborado por:** Carol Ivette Rodríguez Lepe y Avlix Eduardo Jiménez Cuevas · Observatorio Antojo Colima · [carolivettte.github.io/tdl-antojo-colima](https://carolivettte.github.io/tdl-antojo-colima/)

> **En pocas palabras.** En noviembre de 2026 la canasta de la salsa subió 40 % en un mes. Para enero esperamos que baje cerca de 12 %, pero con mucha incertidumbre. La temporada más barata para promociones es de febrero a abril. Y la competencia cambia mucho de un municipio a otro: no conviene la misma estrategia en Villa de Álvarez que en Manzanillo.

**Qué medimos.** Todos los días capturamos el precio oficial por kilo de 8 insumos (chile serrano, jitomate saladette, tomate verde, cebolla, chile jalapeño, papa, aguacate y limón) y de la tortilla en Colima, publicados por el SNIIM de la Secretaría de Economía. A eso lo llamamos la **canasta taquera**: 1 kg de cada uno de los 8 insumos. Para la competencia usamos 7,397 negocios de comida y 1,235 escuelas y clínicas registrados por el INEGI. Antes de usarse, cada precio pasa una revisión automática de calidad: el 99.94 % la pasa y los dudosos se apartan.

## Hallazgo 1 · De febrero a abril es la temporada para promociones

**Qué encontramos.** En un año típico, los insumos de la salsa cuestan menos en **abril (−7.9 %)**, **febrero (−7.7 %)** y **marzo (−5.6 %)** que el promedio de su año. Los meses más caros son **diciembre (+5.9 %)**, julio (+4.9 %) y septiembre (+4.2 %).

![Calendario de precios](img/calendario.png)

**De dónde sale.** De 6 años de precios oficiales (2020 a 2025). Para cada año calculamos cuánto se alejó cada mes de su promedio y tomamos el valor de en medio (la mediana), para que un año raro no mueva el resultado.

**Qué tan seguros estamos.** Es una **tendencia, no una garantía**: hay solo 6 años por mes y un choque de clima o de abasto la rompe. Noviembre de 2026 subió 40 % cuando un noviembre normal sube menos de 1 %.

## Hallazgo 2 · Para enero esperamos una canasta más barata, pero con un rango amplio

**Qué encontramos.** La canasta pasó de **$238 en octubre a $328 en noviembre** (+40 %). Para **enero de 2027** esperamos que cueste **unos $288**, cerca de 12 % menos que en noviembre.

**De dónde sale.** Probamos 4 modelos de pronóstico con los precios desde 2020 y elegimos el que menos se equivocó al predecir los últimos 12 meses sin verlos (un ARIMA, con 9.4 % de error promedio).

**Qué tan seguros estamos.** En 95 de cada 100 casos parecidos, el costo de enero queda **entre $228 y $348**. Ese rango incluye que el precio se quede como está hoy. Es una guía para planear, no una promesa, y se recalcula solo con cada captura.

## Hallazgo 3 · La competencia no es igual en cada municipio

**Qué encontramos.** Dividimos el estado en zonas de 1 km y las agrupamos en 4 tipos según cuántos negocios, taquerías, escuelas y clínicas tienen.

- **Villa de Álvarez:** la mitad de sus zonas (50 %) son **«concurridas y taqueras»**: mucha gente, pero también muchos taqueros cerca.
- **Manzanillo:** 30 % de sus zonas son **«periferia con poca oferta»**: hay escuelas o clínicas y casi nadie vende comida.
- **Colima:** tiene la mayor demanda por taquería del estado: **8.5 escuelas o clínicas por cada 10 taquerías**.

**Qué tan seguros estamos.** Probamos si estas diferencias podían salir por puro azar: la probabilidad es de **4 en 10,000** (MANOVA por permutaciones, p = 0.0004). Límite importante: el INEGI solo registra negocios establecidos (en Colima, 47.4 % del empleo es informal) y **no publica a cuánto vende cada quien**.

## Lo que esto significa para tu taco

Con carne a $200 el kilo y 28 tacos por kilo, un **taco de asada cuesta $10.87** en insumos: la carne es 66 % del costo, la tortilla 12 % y las verduras de la salsa 13 %. Si lo vendes a $25, **te quedan $14.13**. Si el carnicero te sube $20 el kilo, cada taco cuesta **$0.79 más**: $78.57 menos por cada 100 tacos. La carne no tiene precio oficial en Colima: estos números son un ejemplo, y en el sitio cada taquero pone el suyo.

## Resumen: qué decide cada hallazgo y qué tan seguro es

| Hallazgo | Te ayuda a decidir | Qué tan seguro es |
|---|---|---|
| Febrero a abril, los insumos más baratos del año | Cuándo lanzar promociones | Tendencia de 6 años; un choque de clima o abasto la rompe |
| Enero ≈ $288 por la canasta (−12 %) | Si sostener o revisar tus precios | Rango probable de $228 a $348; error del modelo 9.4 % |
| Competencia distinta en cada municipio | Dónde abrir y cómo competir | Diferencias reales (4 en 10,000 de ser azar); sin precios de la competencia |
| Taco de asada: $10.87 de costo | A cuánto vender y qué promoción sí conviene | Depende de tu carne y tu receta: ponlas en el sitio |

## Recomendaciones

1. **Planea tus promociones de febrero a abril.** Los insumos están más baratos y el margen aguanta. En diciembre, julio y septiembre cuida el margen antes de bajar precios.
2. **Prefiere paquetes y tarjetas de sellos al 2x1.** Con el taco del ejemplo, un paquete de 5 tacos por $110 te obliga a vender 27 % más tacos para ganar lo mismo; una tarjeta de 6 sellos, 34 %; un 2x1, **766 %**.
3. **No hagas permanente un aumento por el brinco de noviembre.** Si subiste precios, revísalos en enero con el costo del momento.
4. **Elige la estrategia según tu zona.** En zonas concurridas (Villa de Álvarez) compite con rapidez y paquetes, no con guerra de precios. En la periferia de Manzanillo, cerca de escuelas o clínicas, hay espacio para abrir.
5. **Calcula tu taco una vez al mes** con la calculadora del sitio: la tortilla y las verduras se actualizan solas.

## Lo que este reporte no dice

Los precios del SNIIM son de **centrales de abasto (mayoreo)**: en el mercado o la tienda pueden ser más altos. No hay dato oficial de la carne ni de los precios de la competencia. Las recetas (gramos por taco y tacos por kilo) son de referencia y todavía no las validamos con taqueros.

**Cómo verificarlo.** Los datos son abiertos (licencia CC BY 4.0) y cualquiera puede reproducir estos números: [sitio](https://carolivettte.github.io/tdl-antojo-colima/) · [repositorio](https://github.com/carolivettte/tdl-antojo-colima) · [reporte técnico](https://github.com/carolivettte/tdl-antojo-colima/blob/main/docs/reporte-final.pdf). Fuentes: SNIIM (Secretaría de Economía), DENUE y Marco Geoestadístico (INEGI).
