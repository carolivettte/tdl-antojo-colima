"""E3 · Optimización medida: compara dos versiones del pipeline (antes y después) sobre los MISMOS datos.

Para cada versión (una referencia de git: etiqueta, rama o commit) crea un `git worktree` temporal, le copia
el bronce actual (las dos versiones leen exactamente los mismos archivos) y corre el pipeline completo
`python -m pipeline.ejecutar` varias veces, intercalando antes y después en orden aleatorio. Mide:

  tiempo_s      segundos de reloj de la corrida completa (incluye arrancar Python e importar librerías)
  memoria_mb    memoria residente máxima (RSS) del proceso, muestreada cada 20 ms con psutil
  cuarentena    registros enviados a cuarentena (errores de datos detectados por la puerta)
  fallo         1 si la corrida terminó con error

Dos escenarios, porque la optimización de E3 los trata distinto:
  con_datos_nuevos   llegó una captura nueva: hay que reconstruir todo (en "después" se fuerza con --forzar)
  sin_datos_nuevos   la captura no trajo nada nuevo (68 % de las capturas de E1 y E2): "antes" reconstruye
                     todo igual; "después" lo detecta con la huella de entrada y no recalcula

Además verifica la CALIDAD: que las tablas de oro que existen en las dos versiones tengan los mismos valores
(texto idéntico y números iguales hasta 1e-9; una optimización no debe cambiar los resultados).

Uso:
    python -m scripts.medir_optimizacion --antes <ref> --despues <ref> [--repeticiones 5]
Escribe calidad/optimizacion/pipeline_corridas.csv y pipeline_resumen.json.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import random
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import psutil

from scripts.reproducir import comparar_tablas

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "calidad" / "optimizacion"
# Tablas que dependen del reloj (fecha de evaluación) y no sirven para comparar resultados.
SIN_COMPARAR = {"linaje.csv"}


def git(*args, cwd=RAIZ) -> str:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def preparar(ref: str, base: Path) -> Path:
    destino = base / ref.replace("/", "_")
    git("worktree", "add", "--detach", str(destino), ref)
    for sub in ("plata", "oro", "cuarentena"):
        shutil.rmtree(destino / "data" / sub, ignore_errors=True)
        (destino / "data" / sub).mkdir(parents=True, exist_ok=True)
    shutil.rmtree(destino / "data" / "bronce", ignore_errors=True)
    shutil.copytree(RAIZ / "data" / "bronce", destino / "data" / "bronce")
    return destino


def medir(carpeta: Path, *args: str) -> dict:
    inicio = time.perf_counter()
    proc = psutil.Popen(
        [sys.executable, "-m", "pipeline.ejecutar", *args], cwd=carpeta, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE
    )
    pico = 0
    while proc.poll() is None:
        try:
            rss = proc.memory_info().rss + sum(h.memory_info().rss for h in proc.children(recursive=True))
            pico = max(pico, rss)
        except psutil.Error:
            pass
        time.sleep(0.02)
    tiempo = time.perf_counter() - inicio
    err = proc.stderr.read().decode("utf-8", "replace")
    reporte = carpeta / "data" / "plata" / "reporte_puerta.json"
    cuarentena = sum(r["cuarentena"] for r in json.loads(reporte.read_text(encoding="utf-8"))) if reporte.exists() else None
    return {
        "tiempo_s": round(tiempo, 3),
        "memoria_mb": round(pico / 1e6, 1),
        "cuarentena": cuarentena,
        "fallo": int(proc.returncode != 0 or "Traceback" in err),
    }


def comparar_oro(antes: Path, despues: Path) -> dict:
    """Tablas de oro comunes: idénticas byte por byte o equivalentes (mismo texto y números hasta 1e-9)."""
    r = comparar_tablas(antes / "data" / "oro", despues / "data" / "oro", frozenset(SIN_COMPARAR))
    return {k: r[k] for k in ("comparadas", "identicas", "equivalentes_redondeo", "distintas")} | {
        "solo_despues": r["nuevas_en_reconstruida"]
    }


def resumir(corridas: pd.DataFrame) -> dict:
    res = {}
    for escenario, e in corridas.groupby("escenario"):
        res[escenario] = {}
        for m in ("tiempo_s", "memoria_mb"):
            a, d = e.loc[e.version == "antes", m], e.loc[e.version == "despues", m]
            res[escenario][m] = {
                "antes_mediana": float(a.median()),
                "despues_mediana": float(d.median()),
                "cambio_pct": round(100 * (d.median() / a.median() - 1), 1),
            }
        res[escenario]["fallos"] = e.groupby("version")["fallo"].sum().to_dict()
    res["cuarentena"] = corridas.groupby("version")["cuarentena"].max().to_dict()
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--antes", required=True)
    ap.add_argument("--despues", required=True)
    ap.add_argument("--repeticiones", type=int, default=5)
    ap.add_argument("--semilla", type=int, default=2026)
    a = ap.parse_args(argv)
    SALIDA.mkdir(parents=True, exist_ok=True)
    base = Path(tempfile.mkdtemp(prefix="medir_"))
    carpetas = {}
    try:
        carpetas = {"antes": preparar(a.antes, base), "despues": preparar(a.despues, base)}
        for c in carpetas.values():  # corrida de calentamiento (caché de disco y de Python), no se registra
            medir(c)
        orden = [(v, e) for v in ("antes", "despues") for e in ("con_datos_nuevos", "sin_datos_nuevos")]
        orden = orden * a.repeticiones
        random.Random(a.semilla).shuffle(orden)
        filas = []
        for k, (version, escenario) in enumerate(orden, start=1):
            args = ("--forzar",) if (version == "despues" and escenario == "con_datos_nuevos") else ()
            r = medir(carpetas[version], *args)
            print(f"[{k}/{len(orden)}] {version:<8} {escenario:<17} {r['tiempo_s']:6.2f} s · {r['memoria_mb']:4.0f} MB")
            filas.append({"orden": k, "version": version, "escenario": escenario, "ref": getattr(a, version), **r})
        corridas = pd.DataFrame(filas)
        medir(carpetas["antes"])  # deja oro de las dos versiones construido por completo antes de comparar
        medir(carpetas["despues"], "--forzar")
        resumen = resumir(corridas) | {
            "antes": a.antes,
            "antes_commit": git("rev-parse", "--short", a.antes),
            "despues": a.despues,
            "despues_commit": git("rev-parse", "--short", a.despues),
            "repeticiones": a.repeticiones,
            "equipo": {
                "sistema": platform.platform(),
                "nucleos": os.cpu_count(),
                "python": platform.python_version(),
                "medido_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            },
            "oro": comparar_oro(carpetas["antes"], carpetas["despues"]),
        }
        corridas.to_csv(SALIDA / "pipeline_corridas.csv", index=False)
        (SALIDA / "pipeline_resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(resumen, ensure_ascii=False, indent=2))
    finally:
        for c in carpetas.values():
            subprocess.run(["git", "worktree", "remove", "--force", str(c)], cwd=RAIZ, capture_output=True)
        shutil.rmtree(base, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
