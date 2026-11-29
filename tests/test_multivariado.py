"""Pruebas del análisis multivariado de E3 con datos simulados de distribución conocida."""

import numpy as np
import pandas as pd
from statsmodels.multivariate.manova import MANOVA

from pipeline import multivariado as mv

RNG = np.random.default_rng(7)


def test_normal_multivariada_no_se_rechaza():
    X = RNG.multivariate_normal(np.zeros(4), np.eye(4) + 0.3, size=300)
    assert mv.mardia(X)["asimetria_p"] > 0.01
    assert mv.henze_zirkler(X)["p"] > 0.01


def test_datos_sesgados_se_rechazan():
    X = RNG.exponential(size=(300, 4)) ** 2
    assert mv.mardia(X)["asimetria_p"] < 0.001
    assert mv.henze_zirkler(X)["p"] < 0.001


def test_mahalanobis_promedia_p():
    X = RNG.multivariate_normal(np.zeros(5), np.eye(5), size=2000)
    assert abs(mv.mahalanobis2(X).mean() - 5) < 0.3  # E[d²] = p bajo normalidad


def test_pca_estandarizado_ortogonal_y_completo():
    X = RNG.normal(size=(200, 5)) * [1, 10, 100, 1000, 0.1]  # escalas muy distintas
    r = mv.pca(X)
    assert np.isclose(r["varianza"].sum(), 1)
    assert np.isclose(r["autovalores"].sum(), 5)  # traza de la matriz de correlaciones
    assert np.allclose(r["vectores"].T @ r["vectores"], np.eye(5))
    assert np.allclose(np.corrcoef(r["puntajes"], rowvar=False), np.eye(5), atol=1e-8)


def test_pillai_coincide_con_statsmodels():
    g = np.repeat(["a", "b", "c"], 40)
    X = RNG.normal(size=(120, 3)) + (g == "b")[:, None] * 0.8
    df = pd.DataFrame(X, columns=["x1", "x2", "x3"]).assign(g=g)
    sm = MANOVA.from_formula("x1 + x2 + x3 ~ g", data=df).mv_test().results["g"]["stat"]
    assert np.isclose(mv.pillai(X, g), sm.loc["Pillai's trace", "Value"])


def test_permutacion_detecta_diferencia_y_respeta_igualdad():
    g = np.repeat(["a", "b"], 50)
    igual = RNG.normal(size=(100, 3))
    distinto = igual + (g == "b")[:, None] * 1.0
    assert mv.manova_permutacion(distinto, g, 499)["p"] < 0.01
    assert mv.manova_permutacion(igual, g, 499)["p"] > 0.01


def test_box_m_detecta_covarianzas_distintas():
    g = np.repeat(["a", "b"], 150)
    X = RNG.normal(size=(300, 3)) * np.where((g == "b")[:, None], 3.0, 1.0)
    assert mv.box_m(X, g)["p"] < 0.001


def test_grupos_de_e0():
    assert mv.grupo_municipio("06002") == "Colima"
    assert mv.grupo_municipio("06010") == "Villa de Álvarez"
    assert mv.grupo_municipio("06001") == mv.RESTO
