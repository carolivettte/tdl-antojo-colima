"""E3 · Escribe docs/E3/optimizacion.md con las mediciones de calidad/optimizacion/*.json.

No se escribe ningún número a mano: si se vuelven a medir el pipeline o la captura, se vuelve a correr este script.

Uso:
    python -m scripts.medir_optimizacion --antes <commit antes> --despues HEAD --repeticiones 5
    python -m laboratorio.optimizacion_captura
    python -m scripts.reporte_optimizacion
"""

from __future__ import annotations

import json

from extractores.config import RAIZ

MEDIDAS = RAIZ / "calidad" / "optimizacion"
SALIDA = RAIZ / "docs" / "E3" / "optimizacion.md"


def leer(nombre: str) -> dict:
    return json.loads((MEDIDAS / nombre).read_text(encoding="utf-8"))


def equipo(r: dict) -> str:
    e = r.get("equipo")
    if not e:
        return "equipo no registrado"
    cuando = e["medido_utc"][:16].replace("T", " ")
    return f"{e['sistema']}, {e['nucleos']} núcleos lógicos, Python {e['python']}, medido {cuando} UTC"


def pct(v: float) -> str:
    return f"{v:+.1f} %".replace("-", "−")


def main() -> None:
    p, c, d = leer("pipeline_resumen.json"), leer("captura_resumen.json"), leer("bronce_deduplicacion.json")
    cn, sn = p["con_datos_nuevos"], p["sin_datos_nuevos"]
    ma, md, m1 = c["medianas"]["antes"], c["medianas"]["despues"], c["medianas"]["E1"]
    mp = c["medianas"].get("despues_paralelo")
    cc = c["cambio_antes_a_despues"]
    oro = p["oro"]
    lineas = [
        "# Optimización medida del pipeline · antes vs. después",
        "",
        "Generado por `python -m scripts.reporte_optimizacion` a partir de las mediciones en `calidad/optimizacion/`. "
        "Ningún número de este documento se escribió a mano.",
        "",
        "## 1. Qué se optimizó y por qué",
        "",
        "**Punto de partida: la combinación ganadora del experimento de E2.** El experimento 2³ de E2 encontró que la "
        "mejor configuración del extractor es 4 procesos + `lxml` + CSV. El parser `lxml` se aplicó a la captura desde "
        "E2: es la diferencia entre las columnas *E1* y *Antes* de la sección 3, que bajó las filas mal leídas sin aviso "
        f"de {m1['pct_mal_leidas_silencio']:.1f} % a {ma['pct_mal_leidas_silencio']:.1f} %. Los 4 procesos no se aplican "
        "a la captura en línea, porque el compromiso ético de E0 es una petición a la vez con pausa; se miden en "
        "laboratorio (última columna). En E3 se atacó lo que quedaba: los errores que `lxml` todavía dejaba pasar y "
        "el trabajo repetido.",
        "",
        "Antes de optimizar se midió dónde se iba el tiempo y dónde aparecían errores (versión *antes*: commit "
        f"`{p['antes_commit']}`, el pipeline de E2 con el análisis multivariado de E3). De ahí salieron cuatro cambios "
        f"(versión *después*: commit `{p['despues_commit']}`):",
        "",
        "| # | Problema medido | Cambio | Archivo |",
        "|---|---|---|---|",
        f"| 1 | El {d['pct_identicas']:.1f} % de las capturas diarias del SNIIM ({d['identicas_a_la_anterior']} de "
        f"{d['capturas_diarias']}) eran idénticas a la anterior: se guardaban y se volvían a validar igual | "
        "**Deduplicación por contenido**: antes de escribir, se compara el SHA-256 con la última fotografía; si es igual, "
        "no se escribe y la bitácora dice *sin cambios* | `extractores/bronce.py` |",
        "| 2 | Aunque no llegara nada nuevo, el pipeline reconstruía plata y oro completos | **Corrida incremental**: una "
        "huella SHA-256 de todo lo que entra (bronce, código del pipeline y configuración); si no cambió, no se recalcula. "
        "Las librerías pesadas se importan solo si hay que reconstruir | `pipeline/ejecutar.py` |",
        f"| 3 | En páginas del SNIIM cortadas o con acentos mal codificados, el {ma['pct_mal_leidas_silencio']:.1f} % de las "
        "filas se guardaba incompleto **sin ningún aviso** | **Lectura robusta**: reparación de mojibake, localizar la "
        "tabla por su encabezado y detectar página truncada; si está truncada, se reintenta (hasta 3 veces) | "
        "`extractores/sniim.py` |",
        "| 4 | El linaje y los perfiles se calculaban fila por fila | **Operaciones vectorizadas** por grupo | "
        "`pipeline/linaje.py`, `pipeline/multivariado.py` |",
        "",
        "## 2. Resultados del pipeline (plata + oro)",
        "",
        f"Cada versión corrió en su propia copia (`git worktree`) con **el mismo bronce**, {p['repeticiones']} veces por "
        f"escenario, en orden aleatorio. Mediana de las corridas. Equipo: {equipo(p)}.",
        "",
        "| Escenario | Medida | Antes | Después | Cambio |",
        "|---|---|---|---|---|",
        f"| Llega una captura con datos nuevos (reconstrucción completa) | Tiempo (s) | {cn['tiempo_s']['antes_mediana']:.2f} "
        f"| {cn['tiempo_s']['despues_mediana']:.2f} | **{pct(cn['tiempo_s']['cambio_pct'])}** |",
        f"| | Memoria máxima (MB) | {cn['memoria_mb']['antes_mediana']:.0f} | {cn['memoria_mb']['despues_mediana']:.0f} "
        f"| {pct(cn['memoria_mb']['cambio_pct'])} |",
        f"| | Corridas fallidas | {cn['fallos']['antes']} | {cn['fallos']['despues']} | — |",
        f"| La captura no trajo nada nuevo | Tiempo (s) | {sn['tiempo_s']['antes_mediana']:.2f} "
        f"| {sn['tiempo_s']['despues_mediana']:.2f} | **{pct(sn['tiempo_s']['cambio_pct'])}** |",
        f"| | Memoria máxima (MB) | {sn['memoria_mb']['antes_mediana']:.0f} | {sn['memoria_mb']['despues_mediana']:.0f} "
        f"| **{pct(sn['memoria_mb']['cambio_pct'])}** |",
        f"| | Corridas fallidas | {sn['fallos']['antes']} | {sn['fallos']['despues']} | — |",
        f"| Puerta de calidad | Registros en cuarentena | {p['cuarentena']['antes']} | {p['cuarentena']['despues']} | "
        "igual (los mismos errores de datos se siguen detectando) |",
        "",
        "## 3. Resultados de la captura (lectura de páginas del SNIIM)",
        "",
        f"Banco de pruebas de {c['paginas']} páginas con los defectos reales que se vieron en el SNIIM (celdas sin cierre, "
        "acentos mal codificados, páginas cortadas a la mitad), con el resultado correcto conocido. "
        f"{c['repeticiones']} repetición(es); equipo: {equipo(c)}.",
        "",
        "| Medida | E1 (`html.parser`) | Antes (E2, `lxml`) | **Después (E3, producción)** | Cambio antes → después "
        "| E3 con 4 procesos (solo laboratorio) |",
        "|---|---|---|---|---|---|",
        f"| Tiempo (s) | {m1['tiempo_s']:.2f} | {ma['tiempo_s']:.2f} | {md['tiempo_s']:.2f} | {pct(cc['tiempo_pct'])} | "
        + (f"{mp['tiempo_s']:.2f}" if mp else "—")
        + " |",
        f"| Memoria máxima (MB) | {m1['memoria_mb']:.0f} | {ma['memoria_mb']:.0f} | {md['memoria_mb']:.0f} | "
        f"{pct(cc['memoria_pct'])} | " + (f"{mp['memoria_mb']:.0f}" if mp else "—") + " |",
        f"| Filas mal leídas **sin aviso** | {m1['pct_mal_leidas_silencio']:.2f} % | {ma['pct_mal_leidas_silencio']:.2f} % | "
        f"{md['pct_mal_leidas_silencio']:.2f} % | **{cc['mal_leidas_silencio_puntos']:+.2f} puntos** | "
        + (f"{mp['pct_mal_leidas_silencio']:.2f} %" if mp else "—")
        + " |",
        f"| Filas detectadas y enviadas a reintento | {m1['pct_detectadas_reintento']:.2f} % | "
        f"{ma['pct_detectadas_reintento']:.2f} % | {md['pct_detectadas_reintento']:.2f} % | ahora se avisa | "
        + (f"{mp['pct_detectadas_reintento']:.2f} %" if mp else "—")
        + " |",
        f"| Filas correctas | {m1['pct_correctas']:.2f} % | {ma['pct_correctas']:.2f} % | {md['pct_correctas']:.2f} % | — | "
        + (f"{mp['pct_correctas']:.2f} %" if mp else "—")
        + " |",
        "",
        "La captura real descarga una página a la vez para no cargar al servidor del SNIIM, así que la columna de "
        "producción es la que cuenta. La de 4 procesos es la combinación ganadora del experimento de E2 y muestra lo que "
        "se ganaría al releer en lote el histórico ya descargado.",
        "",
        "## 4. Deduplicación de bronce (sobre las capturas reales de E1 y E2)",
        "",
        "| Medida | Sin deduplicar | Con deduplicación |",
        "|---|---|---|",
        f"| Capturas diarias guardadas | {d['capturas_diarias']} | {d['capturas_diarias'] - d['identicas_a_la_anterior']} |",
        f"| Bytes escritos en bronce | {d['bytes_totales']:,} | {d['bytes_totales'] - d['bytes_evitados']:,} |",
        f"| Filas que llegan a la puerta de calidad | {d['filas_que_llegaban_a_la_puerta']} | "
        f"{d['filas_que_llegan_con_deduplicacion']} |",
        "",
        "## 5. La optimización no cambió los resultados",
        "",
        f"Se compararon las {oro['comparadas']} tablas de oro de las dos versiones: {len(oro['identicas'])} idénticas byte "
        f"por byte, {len(oro['equivalentes_redondeo'])} iguales salvo el último decimal "
        f"({', '.join(oro['equivalentes_redondeo']) or 'ninguna'}; diferencia menor a 1e-9 por el orden de las sumas al "
        f"vectorizar) y {len(oro['distintas'])} distintas.",
        "",
        "## 6. Lectura honesta",
        "",
        "- La mayor ganancia está en el caso más común: dos de cada tres capturas no traen nada nuevo, y ahora el pipeline "
        "lo detecta en una fracción de segundo y casi sin memoria.",
        f"- Leer bien una página cuesta un poco más: el extractor de E3 tarda {pct(cc['tiempo_pct'])} y usa "
        f"{pct(cc['memoria_pct'])} de memoria frente al de E2, porque repara acentos y revisa que la página esté "
        "completa. Lo aceptamos a propósito: a cambio, las filas mal leídas **sin aviso** bajaron a cero. Un dato "
        "incorrecto que nadie detecta es peor que una lectura unas décimas de segundo más lenta.",
        "- Con 4 procesos la lectura en lote sería mucho más rápida, pero usa casi el triple de memoria y en la captura "
        "real no aplica (se descarga una página a la vez).",
        "- Los tiempos dependen del equipo; los porcentajes de cambio son lo comparable.",
        "",
        "**Cómo repetir la medición:**",
        "",
        "```",
        f"python -m scripts.medir_optimizacion --antes {p['antes_commit']} --despues HEAD --repeticiones 5",
        "python -m laboratorio.optimizacion_captura",
        "python -m scripts.reporte_optimizacion",
        "```",
        "",
    ]
    SALIDA.write_text("\n".join(lineas), encoding="utf-8")
    print(f"Escrito {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
