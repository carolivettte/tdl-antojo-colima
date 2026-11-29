# Tendencia aplicada: observabilidad de datos

## Qué es y por qué la elegimos

La **observabilidad de datos** aplica a los datos la misma idea que la observabilidad de software aplica a los servidores: no basta con saber si el proceso terminó, hay que saber si **lo que produjo está sano**. Se suele organizar en cinco pilares: **frescura, volumen, esquema, distribución y linaje**. Es parte de la práctica de **DataOps** (llevar a los datos lo que DevOps hizo con el software: automatizar, medir y detectar problemas antes que el usuario).

La elegimos sobre DevSecOps o ISO/IEC 42001 porque el riesgo principal del observatorio no es de seguridad ni de un sistema de IA: es que **un dato malo llegue al tablero sin que nadie lo note**. Nuestra captura corre sola dos veces al día; si el SNIIM cambia su página o deja de publicar, la captura puede "salir en verde" con datos viejos o incompletos.

- **DevSecOps** ya lo cubrimos en parte con gitleaks, pip-audit y el token como secreto en la CI.
- **ISO/IEC 42001** (gestión de sistemas de IA) aplicaría si el pronóstico tomara decisiones automáticas sobre personas; hoy es un ARIMA que orienta a un taquero, y lo tratamos en la ficha de ética.

## Cómo la aplicamos

`scripts/observabilidad.py` corre en `captura.yml` después de cada captura y escribe `data/bitacora/observabilidad.json` y [observabilidad.md](observabilidad.md).

| Pilar | Pregunta | Medición en el observatorio | Umbral |
|---|---|---|---|
| Frescura | ¿Llegan datos nuevos? | Días desde la última captura del SNIIM que sí trajo datos nuevos (gracias a la deduplicación de E3 ya se distingue "corrió" de "trajo algo") | Alerta si pasan más de 5 días (el SNIIM publica martes y viernes) |
| Volumen | ¿Llegó la cantidad normal? | Filas de la última captura con datos nuevos contra la mediana histórica | Alerta fuera de 0.5× a 2× |
| Esquema | ¿Cambió la forma? | Columnas de la última captura contra las 10 esperadas | Cualquier columna faltante o nueva |
| Distribución | ¿Los valores son normales? | Cambio mensual del precio de cada insumo contra su propia historia, con z robusto (mediana y MAD) | \|z\| > 3.5 |
| Linaje | ¿Sabemos de dónde viene? | Archivos de bronce que alimentan oro con SHA-256 íntegro | Todos íntegros |

**Alerta no es error.** La observabilidad no detiene la captura: deja el semáforo y una persona decide. Detener la captura por un cambio real del mercado sería peor que avisar.

## Primer resultado: lo que encontró

La primera corrida (27 de noviembre) dio **4 de 5 pilares sanos**. El pilar de distribución marcó seis insumos con cambios de precio anormales en noviembre de 2026; los más fuertes, tomate saladette (+128 %, z = 6.7) y chile serrano (+128 %, z = 5.3).

Se revisó en bronce antes de aceptar el dato: el precio del tomate saladette (primera, origen Jalisco) en los centros de distribución de Colima pasa de 18 pesos el kilo en la publicación del SNIIM del 10 de noviembre a 41 en la del 13 de noviembre, y se queda entre 41 y 42 en las cuatro publicaciones siguientes (17, 20, 24 y 27 de noviembre). Todas las capturas que leyeron cada publicación guardaron el mismo valor. Es **un cambio real del mercado**, no un error de captura. Sin este pilar, el pronóstico habría tomado ese salto como normal sin que nadie lo revisara.

## Qué mejora y qué falta

| Antes (E2) | Ahora (E3) |
|---|---|
| Sabíamos si la captura corrió (fiabilidad) | Sabemos si los datos que trajo están sanos |
| Un cambio de esquema del SNIIM se notaba hasta que fallaba Pandera | Se reporta en el pilar de esquema en la misma corrida |
| Un salto de precio llegaba al pronóstico sin revisión | Queda marcado para revisión humana |

**Falta:** notificación automática (correo o issue de GitHub cuando un pilar se pone en rojo) y aplicar los pilares también al DENUE, que hoy solo se captura de forma manual.
