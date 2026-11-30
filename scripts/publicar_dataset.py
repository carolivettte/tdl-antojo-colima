"""E3 · Arma el paquete del dataset publicado (licencia CC BY 4.0) a partir de la capa oro.

Contenido del paquete `dist/antojo-colima-dataset-v<version>.zip`:
  datos/*.csv, datos/geo_municipios.geojson   las tablas de oro (sin datos personales)
  datapackage.json                            descriptor estándar Frictionless Data: tablas, columnas, tipos,
                                              descripciones, licencia, fuentes y huella SHA-256 de cada archivo
  datasheet.md                                ficha técnica (docs/E3/datasheet.md)
  diccionario.md                              diccionario de datos de oro
  LICENSE-DATOS.md, CITATION.cff, README.md
  SHA256SUMS.txt                              huellas para verificar que nadie alteró los archivos

Antes de empaquetar verifica: que ninguna tabla tenga columnas personales, que el linaje esté íntegro y que
todas las columnas estén descritas. Si algo falla, no publica.

Uso:
    python -m scripts.publicar_dataset --version 1.0.1
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
import zipfile
from datetime import datetime, timezone

import pandas as pd

from extractores.config import DATA, RAIZ
from pipeline.esquemas import COLUMNAS_PERSONALES
from pipeline.oro import DESCRIPCIONES

TABLAS = [
    "indice_costo_taco",
    "precios_mensuales",
    "pronostico",
    "comparacion_modelos",
    "dim_insumo",
    "dim_municipio",
    "competencia_municipio",
    "geo_municipios",
    "geo_zonas",
    "geo_puntos",
    "perfiles_celdas",
    "linaje",
]
EXTRA_DATOS = ["geo_municipios.geojson", "perfiles_pca.json"]
DOCS = {
    "datasheet.md": RAIZ / "docs" / "E3" / "datasheet.md",
    "diccionario.md": RAIZ / "docs" / "E1" / "diccionario_oro.md",
    "LICENSE-DATOS.md": RAIZ / "LICENSE-DATOS.md",
    "CITATION.cff": RAIZ / "CITATION.cff",
}
TIPOS = {"int64": "integer", "float64": "number", "bool": "boolean", "object": "string"}


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def verificar(tablas: dict[str, pd.DataFrame]) -> list[str]:
    problemas = []
    for n, df in tablas.items():
        personales = [c for c in df.columns if c.lower() in COLUMNAS_PERSONALES or c.lower() == "nombre"]
        if personales:
            problemas.append(f"{n}: columnas personales {personales}")
        sin_desc = [c for c in df.columns if c not in DESCRIPCIONES.get(n, {})]
        if sin_desc:
            problemas.append(f"{n}: columnas sin descripción {sin_desc}")
    lin = tablas.get("linaje")
    if lin is not None and not lin.drop_duplicates("archivo_bronce")["integro"].astype(bool).all():
        problemas.append("linaje: hay archivos de bronce alterados")
    return problemas


def recurso(nombre: str, df: pd.DataFrame, contenido: bytes) -> dict:
    desc = DESCRIPCIONES.get(nombre, {})
    return {
        "name": nombre,
        "path": f"datos/{nombre}.csv",
        "format": "csv",
        "encoding": "utf-8",
        "description": desc.get("_tabla", ""),
        "bytes": len(contenido),
        "hash": f"sha256:{sha256(contenido)}",
        "schema": {
            "fields": [
                {"name": c, "type": TIPOS.get(str(df[c].dtype), "string"), "description": desc.get(c, "")} for c in df.columns
            ]
        },
        "filas": int(len(df)),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", default="1.0.1")
    a = ap.parse_args(argv)
    oro = DATA / "oro"
    tablas = {n: pd.read_csv(oro / f"{n}.csv") for n in TABLAS if (oro / f"{n}.csv").exists()}
    problemas = verificar(tablas)
    faltan = [n for n, ruta in DOCS.items() if not ruta.exists()]
    if faltan:
        problemas.append(f"faltan documentos: {faltan}")
    if problemas:
        print("NO SE PUBLICA:\n  " + "\n  ".join(problemas))
        return 1
    ahora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    archivos: dict[str, bytes] = {}
    recursos = []
    for n, df in tablas.items():
        contenido = (oro / f"{n}.csv").read_bytes()
        archivos[f"datos/{n}.csv"] = contenido
        recursos.append(recurso(n, df, contenido))
    for extra in EXTRA_DATOS:
        if (oro / extra).exists():
            archivos[f"datos/{extra}"] = (oro / extra).read_bytes()
    for destino, ruta in DOCS.items():
        archivos[destino] = ruta.read_bytes()
    paquete = {
        "name": "antojo-colima",
        "title": "Observatorio Antojo Colima: costo de insumos y competencia de la comida en Colima",
        "version": a.version,
        "created": ahora,
        "licenses": [
            {
                "name": "CC-BY-4.0",
                "title": "Creative Commons Atribución 4.0 Internacional",
                "path": "https://creativecommons.org/licenses/by/4.0/deed.es",
            }
        ],
        "sources": [
            {"title": "SNIIM, Secretaría de Economía", "path": "https://www.economia-sniim.gob.mx/"},
            {"title": "INEGI, DENUE", "path": "https://www.inegi.org.mx/app/mapa/denue/"},
            {"title": "INEGI, Marco Geoestadístico", "path": "https://www.inegi.org.mx/temas/mg/"},
        ],
        "contributors": [
            {"title": "Carol Ivette Rodríguez Lepe", "role": "author"},
            {"title": "Avlix Eduardo Jiménez Cuevas", "role": "author"},
        ],
        "homepage": "https://github.com/carolivettte/tdl-antojo-colima",
        "resources": recursos,
    }
    archivos["datapackage.json"] = json.dumps(paquete, ensure_ascii=False, indent=2).encode("utf-8")
    archivos["README.md"] = (
        f"# Dataset Antojo Colima v{a.version}\n\n"
        "Precios mensuales de 8 insumos taqueros (SNIIM, 2020 en adelante), Índice de Costo del Taco y su "
        "pronóstico, competencia de negocios de comida, capa geoespacial y perfiles multivariados de Colima.\n\n"
        "Lee `datasheet.md` antes de usarlo (usos recomendados y no recomendados). Licencia: CC BY 4.0 "
        "(`LICENSE-DATOS.md`). Verifica la integridad con `sha256sum -c SHA256SUMS.txt`.\n"
    ).encode("utf-8")
    sumas = "".join(f"{sha256(b)}  {n}\n" for n, b in sorted(archivos.items()))
    archivos["SHA256SUMS.txt"] = sumas.encode("utf-8")
    destino = RAIZ / "dist"
    destino.mkdir(exist_ok=True)
    ruta_zip = destino / f"antojo-colima-dataset-v{a.version}.zip"
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as z:
        for n, b in sorted(archivos.items()):
            z.writestr(n, b)
    ruta_zip.write_bytes(buffer.getvalue())
    resumen = {
        "version": a.version,
        "archivo": ruta_zip.name,
        "bytes": ruta_zip.stat().st_size,
        "sha256_zip": sha256(buffer.getvalue()),
        "tablas": {r["name"]: r["filas"] for r in recursos},
        "generado_utc": ahora,
    }
    (RAIZ / "docs" / "E3" / "publicacion.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(resumen, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
