"""Pruebas de las optimizaciones de E3: deduplicación de bronce, extractor robusto y pipeline incremental."""

from pathlib import Path

import pandas as pd
import pytest

from extractores import bronce, sniim
from pipeline import ejecutar

FIXTURES = Path(__file__).parent / "fixtures"
RESULTADOS = (FIXTURES / "sniim_resultados_real.html").read_text(encoding="utf-8")


def test_captura_identica_no_escribe_bronce(tmp_path, monkeypatch):
    monkeypatch.setattr(bronce, "BRONCE", tmp_path)
    horas = iter(pd.date_range("2026-11-27 10:00", periods=5, freq="h", tz="UTC").to_pydatetime())
    monkeypatch.setattr(bronce, "ahora_utc", lambda: next(horas))
    df = pd.DataFrame({"fecha": ["02/10/2020"], "precio_frec": [70.0]})
    primero = bronce.guardar_bronce(df, "sniim", "sniim_diario", {})
    n_omitidos = len(bronce.OMITIDOS)
    segundo = bronce.guardar_bronce(df, "sniim", "sniim_diario", {})
    assert segundo == primero and len(bronce.OMITIDOS) == n_omitidos + 1
    assert len(list(tmp_path.rglob("*.csv"))) == 1
    tercero = bronce.guardar_bronce(df.assign(precio_frec=[71.0]), "sniim", "sniim_diario", {})
    assert tercero != primero and len(list(tmp_path.rglob("*.csv"))) == 2


def test_mojibake_se_repara():
    danada = RESULTADOS.encode("utf-8").decode("latin-1")
    pd.testing.assert_frame_equal(sniim.parsear_resultados(danada), sniim.parsear_resultados(RESULTADOS))


def test_tabla_con_otro_id_se_encuentra_por_encabezados():
    cambiada = RESULTADOS.replace('id="tblResultados"', 'id="tblResultadosV2"')
    pd.testing.assert_frame_equal(sniim.parsear_resultados(cambiada), sniim.parsear_resultados(RESULTADOS))


def test_pagina_cortada_se_detecta_en_vez_de_guardarse_incompleta():
    corte = RESULTADOS.lower().rfind("</table>")
    with pytest.raises(sniim.PaginaIncompleta):
        sniim.parsear_resultados(RESULTADOS[:corte])


def test_huella_cambia_con_bronce_y_no_sin_cambios(tmp_path):
    carpeta = tmp_path / "bronce" / "sniim" / "fecha=2026-11-27"
    carpeta.mkdir(parents=True)
    (carpeta / "a.meta.json").write_text('{"sha256": "uno"}', encoding="utf-8")
    h1 = ejecutar.huella_entrada(tmp_path, tmp_path)
    assert ejecutar.huella_entrada(tmp_path, tmp_path) == h1
    (carpeta / "b.meta.json").write_text('{"sha256": "dos"}', encoding="utf-8")
    assert ejecutar.huella_entrada(tmp_path, tmp_path) != h1


def test_huella_ignora_finales_de_linea_windows(tmp_path):
    (tmp_path / "pipeline").mkdir()
    codigo = tmp_path / "pipeline" / "x.py"
    codigo.write_bytes(b"a = 1\n")
    h_unix = ejecutar.huella_entrada(tmp_path, tmp_path)
    codigo.write_bytes(b"a = 1\r\n")
    assert ejecutar.huella_entrada(tmp_path, tmp_path) == h_unix
