"""E3 · Prueba de reproducibilidad (criterio del Sello TDL): "un tercero clona el repositorio y obtiene los
mismos resultados".

Hace exactamente lo que haría un tercero, pero automático:
  1. Crea una copia limpia del commit actual (`git worktree`, equivalente a un `git clone`).
  2. Guarda la capa oro que viene versionada en esa copia (la que publicamos).
  3. Borra plata y oro y los reconstruye desde bronce con `python -m pipeline.ejecutar --forzar`.
  4. Compara cada tabla reconstruida contra la publicada: idéntica byte por byte, equivalente (mismos
     textos y números iguales hasta 1e-9) o distinta.

Sale con código 1 si alguna tabla es distinta. Corre en integración continua en cada cambio.

Uso:
    python -m scripts.reproducir            # escribe calidad/reproducibilidad.json
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
REPORTE = RAIZ / "calidad" / "reproducibilidad.json"
# Errores de ajuste de los modelos: el optimizador numérico de Holt-Winters da diferencias en el tercer
# decimal entre versiones de scipy/statsmodels (no entre corridas). Se acepta 1 % relativo, pero el modelo
# elegido y el pronóstico publicado (pronostico.csv) deben coincidir exactamente.
TOLERANCIA_RELATIVA = {"comparacion_modelos.csv": 0.01}


def comparar_tablas(publicada: Path, reconstruida: Path, ignorar: frozenset[str] = frozenset()) -> dict:
    """Compara las tablas CSV de dos carpetas de oro."""
    a = {r.name for r in publicada.glob("*.csv")} - ignorar
    b = {r.name for r in reconstruida.glob("*.csv")} - ignorar
    identicas, equivalentes, distintas = [], [], []
    for n in sorted(a & b):
        if hashlib.sha256((publicada / n).read_bytes()).digest() == hashlib.sha256((reconstruida / n).read_bytes()).digest():
            identicas.append(n)
            continue
        try:
            pd.testing.assert_frame_equal(
                pd.read_csv(publicada / n),
                pd.read_csv(reconstruida / n),
                check_exact=False,
                rtol=TOLERANCIA_RELATIVA.get(n, 0),
                atol=1e-9,
            )
            equivalentes.append(n)
        except AssertionError:
            distintas.append(n)
    return {
        "comparadas": len(a & b),
        "identicas": identicas,
        "equivalentes_redondeo": equivalentes,
        "distintas": distintas,
        "faltan_en_reconstruida": sorted(a - b),
        "nuevas_en_reconstruida": sorted(b - a),
    }


def main() -> int:
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RAIZ, capture_output=True, text=True).stdout.strip()
    base = Path(tempfile.mkdtemp(prefix="reproducir_"))
    copia = base / "clon"
    try:
        subprocess.run(["git", "worktree", "add", "--detach", str(copia), "HEAD"], cwd=RAIZ, check=True, capture_output=True)
        publicada = base / "oro_publicada"
        shutil.copytree(copia / "data" / "oro", publicada)
        for sub in ("plata", "oro", "cuarentena"):
            shutil.rmtree(copia / "data" / sub, ignore_errors=True)
            (copia / "data" / sub).mkdir(parents=True)
        r = subprocess.run([sys.executable, "-m", "pipeline.ejecutar", "--forzar"], cwd=copia, capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stderr[-2000:])
            return 1
        resultado = comparar_tablas(publicada, copia / "data" / "oro")
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(copia)], cwd=RAIZ, capture_output=True)
        shutil.rmtree(base, ignore_errors=True)
    resultado = {"commit": commit, "evaluado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), **resultado}
    resultado["reproducible"] = not resultado["distintas"] and not resultado["faltan_en_reconstruida"]
    REPORTE.write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0 if resultado["reproducible"] else 1


if __name__ == "__main__":
    sys.exit(main())
