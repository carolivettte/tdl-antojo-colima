"""Ejecuta el pipeline completo: bronce -> plata (puerta de calidad) -> oro (con la capa geoespacial)
-> perfiles multivariados (E3) -> pronóstico -> linaje.

Uso:
    python -m pipeline.ejecutar            # lo corre GitHub Actions después de cada captura
    python -m pipeline.ejecutar --forzar   # reconstruye aunque nada haya cambiado
    python -m pipeline.ejecutar --verificar  # falla si la puerta baja del umbral (lo usa la captura diaria)
    python -m pipeline.ejecutar --verificar --forzar  # integración continua: siempre reconstruye y verifica

Ejecución incremental (optimización E3): antes de importar pandas, GeoPandas o statsmodels se calcula una
huella de la entrada (los SHA-256 de todos los archivos de bronce y el código del pipeline). Si es igual a
la de la última corrida y oro existe, no hay nada que recalcular y el pipeline termina en menos de un
segundo. Las capturas sin datos nuevos ya no escriben bronce (deduplicación por contenido), así que esto
pasa en la mayoría de las corridas: el SNIIM publica martes y viernes y la captura corre dos veces al día.

El umbral es el objetivo de calidad 3 de E0: al menos 98% de registros válidos.
"""

import hashlib
import json
import sys
from pathlib import Path

from extractores.base import logger
from extractores.config import DATA, RAIZ

UMBRAL_VALIDEZ = 0.98
HUELLA = DATA / "plata" / "huella_entrada.json"
CODIGO = ["pipeline/*.py", "config/*.yaml"]


def huella_entrada(datos: Path = DATA, raiz: Path = RAIZ) -> str:
    """SHA-256 de todo lo que determina oro: archivos de bronce (sus huellas) y código del pipeline."""
    h = hashlib.sha256()
    for meta in sorted((datos / "bronce").glob("*/fecha=*/*.meta.json")):
        try:
            sha = json.loads(meta.read_text(encoding="utf-8")).get("sha256", "")
        except ValueError:
            sha = ""
        h.update(f"{meta.parent.parent.name}/{meta.name}:{sha}\n".encode())
    for patron in CODIGO:
        for archivo in sorted(raiz.glob(patron)):
            h.update(archivo.name.encode() + hashlib.sha256(archivo.read_bytes().replace(b"\r\n", b"\n")).digest())
    return h.hexdigest()


def sin_cambios(huella: str) -> bool:
    if not HUELLA.exists() or not (DATA / "oro" / "linaje.csv").exists():
        return False
    try:
        return json.loads(HUELLA.read_text(encoding="utf-8")).get("huella") == huella
    except ValueError:
        return False


def main(verificar: bool = False, forzar: bool = False) -> int:
    huella = huella_entrada()
    if not forzar and sin_cambios(huella):
        logger.info("[INCREMENTAL] bronce y código sin cambios desde la última corrida: oro sigue vigente")
        return 0
    # Imports pesados solo cuando sí hay que reconstruir (ahorran memoria y tiempo en las corridas sin cambios).
    from pipeline.geo import construir_geo
    from pipeline.linaje import escribir_linaje
    from pipeline.multivariado import construir_perfiles
    from pipeline.oro import actualizar_diccionario, construir_oro
    from pipeline.plata import construir_plata
    from pipeline.pronostico import construir_pronostico

    reportes = construir_plata()
    for fuente, r in reportes.items():
        logger.info(
            f"[PUERTA] {fuente}: {r['registros_bronce']} en bronce, {r['duplicados_exactos_resueltos']} duplicados "
            f"resueltos, {r['validos_plata']} a plata, {r['cuarentena']} a cuarentena (validez {r['tasa_validez']})"
        )
        for motivo, n in r["motivos"].items():
            logger.info(f"[CUARENTENA] {fuente}: {n} por '{motivo}'")
    tablas = construir_oro()
    logger.info(f"[ORO] tablas: {tablas}")
    geo = construir_geo()
    if geo:
        logger.info(f"[GEO] tablas: {geo}")
        logger.info(f"[PERFILES] tablas: {construir_perfiles()}")
    try:
        modelos = construir_pronostico()
        elegido = modelos[modelos["elegido"]].iloc[0]
        logger.info(f"[PRONOSTICO] elegido {elegido['modelo']} (RMSE {elegido['rmse']}, MAPE {elegido['mape']}%)")
    except Exception:
        # Si el pronóstico falla, el tablero conserva el último publicado y el error queda en el log.
        logger.exception("[PRONOSTICO] no se pudo actualizar")
    linaje = escribir_linaje(DATA, RAIZ)
    logger.info(
        f"[LINAJE] {linaje['filas_trazables']}/{linaje['filas_oro_con_linaje']} filas de oro trazables "
        f"({linaje['pct_trazable']}%), {linaje['archivos_integros']}/{linaje['archivos_bronce']} archivos de bronce íntegros"
    )
    actualizar_diccionario()
    if linaje["tablas_sin_linaje"]:
        logger.warning(f"[LINAJE] tablas sin linaje: {linaje['tablas_sin_linaje']}")
    HUELLA.write_text(json.dumps({"huella": huella}, indent=2), encoding="utf-8")
    if verificar:
        bajos = {
            f: r["tasa_validez"]
            for f, r in reportes.items()
            if r["tasa_validez"] is not None and r["tasa_validez"] < UMBRAL_VALIDEZ
        }
        if bajos:
            logger.error(f"[PUERTA] validez por debajo de {UMBRAL_VALIDEZ:.0%}: {bajos}")
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(verificar="--verificar" in sys.argv, forzar="--forzar" in sys.argv))
