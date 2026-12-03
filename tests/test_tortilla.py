"""E4: precio de la tortilla en Colima (SNIIM) de bronce a oro."""

from datetime import date
from pathlib import Path

import pandas as pd

from extractores import bronce, sniim_tortilla
from pipeline import plata
from pipeline.oro import precio_tortilla_mensual

FIXTURE = Path(__file__).parent / "fixtures" / "sniim_tortilla_real.html"


def html():
    # Extracto de la página real del 2-dic-2026 (noviembre 2026, tortillerías por ciudad), en Windows-1252.
    return FIXTURE.read_bytes().decode("windows-1252")


def test_lee_solo_colima_en_formato_largo():
    df = sniim_tortilla.parsear_mes(html(), 2026, "Colima")
    assert list(df.columns) == sniim_tortilla.CAMPOS
    assert len(df) == 11  # 13 días en el encabezado, 2 sin levantamiento en Colima
    assert set(df["ciudad"]) == {"Colima"} and set(df["canal"]) == {"tortillerias"}
    assert df["fecha"].iloc[0] == "2026-11-04" and df["precio"].iloc[0] == "30.00"
    assert "2026-11-17" not in set(df["fecha"])  # celda vacía: no se inventa el precio


def test_estado_vacio_hereda_el_de_la_fila_anterior():
    df = sniim_tortilla.parsear_mes(html(), 2026, "Saltillo")
    assert set(df["estado"]) == {"Coahuila"}


def test_no_toma_el_promedio_nacional_ni_las_notas():
    df = sniim_tortilla.parsear_mes(html(), 2026, "Precio PPP 2/")
    assert df.empty


def test_pagina_sin_tabla_regresa_vacio():
    assert sniim_tortilla.parsear_mes("<html><body>Sin datos</body></html>", 2026, "Colima").empty


def test_fechas_del_encabezado():
    assert sniim_tortilla.fecha_de("4-Nov", 2026) == "2026-11-04"
    assert sniim_tortilla.fecha_de("31-Dic", 2025) == "2025-12-31"
    assert sniim_tortilla.fecha_de("Total", 2026) == ""


def test_meses_entre_cruza_el_anio():
    assert sniim_tortilla.meses_entre(date(2025, 11, 20), date(2026, 2, 1)) == [(2025, 11), (2025, 12), (2026, 1), (2026, 2)]


class _Resp:
    def __init__(self, contenido: bytes):
        self.content = contenido


class _ExtractorFalso:
    def __init__(self):
        self.pedidos = []

    def get(self, url, params=None):
        self.pedidos.append(params)
        return _Resp(FIXTURE.read_bytes())


def test_ejecutar_pide_un_mes_por_peticion_y_guarda_bronce(monkeypatch, tmp_path):
    monkeypatch.setattr(bronce, "BRONCE", tmp_path)
    ext = _ExtractorFalso()
    n = sniim_tortilla.ejecutar(date(2026, 10, 28), date(2026, 11, 2), "sniim_tortilla_prueba", ext)
    assert [p["dqMesMes"] for p in ext.pedidos] == [10, 11]
    assert all(p["prod"] == "1" and p["preEdo"] == "Cd" for p in ext.pedidos)
    assert n == 22
    guardados = list((tmp_path / "sniim_tortilla").glob("fecha=*/sniim_tortilla_prueba_*.csv"))
    assert len(guardados) == 1 and guardados[0].with_suffix(".meta.json").exists()


def _bronce(tmp_path, filas, nombre):
    carpeta = tmp_path / "sniim_tortilla" / "fecha=2026-12-02"
    carpeta.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(filas, columns=sniim_tortilla.CAMPOS).to_csv(carpeta / nombre, index=False)


def _fila(fecha, precio):
    return [fecha, "x", "Colima", "Colima", "tortillerias", precio]


def test_puerta_de_calidad_de_la_tortilla(tmp_path):
    _bronce(
        tmp_path,
        [_fila("2026-11-04", "30.00"), _fila("2026-11-06", "300.00"), _fila("2026-11-09", "ND"), _fila("2026-11-11", "30.00")],
        "sniim_tortilla_diario_20261202T163000Z.csv",
    )
    _bronce(tmp_path, [_fila("2026-11-04", "30.00")], "sniim_tortilla_diario_20261203T163000Z.csv")
    validos, cuarentena, rep = plata.plata_tortilla(tmp_path)
    assert len(validos) == 2
    assert rep["duplicados_exactos_resueltos"] == 1
    motivos = " ".join(cuarentena["motivo"])
    assert "no convertible" in motivos and "rango plausible" in motivos
    assert rep["tasa_validez"] == round(2 / 4, 4)


def test_oro_mensual_usa_la_mediana_y_conserva_linaje():
    plata_df = pd.DataFrame(
        {
            "fecha": ["2026-10-02", "2026-10-05", "2026-10-07", "2026-11-04"],
            "ciudad": "Colima",
            "canal": "tortillerias",
            "precio_kg": [28.0, 29.0, 40.0, 30.0],
            "archivo_origen": ["a.csv", "a.csv", "b.csv", "b.csv"],
            "capturado_utc": ["2026-12-02 16:30:00+00:00"] * 4,
        }
    )
    oro = precio_tortilla_mensual(plata_df)
    assert list(oro["mes"]) == ["2026-10", "2026-11"]
    assert oro.loc[0, "precio_kg"] == 29.0 and oro.loc[0, "dias_levantados"] == 3
    assert oro.loc[0, "archivos_bronce"] == "a.csv;b.csv"
