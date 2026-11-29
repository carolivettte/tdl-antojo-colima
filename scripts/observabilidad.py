"""E3 · Observabilidad de datos: los cinco pilares, medidos en cada captura.

Tendencia aplicada (ver calidad/tendencia-observabilidad.md). En lugar de esperar a que alguien vea un número
raro en el tablero, cada corrida revisa la salud de los datos y deja un semáforo:

  1. Frescura      ¿cuándo llegó el último dato NUEVO del SNIIM? (el SNIIM publica martes y viernes)
  2. Volumen       ¿cuántas filas trajo la última captura con datos nuevos, comparada con la mediana?
  3. Esquema       ¿las columnas de la última captura son las esperadas?
  4. Distribución  ¿algún insumo cambió de precio más de lo normal este mes? (z robusto del cambio mensual)
  5. Linaje        ¿todos los archivos de bronce que alimentan oro siguen íntegros (SHA-256)?

Uso:
    python -m scripts.observabilidad     # escribe data/bitacora/observabilidad.json y calidad/observabilidad.md
Sale con código 0 aunque haya alertas (no detiene la captura); las alertas quedan en el reporte y en el log.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from extractores.config import DATA, RAIZ

ESQUEMA_SNIIM = [
    "producto",
    "producto_id",
    "fecha",
    "presentacion",
    "origen",
    "destino",
    "precio_min",
    "precio_max",
    "precio_frec",
    "obs",
]
FRESCURA_MAX_DIAS = 5  # el SNIIM publica dos veces por semana; más de 5 días sin datos nuevos es raro
Z_ALERTA = 3.5


def capturas_sniim() -> pd.DataFrame:
    filas = []
    for meta in sorted((DATA / "bronce" / "sniim").glob("fecha=*/sniim_diario_*.meta.json")):
        m = json.loads(meta.read_text(encoding="utf-8"))
        filas.append(
            {
                "archivo": meta.name,
                "capturado_utc": m["capturado_utc"],
                "registros": m["registros"],
                "columnas": m.get("columnas", []),
            }
        )
    df = pd.DataFrame(filas)
    df["capturado_utc"] = pd.to_datetime(df["capturado_utc"], utc=True, format="ISO8601")
    return df.sort_values("capturado_utc")


def evaluar(ahora: pd.Timestamp) -> dict:
    caps = capturas_sniim()
    ultima = caps.iloc[-1]
    dias = (ahora - ultima["capturado_utc"]).total_seconds() / 86400
    frescura = {
        "ultimo_dato_nuevo_utc": ultima["capturado_utc"].isoformat(),
        "dias": round(dias, 2),
        "umbral_dias": FRESCURA_MAX_DIAS,
        "ok": dias <= FRESCURA_MAX_DIAS,
    }
    mediana = float(caps["registros"].median())
    volumen = {
        "ultima_captura": int(ultima["registros"]),
        "mediana": mediana,
        "relacion": round(ultima["registros"] / mediana, 2) if mediana else None,
        "ok": bool(mediana and 0.5 <= ultima["registros"] / mediana <= 2),
    }
    faltan = sorted(set(ESQUEMA_SNIIM) - set(ultima["columnas"]))
    sobran = sorted(set(ultima["columnas"]) - set(ESQUEMA_SNIIM))
    esquema = {"faltan": faltan, "sobran": sobran, "ok": not faltan and not sobran}

    pm = pd.read_csv(DATA / "oro" / "precios_mensuales.csv")
    pm = pm.sort_values(["insumo", "mes"])
    pm["cambio"] = pm.groupby("insumo")["precio_mediana"].transform(lambda s: np.log(s).diff())
    alertas = []
    for insumo, g in pm.groupby("insumo"):
        historia = g["cambio"].iloc[:-1].dropna()
        mad = 1.4826 * (historia - historia.median()).abs().median()
        ultimo = g.iloc[-1]
        z = (ultimo["cambio"] - historia.median()) / mad if mad else 0.0
        if abs(z) > Z_ALERTA:
            alertas.append(
                {
                    "insumo": insumo,
                    "mes": ultimo["mes"],
                    "cambio_pct": round(100 * (np.exp(ultimo["cambio"]) - 1), 1),
                    "z": round(float(z), 2),
                }
            )
    distribucion = {"umbral_z": Z_ALERTA, "alertas": alertas, "ok": not alertas}

    lin = pd.read_csv(DATA / "oro" / "linaje.csv").drop_duplicates("archivo_bronce")
    linaje = {"archivos": int(len(lin)), "integros": int(lin["integro"].astype(bool).sum())}
    linaje["ok"] = linaje["archivos"] == linaje["integros"]

    pilares = {"frescura": frescura, "volumen": volumen, "esquema": esquema, "distribucion": distribucion, "linaje": linaje}
    return {"evaluado_utc": ahora.isoformat(timespec="seconds"), "sanos": sum(p["ok"] for p in pilares.values()), **pilares}


def reporte(r: dict) -> str:
    def s(ok):
        return "🟢" if ok else "🔴"

    d = r["distribucion"]
    lineas = [
        "# Observabilidad de datos",
        "",
        f"Generado por `python -m scripts.observabilidad` el {r['evaluado_utc'][:16].replace('T', ' ')} UTC, "
        f"después de cada captura. **{r['sanos']} de 5 pilares sanos.**",
        "",
        "| Pilar | Estado | Qué se midió |",
        "|---|---|---|",
        f"| Frescura | {s(r['frescura']['ok'])} | Último dato nuevo del SNIIM hace {r['frescura']['dias']} días "
        f"(alerta si pasan más de {r['frescura']['umbral_dias']}) |",
        f"| Volumen | {s(r['volumen']['ok'])} | La última captura con datos nuevos trajo {r['volumen']['ultima_captura']} filas; "
        f"mediana {r['volumen']['mediana']:.0f} (alerta fuera de 0.5× a 2×) |",
        f"| Esquema | {s(r['esquema']['ok'])} | Columnas faltantes: {r['esquema']['faltan'] or 'ninguna'}; "
        f"nuevas: {r['esquema']['sobran'] or 'ninguna'} |",
        f"| Distribución | {s(d['ok'])} | Cambio mensual de precio con z robusto > {d['umbral_z']}: "
        + (", ".join(f"{a['insumo']} {a['mes']} ({a['cambio_pct']:+.1f} %, z = {a['z']})" for a in d["alertas"]) or "ninguno")
        + " |",
        f"| Linaje | {s(r['linaje']['ok'])} | {r['linaje']['integros']} de {r['linaje']['archivos']} archivos de "
        "bronce íntegros |",
        "",
        "Una alerta de distribución no es un error: puede ser un cambio real del mercado. Significa que alguien "
        "debe revisarlo antes de que el pronóstico lo use como normal.",
        "",
    ]
    return "\n".join(lineas)


def main() -> None:
    r = evaluar(pd.Timestamp(datetime.now(timezone.utc)))
    (DATA / "bitacora" / "observabilidad.json").write_text(
        json.dumps(r, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )
    (RAIZ / "calidad" / "observabilidad.md").write_text(reporte(r), encoding="utf-8")
    print(f"Observabilidad: {r['sanos']}/5 pilares sanos")
    for nombre in ("frescura", "volumen", "esquema", "distribucion", "linaje"):
        if not r[nombre]["ok"]:
            print(f"  ALERTA {nombre}: {json.dumps(r[nombre], ensure_ascii=False, default=str)}")


if __name__ == "__main__":
    main()
