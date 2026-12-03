"""Exporta la capa oro a los JSON que lee el sitio web (web/datos/).

Correr después del pipeline:
    python -m scripts.exportar_web

No consulta fuentes ni calcula nada nuevo: solo reorganiza lo que ya está en
data/oro, data/plata, data/bitacora y calidad/ para que el sitio lo lea rápido.
"""

import json
import re
import shutil
from pathlib import Path

import pandas as pd
import yaml

RAIZ = Path(__file__).resolve().parents[1]
DATA = RAIZ / "data"
SALIDA = RAIZ / "web" / "datos"

NOMBRES = {
    "aguacate": "Aguacate",
    "cebolla": "Cebolla",
    "chile_jalapeno": "Chile jalapeño",
    "chile_serrano": "Chile serrano",
    "limon": "Limón",
    "papa": "Papa",
    "tomate_saladette": "Jitomate saladette",
    "tomate_verde": "Tomate verde",
}
TIPOS_ZONA = {
    "Centralidad comercial alto · Antojo de barrio alto": "Zona concurrida y taquera",
    "Centralidad comercial alto · Antojo de barrio bajo": "Centro comercial de muchos giros",
    "Centralidad comercial bajo · Antojo de barrio alto": "Barrio de taquerías pequeñas",
    "Centralidad comercial bajo · Antojo de barrio bajo": "Periferia con poca oferta",
}


def leer_json(ruta: Path) -> dict:
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}


def canasta() -> list[dict]:
    d = pd.read_csv(DATA / "oro" / "indice_costo_taco.csv")
    return [
        {
            "mes": r.mes,
            "costo": round(float(r.costo_canasta_kg), 1),
            "indice": round(float(r.indice), 1),
            "imputados": r.insumos_imputados if isinstance(r.insumos_imputados, str) else "",
        }
        for r in d.itertuples()
    ]


def insumos() -> list[dict]:
    p = pd.read_csv(DATA / "oro" / "precios_mensuales.csv")
    salida = []
    for clave, g in p.sort_values("mes").groupby("insumo"):
        salida.append(
            {
                "clave": clave,
                "nombre": NOMBRES.get(clave, clave),
                "tipo": g["tipo"].iloc[0],
                "serie": [[r.mes, round(float(r.precio_mediana), 2), bool(r.imputado)] for r in g.itertuples()],
            }
        )
    return salida


def tortilla() -> dict:
    """Precio mensual del kilo de tortilla en tortillerías de Colima (SNIIM). Vacío si aún no se captura."""
    ruta = DATA / "oro" / "precio_tortilla_mensual.csv"
    if not ruta.exists():
        return {"serie": []}
    d = pd.read_csv(ruta)
    return {"serie": [[r.mes, round(float(r.precio_kg), 2)] for r in d.itertuples()]}


def recetas() -> dict:
    """Recetas de referencia de la calculadora (config/recetas.yaml): supuestos que el taquero ajusta."""
    return yaml.safe_load((RAIZ / "config" / "recetas.yaml").read_text(encoding="utf-8"))


def calendario() -> list[float]:
    """Mediana 2020-2025 de cuánto se aleja cada mes del promedio de su año (en %)."""
    d = pd.read_csv(DATA / "oro" / "indice_costo_taco.csv")
    d = d[(d["mes"] >= "2020") & (d["mes"] < "2026")].copy()
    d["anio"], d["m"] = d["mes"].str[:4], d["mes"].str[5:].astype(int)
    d["desvio"] = (d["indice"] / d.groupby("anio")["indice"].transform("mean") - 1) * 100
    med = d.groupby("m")["desvio"].median()
    return [round(float(med.get(m, 0)), 1) for m in range(1, 13)]


def pronostico() -> dict:
    p = pd.read_csv(DATA / "oro" / "pronostico.csv")
    m = pd.read_csv(DATA / "oro" / "comparacion_modelos.csv")
    elegido = m[m["elegido"]].iloc[0]
    fut = p[p["tipo"] == "pronostico"]
    obs = p[p["tipo"] == "observado"].iloc[-1]
    return {
        "modelo": f"{elegido['modelo']} {elegido['detalle']}".strip(),
        "rmse": round(float(elegido["rmse"]), 1),
        "mape": round(float(elegido["mape"]), 1),
        "modelos_comparados": len(m),
        "ultimo_observado": {"mes": obs["mes"], "indice": round(float(obs["valor"]), 1)},
        "meses": [
            {"mes": r.mes, "indice": round(r.valor, 1), "li": round(r.li_95, 1), "ls": round(r.ls_95, 1)}
            for r in fut.itertuples()
        ],
    }


def municipios() -> list[dict]:
    g = pd.read_csv(DATA / "oro" / "geo_municipios.csv", dtype={"municipio_clave": str})
    c = pd.read_csv(DATA / "oro" / "competencia_municipio.csv", dtype={"municipio_clave": str})
    total = c.groupby("municipio_clave")["negocios"].sum()
    return [
        {
            "clave": r.municipio_clave,
            "nombre": r.municipio,
            "taquerias": int(r.taquerias),
            "negocios_comida": int(total.get(r.municipio_clave, 0)),
            "escuelas": int(r.escuela),
            "salud": int(r.salud),
            "taquerias_km2": round(float(r.taquerias_km2), 3),
            "afluencia_por_taqueria": round(float(r.afluencia_por_taqueria), 2),
            "pct_semifijas": round(float(r.pct_semifijas), 1),
        }
        for r in g.itertuples()
    ]


def puntos() -> list[list]:
    """[lat, lon, categoría] sin nombres ni domicilios."""
    p = pd.read_csv(DATA / "oro" / "geo_puntos.csv")
    return [[round(r.latitud, 5), round(r.longitud, 5), r.categoria] for r in p.itertuples()]


def zonas() -> dict:
    p = pd.read_csv(DATA / "oro" / "perfiles_celdas.csv", dtype={"municipio_clave": str})
    p["tipo"] = p["perfil"].map(TIPOS_ZONA)
    reparto = pd.crosstab(p["grupo"], p["tipo"], normalize="index").mul(100).round(0)
    return {
        "celdas": [
            [round(r.latitud, 5), round(r.longitud, 5), r.tipo, r.grupo, int(r.negocios), int(r.afluencia)]
            for r in p.itertuples()
        ],
        "reparto": {g: {t: int(v) for t, v in fila.items()} for g, fila in reparto.iterrows()},
    }


def confianza() -> dict:
    puerta = leer_json(DATA / "plata" / "reporte_puerta.json")
    sniim = next((x for x in puerta if x.get("fuente") == "sniim"), {}) if isinstance(puerta, list) else {}
    fiab = leer_json(DATA / "bitacora" / "fiabilidad.json")
    sello = RAIZ / "calidad" / "sello-tdl.md"
    cumplidos = re.search(r"(\d+) de (\d+) criterios cumplidos", sello.read_text(encoding="utf-8")) if sello.exists() else None
    ejec = pd.read_csv(DATA / "bitacora" / "ejecuciones.csv")
    ok = ejec[ejec["estado"] == "ok"]
    return {
        "ultima_captura_utc": str(ok["fin_utc"].iloc[-1]) if len(ok) else "",
        "registros_sniim": int(sniim.get("validos_plata", 0)),
        "validez_sniim": sniim.get("tasa_validez"),
        "cuarentena_sniim": int(sniim.get("cuarentena", 0)),
        "dias_exitosos": fiab.get("dias_exitosos"),
        "dias_esperados": fiab.get("dias_esperados"),
        "disponibilidad": fiab.get("disponibilidad"),
        "sello": f"{cumplidos.group(1)}/{cumplidos.group(2)}" if cumplidos else None,
    }


def main() -> None:
    SALIDA.mkdir(parents=True, exist_ok=True)
    datos = {
        "canasta": canasta(),
        "insumos": insumos(),
        "tortilla": tortilla(),
        "recetas": recetas(),
        "calendario": calendario(),
        "pronostico": pronostico(),
        "municipios": municipios(),
        "puntos": puntos(),
        "zonas": zonas(),
        "confianza": confianza(),
    }
    (SALIDA / "datos.json").write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    shutil.copyfile(DATA / "oro" / "geo_municipios.geojson", SALIDA / "municipios.geojson")
    print(f"Sitio: datos exportados a {SALIDA.relative_to(RAIZ)} ({len(datos['canasta'])} meses de canasta)")


if __name__ == "__main__":
    main()
