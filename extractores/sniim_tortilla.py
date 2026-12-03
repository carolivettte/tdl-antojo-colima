"""Extractor del SNIIM: precio diario de la tortilla de maíz por kilo en Colima.

Fuente: SNIIM, Secretaría de Economía, «Información mensual de precios diarios de tortilla en
tortillerías y autoservicios de México» (TortillaMesPorDia.asp). Es una consulta pública por mes;
se pide un mes por petición con el mismo extractor ético que el resto del SNIIM.

La página trae una tabla por mes: una fila por ciudad y una columna por día levantado ("4-Nov").
El estado solo aparece en la primera ciudad de cada estado; en las demás viene vacío.
Bronce guarda las filas de Colima tal como vienen, en formato largo (una fila por día).
"""

from datetime import date

import pandas as pd
from bs4 import BeautifulSoup

from extractores.base import ExtractorEtico, logger
from extractores.bronce import guardar_bronce
from extractores.config import cargar_config
from extractores.sniim import PARSER_HTML, normalizar, reparar_mojibake

CAMPOS = ["fecha", "dia_sniim", "estado", "ciudad", "canal", "precio"]
MESES = {
    "ene": 1,
    "feb": 2,
    "mar": 3,
    "abr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "ago": 8,
    "sep": 9,
    "oct": 10,
    "nov": 11,
    "dic": 12,
}
CANALES = {"1": "tortillerias", "2": "autoservicios"}


def fecha_de(dia_sniim: str, anio: int) -> str:
    """'4-Nov' -> '2026-11-04'. Regresa '' si el encabezado no tiene ese formato."""
    try:
        dia, mes = dia_sniim.strip().split("-")
        return date(anio, MESES[normalizar(mes)[:3]], int(dia)).isoformat()
    except (ValueError, KeyError):
        return ""


def parsear_mes(html: str, anio: int, ciudad: str, canal: str = "1") -> pd.DataFrame:
    """Filas de la ciudad pedida en formato largo. Una celda vacía (día sin levantamiento) no genera fila."""
    soup = BeautifulSoup(reparar_mojibake(html), PARSER_HTML)
    tabla = soup.select_one("table#Datos")
    if tabla is None:
        return pd.DataFrame(columns=CAMPOS)
    dias, filas, estado = [], [], ""
    for tr in tabla.find_all("tr"):
        celdas = [td.get_text(" ", strip=True).replace("\xa0", " ").strip() for td in tr.find_all("td")]
        if len(celdas) > 2 and normalizar(celdas[0]) == "estado" and normalizar(celdas[1]) == "ciudad":
            dias = celdas[2:]
            continue
        if not dias or len(celdas) != len(dias) + 2:
            continue
        estado = celdas[0] or estado  # el estado solo viene en la primera ciudad
        if normalizar(celdas[1]) != normalizar(ciudad):
            continue
        for dia, precio in zip(dias, celdas[2:], strict=True):
            if precio:
                filas.append(
                    {
                        "fecha": fecha_de(dia, anio),
                        "dia_sniim": dia,
                        "estado": estado,
                        "ciudad": celdas[1],
                        "canal": CANALES.get(canal, canal),
                        "precio": precio,
                    }
                )
    return pd.DataFrame(filas, columns=CAMPOS)


def meses_entre(desde: date, hasta: date) -> list[tuple[int, int]]:
    meses, a, m = [], desde.year, desde.month
    while (a, m) <= (hasta.year, hasta.month):
        meses.append((a, m))
        a, m = (a + 1, 1) if m == 12 else (a, m + 1)
    return meses


def ejecutar(desde: date, hasta: date, nombre: str, ext: ExtractorEtico | None = None) -> int:
    """Pide cada mes del rango y guarda en bronce las filas de Colima. Regresa cuántas filas guardó."""
    cfg = cargar_config()["sniim_tortilla"]
    ext = ext or ExtractorEtico()
    partes = []
    for anio, mes in meses_entre(desde, hasta):
        params = {
            "Cons": "D",
            "prod": cfg["canal"],
            "dqMesMes": mes,
            "dqAnioMes": anio,
            "preEdo": "Cd",
            "Formato": "Nor",
            "submit": "Ver Resultados",
        }
        resp = ext.get(cfg["url"], params=params)
        html = resp.content.decode("windows-1252", errors="replace")
        df = parsear_mes(html, anio, cfg["ciudad"], cfg["canal"])
        logger.info(f"SNIIM tortilla {anio}-{mes:02d}: {len(df)} días de {cfg['ciudad']}")
        partes.append(df)
    datos = pd.concat(partes, ignore_index=True) if partes else pd.DataFrame(columns=CAMPOS)
    if datos.empty:
        return 0
    guardar_bronce(
        datos,
        "sniim_tortilla",
        nombre,
        {
            "url": cfg["url"],
            "ciudad": cfg["ciudad"],
            "canal": CANALES.get(cfg["canal"], cfg["canal"]),
            "desde": desde.isoformat(),
            "hasta": hasta.isoformat(),
            "unidad": "pesos por kilogramo",
        },
    )
    return len(datos)
