"""E3 · Solicitud del Sello TDL: junta la evidencia medida de cada criterio y dice si se cumple.

Criterios y umbrales del proyecto:
  Disponibilidad de la captura      ≥ 95 % en los últimos 14 días      data/bitacora/fiabilidad.json
  Completitud de la capa oro         ≥ 95 % (ISO/IEC 25012)            calidad/iso25012.json
  Cobertura de pruebas automáticas   ≥ 60 %                            calidad/iso25010.json (pytest-cov)
  Secretos expuestos                 0                                 calidad/iso25010.json + gitleaks en CI
  Hallazgos críticos abiertos        0                                 calidad/auditoria-E3.md
  Reproducibilidad                   un tercero obtiene lo mismo       calidad/reproducibilidad.json

Uso:
    python -m scripts.sello      # escribe calidad/sello-tdl.md
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone

from extractores.config import DATA, RAIZ

CALIDAD = RAIZ / "calidad"


def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else None


def criterio_iso(datos, nombre):
    if not datos:
        return None
    for r in datos["resultados"]:
        if r["caracteristica"] == nombre:
            return r
    return None


def criticos_abiertos() -> tuple[int | None, str]:
    """Cuenta en calidad/auditoria-E3.md las filas de hallazgos con severidad Crítico que no estén cerradas."""
    ruta = CALIDAD / "auditoria-E3.md"
    if not ruta.exists():
        return None, "Falta calidad/auditoria-E3.md"
    texto = ruta.read_text(encoding="utf-8")
    # La sección 2 son los hallazgos que NOSOTROS levantamos al otro equipo: no son nuestros y no cuentan.
    if "## 2." in texto and "## 3." in texto:
        texto = texto[: texto.index("## 2.")] + texto[texto.index("## 3.") :]
    filas = [f for f in texto.splitlines() if re.match(r"^\| *(AC|AE|AP|H)-?\d+", f)]
    criticos = [f for f in filas if re.search(r"\|\s*\**cr[ií]tico\**\s*\|", f, re.I)]
    abiertos = [f for f in criticos if not re.search(r"\|\s*\**cerrado", f, re.I)]
    return len(abiertos), f"{len(filas)} hallazgos registrados, {len(criticos)} críticos, {len(abiertos)} críticos abiertos"


def main() -> None:
    fiab = leer(DATA / "bitacora" / "fiabilidad.json") or {}
    u14 = fiab.get("ultimos_14_dias", {})
    iso12 = leer(CALIDAD / "iso25012.json")
    iso10 = leer(CALIDAD / "iso25010.json")
    repro = leer(CALIDAD / "reproducibilidad.json")
    comp = criterio_iso(iso12, "Completitud")
    cob = criterio_iso(iso10, "Mantenibilidad")
    seg = criterio_iso(iso10, "Seguridad")
    crit, crit_ev = criticos_abiertos()
    filas = [
        (
            "Disponibilidad medida de la captura",
            "≥ 95 % en los últimos 14 días",
            None if not u14 else 100 * u14["disponibilidad"],
            lambda v: v is not None and v >= 95,
            f"{u14.get('dias_exitosos')} de {u14.get('dias_esperados')} días exitosos del {u14.get('periodo', {}).get('desde')} "
            f"al {str(u14.get('periodo', {}).get('hasta', ''))[:10]}; tasa de éxito {100 * u14.get('tasa_exito', 0):.1f} % "
            "([fiabilidad.md](fiabilidad.md))",
            "%",
        ),
        (
            "Completitud de la capa oro (ISO/IEC 25012)",
            "≥ 95 %",
            comp["valor"] if comp else None,
            lambda v: v is not None and v >= 95,
            (comp["evidencia"] if comp else "Falta iso25012.json") + " ([iso25012.md](iso25012.md))",
            "%",
        ),
        (
            "Cobertura de pruebas automáticas",
            "≥ 60 %",
            cob["valor"] if cob else None,
            lambda v: v is not None and v >= 60,
            (cob["evidencia"] if cob else "Falta iso25010.json") + " CI exige ≥ 80 %.",
            "%",
        ),
        (
            "Secretos expuestos en el repositorio",
            "0",
            seg["valor"] if seg else None,
            lambda v: v is not None and v == 0,
            (seg["evidencia"] if seg else "Falta iso25010.json") + " ([iso25010.md](iso25010.md))",
            "",
        ),
        (
            "Hallazgos críticos de auditoría abiertos",
            "0",
            crit,
            lambda v: v is not None and v == 0,
            crit_ev + " ([auditoria-E3.md](auditoria-E3.md))",
            "",
        ),
        (
            "Reproducibilidad",
            "Un tercero clona el repositorio y obtiene los mismos resultados",
            None if not repro else (1 if repro["reproducible"] else 0),
            lambda v: v == 1,
            "Sin medición"
            if not repro
            else (
                f"Commit {repro['commit']}: copia limpia, oro reconstruido desde bronce; "
                f"{len(repro['identicas'])} tablas idénticas byte por byte, {len(repro['equivalentes_redondeo'])} "
                f"equivalentes, {len(repro['distintas'])} distintas ([reproducibilidad.json](reproducibilidad.json), "
                "paso de CI `python -m scripts.reproducir`)"
            ),
            "",
        ),
    ]
    lineas = [
        "# Solicitud del Sello TDL · Observatorio Antojo Colima",
        "",
        f"Generado por `python -m scripts.sello` el {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC con la evidencia "
        "medida más reciente del repositorio. Ningún valor se escribe a mano.",
        "",
        "| Criterio | Umbral mínimo | Valor medido | Cumple | Evidencia |",
        "|---|---|---|---|---|",
    ]
    cumplen = 0
    for nombre, umbral, valor, regla, evidencia, unidad in filas:
        ok = regla(valor)
        cumplen += ok
        if nombre == "Reproducibilidad":
            texto = "—" if valor is None else ("Sí" if valor == 1 else "No")
        else:
            texto = "—" if valor is None else f"{valor:g}{(' ' + unidad) if unidad else ''}"
        lineas.append(f"| {nombre} | {umbral} | {texto} | {'Sí' if ok else '**No**'} | {evidencia} |")
    lineas += [
        "",
        f"**{cumplen} de {len(filas)} criterios cumplidos.**",
        "",
        "El conteo de críticos incluye la autoauditoría E3 y los hallazgos que nos entregue el equipo que nos audita "
        "(sección 1 de auditoria-E3.md). Antes de crear la etiqueta `e3` se vuelve a correr este script.",
        "",
        "**Cómo lo comprueba un tercero:** `git clone`, `pip install -r requirements.txt`, "
        "`python -m scripts.reproducir` (reconstruye oro desde bronce en una copia limpia y compara) y "
        "`python -m scripts.sello`.",
        "",
    ]
    (CALIDAD / "sello-tdl.md").write_text("\n".join(lineas), encoding="utf-8")
    print(f"Sello TDL: {cumplen}/{len(filas)} criterios")


if __name__ == "__main__":
    main()
