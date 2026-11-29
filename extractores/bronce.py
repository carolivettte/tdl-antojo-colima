"""Escritura en la capa bronce con metadatos de captura y bitácora de ejecuciones.

Es la misma idea de la zona de aterrizaje (landing zone) de la sesión 13:
- Datos tal como llegaron (sin limpiar), particionados por fuente y fecha de captura.
- Huella SHA-256 de cada archivo para validar su integridad.
- Una bitácora (CSV) con cada ejecución, como ya_procesados.txt.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from extractores.config import BITACORA, BRONCE

_TOKEN_RE = re.compile(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")


def ocultar_token(texto: str) -> str:
    """Reemplaza cualquier token con formato UUID por *** antes de guardarlo."""
    return _TOKEN_RE.sub("***", texto or "")


def ahora_utc() -> datetime:
    return datetime.now(timezone.utc)


# Optimización E3: archivos que no se escribieron porque su contenido es idéntico a la captura anterior.
OMITIDOS: list[dict] = []


def ultimo_bronce(fuente: str, nombre: str, carpeta_bronce: Path | None = None) -> Path | None:
    """La captura más reciente de esa fuente y ese nombre (por la marca de tiempo del archivo)."""
    base = (carpeta_bronce or BRONCE) / fuente
    candidatos = sorted(base.glob(f"fecha=*/{nombre}_*.csv"), key=lambda r: r.stem.rsplit("_", 1)[-1])
    return candidatos[-1] if candidatos else None


def guardar_bronce(df: pd.DataFrame, fuente: str, nombre: str, meta: dict, deduplicar: bool = True) -> Path:
    """Guarda un DataFrame crudo en data/bronce/<fuente>/fecha=AAAA-MM-DD/.

    Optimización E3 (deduplicación por contenido): si los bytes que se van a escribir son idénticos a la
    captura anterior de la misma fuente (mismo SHA-256), no se escribe un archivo nuevo. En E1 y E2, 26 de
    38 capturas diarias del SNIIM (68 %) repetían exactamente la anterior, porque el SNIIM publica martes y
    viernes y la captura corre dos veces al día. La ejecución queda en la bitácora como "sin cambios".
    """
    marca = ahora_utc()
    contenido = df.to_csv(index=False).encode("utf-8")
    huella = hashlib.sha256(contenido).hexdigest()
    previo = ultimo_bronce(fuente, nombre) if deduplicar else None
    if previo is not None:
        meta_previa = previo.with_suffix(".meta.json")
        sha_previo = (
            json.loads(meta_previa.read_text(encoding="utf-8")).get("sha256")
            if meta_previa.exists()
            else hashlib.sha256(previo.read_bytes()).hexdigest()
        )
        if sha_previo == huella:
            OMITIDOS.append({"fuente": fuente, "nombre": nombre, "igual_a": previo.name, "bytes": len(contenido)})
            return previo
    carpeta = BRONCE / fuente / f"fecha={marca:%Y-%m-%d}"
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / f"{nombre}_{marca:%Y%m%dT%H%M%SZ}.csv"
    ruta.write_bytes(contenido)
    meta = {
        "fuente": fuente,
        "archivo": ruta.name,
        "capturado_utc": marca.isoformat(),
        "registros": int(len(df)),
        "columnas": list(map(str, df.columns)),
        "sha256": huella,
        **{k: ocultar_token(v) if isinstance(v, str) else v for k, v in meta.items()},
    }
    ruta.with_suffix(".meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return ruta


CAMPOS_BITACORA = ["inicio_utc", "fin_utc", "fuente", "modo", "estado", "registros", "duracion_s", "mensaje"]


def registrar_ejecucion(fila: dict) -> None:
    BITACORA.parent.mkdir(parents=True, exist_ok=True)
    nuevo = not BITACORA.exists()
    with open(BITACORA, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS_BITACORA)
        if nuevo:
            w.writeheader()
        w.writerow({k: fila.get(k, "") for k in CAMPOS_BITACORA})
