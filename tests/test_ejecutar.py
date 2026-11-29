"""Pruebas del punto de entrada pipeline/ejecutar.py (recomendación 3 de la auditoría cruzada).

Los pasos pesados se sustituyen por funciones de prueba: aquí se verifica la orquestación (orden, corrida
incremental, huella y verificación del umbral), no el cálculo de cada capa, que ya tiene sus propias pruebas.
"""

import pandas as pd

from pipeline import ejecutar, geo, linaje, multivariado, oro, plata, pronostico


def _reporte(validez):
    return {
        "registros_bronce": 10,
        "duplicados_exactos_resueltos": 0,
        "validos_plata": 10,
        "cuarentena": 0,
        "tasa_validez": validez,
        "motivos": {},
    }


def _sustituir_pasos(monkeypatch, tmp_path, validez=1.0):
    llamados = []

    def paso(nombre, valor):
        def f(*args, **kwargs):
            llamados.append(nombre)
            return valor

        return f

    monkeypatch.setattr(ejecutar, "HUELLA", tmp_path / "huella_entrada.json")
    monkeypatch.setattr(ejecutar, "huella_entrada", lambda: "abc")
    monkeypatch.setattr(plata, "construir_plata", paso("plata", {"sniim": _reporte(validez)}))
    monkeypatch.setattr(oro, "construir_oro", paso("oro", {"dim_insumo": 8}))
    monkeypatch.setattr(geo, "construir_geo", paso("geo", {"geo_zonas": 1}))
    monkeypatch.setattr(multivariado, "construir_perfiles", paso("perfiles", {"perfiles_celdas": 1}))
    modelos = pd.DataFrame([{"modelo": "ARIMA", "rmse": 1.0, "mape": 1.0, "elegido": True}])
    monkeypatch.setattr(pronostico, "construir_pronostico", paso("pronostico", modelos))
    lin = {
        "filas_trazables": 1,
        "filas_oro_con_linaje": 1,
        "pct_trazable": 100.0,
        "archivos_integros": 1,
        "archivos_bronce": 1,
        "tablas_sin_linaje": [],
    }
    monkeypatch.setattr(linaje, "escribir_linaje", paso("linaje", lin))
    monkeypatch.setattr(oro, "actualizar_diccionario", paso("diccionario", None))
    return llamados


def test_corrida_completa_en_orden_y_guarda_huella(monkeypatch, tmp_path):
    llamados = _sustituir_pasos(monkeypatch, tmp_path)
    assert ejecutar.main(verificar=True, forzar=True) == 0
    assert llamados == ["plata", "oro", "geo", "perfiles", "pronostico", "linaje", "diccionario"]
    assert "abc" in (tmp_path / "huella_entrada.json").read_text(encoding="utf-8")


def test_sin_cambios_no_reconstruye(monkeypatch, tmp_path):
    llamados = _sustituir_pasos(monkeypatch, tmp_path)
    monkeypatch.setattr(ejecutar, "sin_cambios", lambda huella: True)
    assert ejecutar.main() == 0
    assert llamados == []


def test_forzar_reconstruye_aunque_no_haya_cambios(monkeypatch, tmp_path):
    llamados = _sustituir_pasos(monkeypatch, tmp_path)
    monkeypatch.setattr(ejecutar, "sin_cambios", lambda huella: True)
    assert ejecutar.main(forzar=True) == 0
    assert "plata" in llamados


def test_verificar_falla_si_la_validez_baja_del_umbral(monkeypatch, tmp_path):
    _sustituir_pasos(monkeypatch, tmp_path, validez=0.90)
    assert ejecutar.main(verificar=True, forzar=True) == 1
    assert ejecutar.main(verificar=False, forzar=True) == 0


def test_si_falla_el_pronostico_el_pipeline_termina(monkeypatch, tmp_path):
    llamados = _sustituir_pasos(monkeypatch, tmp_path)

    def falla():
        raise RuntimeError("sin datos suficientes")

    monkeypatch.setattr(pronostico, "construir_pronostico", falla)
    assert ejecutar.main(forzar=True) == 0
    assert "linaje" in llamados
