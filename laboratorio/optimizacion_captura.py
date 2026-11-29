"""E3 · Optimización medida de la OBTENCIÓN de datos (antes contra después).

Parte A — lectura de páginas del SNIIM, sobre el mismo banco de 220 páginas de E2 (26 dañadas a propósito):

  E1      html.parser, 1 proceso, sin reparaciones        (la configuración con la que nació el extractor)
  antes   lxml, 1 proceso, sin reparaciones               (producción al cerrar E2)
  despues extractor de producción de E3, 1 proceso       (lxml, repara acentos, encuentra la tabla aunque
                                                          cambie de id y detecta páginas cortadas): es lo
                                                          que corre en la captura real
  despues_paralelo  el mismo extractor con 4 procesos     (combinación ganadora del experimento de E2; solo
                                                          laboratorio: la captura real descarga una página
                                                          a la vez para no cargar al servidor del SNIIM)

  Cada corrida se lanza en un proceso aparte para medir su memoria (RSS máxima del proceso y sus hijos,
  muestreada cada 20 ms). Respuestas: tiempo, memoria, % de filas mal leídas EN SILENCIO (se guardarían con
  contenido equivocado o faltarían sin aviso) y % de filas en páginas DETECTADAS como incompletas (que el
  extractor vuelve a pedir en lugar de guardar).

Parte B — capturas diarias reales del SNIIM en bronce (deduplicación por contenido):
  Se recorren en orden las capturas diarias guardadas en E1 y E2 y se cuenta cuántas eran idénticas byte por
  byte a la anterior (en E3 ya no se escriben), cuánto espacio ocupaban y cuántos duplicados tenía que
  resolver la puerta de calidad.

Uso:
    python -m laboratorio.optimizacion_captura            # 5 repeticiones por variante, orden aleatorio
Escribe calidad/optimizacion/captura_corridas.csv, captura_resumen.json y bronce_deduplicacion.json.
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import random
import subprocess
import sys
import time
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path

import pandas as pd
import psutil

from laboratorio.banco_sniim import BANCO, CAMPOS, MANIFIESTO, PAGINAS, generar, leer_pagina

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "calidad" / "optimizacion"
VARIANTES = ["E1", "antes", "despues", "despues_paralelo"]


def leer_e3(ruta: str):
    """Lee una página con el extractor de producción de E3. Devuelve (nombre, filas, detectada_incompleta)."""
    from extractores.sniim import PaginaIncompleta, parsear_resultados

    html = Path(ruta).read_text(encoding="utf-8")
    try:
        df = parsear_resultados(html)
    except PaginaIncompleta:
        return Path(ruta).name, [], True
    return Path(ruta).name, [tuple(r) for r in df[CAMPOS].to_numpy().tolist()], False


def _leer_basico(tarea):
    nombre, filas = leer_pagina(tarea)
    return nombre, filas, False


def una_corrida(variante: str) -> dict:
    import logging

    logging.disable(logging.WARNING)  # los avisos de tabla con otro id no deben costar tiempo de consola
    paginas = sorted(PAGINAS.glob("pagina_*.html"))
    inicio = time.perf_counter()
    if variante == "despues":
        res = [leer_e3(str(p)) for p in paginas]
    elif variante == "despues_paralelo":
        with Pool(4) as pool:
            res = pool.map(leer_e3, [str(p) for p in paginas], chunksize=10)
    else:
        parser = "html.parser" if variante == "E1" else "lxml"
        res = [_leer_basico((str(p), parser)) for p in paginas]
    tabla = pd.DataFrame([f for _, filas, _ in res for f in filas], columns=CAMPOS)
    tabla.to_csv(BANCO / f"_salida_{variante}.csv", index=False)
    tiempo = time.perf_counter() - inicio
    esperado = json.loads((BANCO / "esperado.json").read_text(encoding="utf-8"))
    total = silenciosas = detectadas = 0
    for nombre, filas, incompleta in res:
        objetivo = [tuple(f) for f in esperado[nombre]]
        total += len(objetivo)
        if incompleta:
            detectadas += len(objetivo)
            continue
        leidas = set(filas)
        silenciosas += sum(f not in leidas for f in objetivo)
    (BANCO / f"_salida_{variante}.csv").unlink(missing_ok=True)
    return {
        "tiempo_s": round(tiempo, 4),
        "pct_mal_leidas_silencio": round(100 * silenciosas / total, 3),
        "pct_detectadas_reintento": round(100 * detectadas / total, 3),
        "pct_correctas": round(100 * (total - silenciosas - detectadas) / total, 3),
        "filas_esperadas": total,
    }


def medir(variante: str) -> dict:
    proc = psutil.Popen(
        [sys.executable, "-m", "laboratorio.optimizacion_captura", "_una", variante],
        cwd=RAIZ,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    pico = 0
    while proc.poll() is None:
        try:
            pico = max(pico, proc.memory_info().rss + sum(h.memory_info().rss for h in proc.children(recursive=True)))
        except psutil.Error:
            pass
        time.sleep(0.02)
    salida = json.loads(proc.stdout.read().decode("utf-8").strip().splitlines()[-1])
    return {**salida, "memoria_mb": round(pico / 1e6, 1)}


def deduplicacion_bronce() -> dict:
    """Parte B: recorre las capturas diarias reales y mide qué habría evitado la deduplicación."""
    archivos = sorted(
        (RAIZ / "data" / "bronce" / "sniim").glob("fecha=*/sniim_diario_*.csv"), key=lambda r: r.stem.rsplit("_", 1)[-1]
    )
    previo, repetidas, bytes_rep, bytes_tot = None, [], 0, 0
    filas_todas, filas_unicas_archivos = 0, 0
    for r in archivos:
        contenido = r.read_bytes()
        h = hashlib.sha256(contenido).hexdigest()
        bytes_tot += len(contenido)
        filas = max(contenido.count(b"\n") - 1, 0)
        filas_todas += filas
        if h == previo:
            repetidas.append(r.name)
            bytes_rep += len(contenido)
        else:
            filas_unicas_archivos += filas
        previo = h
    return {
        "capturas_diarias": len(archivos),
        "identicas_a_la_anterior": len(repetidas),
        "pct_identicas": round(100 * len(repetidas) / len(archivos), 1) if archivos else 0,
        "bytes_totales": bytes_tot,
        "bytes_evitados": bytes_rep,
        "filas_que_llegaban_a_la_puerta": filas_todas,
        "filas_que_llegan_con_deduplicacion": filas_unicas_archivos,
        "filas_repetidas_evitadas": filas_todas - filas_unicas_archivos,
        "archivos_evitados": repetidas,
    }


def main(repeticiones: int = 5, semilla: int = 2026) -> None:
    if not MANIFIESTO.exists() or not (BANCO / "esperado.json").exists():
        generar()
    SALIDA.mkdir(parents=True, exist_ok=True)
    for v in VARIANTES:  # calentamiento: carga librerías y caché del disco, no se registra
        medir(v)
    orden = VARIANTES * repeticiones
    random.Random(semilla).shuffle(orden)
    filas = []
    for k, v in enumerate(orden, start=1):
        r = medir(v)
        print(
            f"[{k}/{len(orden)}] {v:<8} {r['tiempo_s']:6.2f} s · {r['memoria_mb']:5.0f} MB · "
            f"mal leídas en silencio {r['pct_mal_leidas_silencio']:.3f} % · detectadas {r['pct_detectadas_reintento']:.3f} %",
            flush=True,
        )
        filas.append({"orden": k, "variante": v, **r})
    corridas = pd.DataFrame(filas)
    corridas.to_csv(SALIDA / "captura_corridas.csv", index=False)
    med = corridas.groupby("variante")[
        ["tiempo_s", "memoria_mb", "pct_mal_leidas_silencio", "pct_detectadas_reintento", "pct_correctas"]
    ].median()
    a, d = med.loc["antes"], med.loc["despues"]
    resumen = {
        "medianas": med.round(3).to_dict(orient="index"),
        "cambio_antes_a_despues": {
            "tiempo_pct": round(100 * (d.tiempo_s / a.tiempo_s - 1), 1),
            "veces_mas_rapido": round(a.tiempo_s / d.tiempo_s, 2),
            "memoria_pct": round(100 * (d.memoria_mb / a.memoria_mb - 1), 1),
            "mal_leidas_silencio_puntos": round(d.pct_mal_leidas_silencio - a.pct_mal_leidas_silencio, 3),
        },
        "repeticiones": repeticiones,
        "equipo": {
            "sistema": platform.platform(),
            "nucleos": os.cpu_count(),
            "python": platform.python_version(),
            "medido_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        },
        "paginas": 220,
    }
    (SALIDA / "captura_resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    dedup = deduplicacion_bronce()
    (SALIDA / "bronce_deduplicacion.json").write_text(json.dumps(dedup, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(resumen, ensure_ascii=False, indent=2))
    print({k: v for k, v in dedup.items() if k != "archivos_evitados"})


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "_una":
        print(json.dumps(una_corrida(sys.argv[2])))
    else:
        main()
