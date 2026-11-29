"""E3 · Perfiles de competencia: matriz multivariada por celda de 1 km, PCA y MANOVA.

Unidad de análisis: celda de 1 km × 1 km (UTM 13N) con al menos `MIN_NEGOCIOS` negocios de preparación de
alimentos. Se usan celdas y no municipios porque 10 municipios son muy pocas observaciones para estimar una
matriz de covarianzas de 7 variables; las celdas se agrupan en los 5 grupos de municipios definidos en E0.

Variables (las de E0 más la capa geoespacial de E2):
  log_negocios        ln(negocios 722 en la celda)                       tamaño del mercado
  pct_micro           % de negocios con 0 a 5 personas                    informalidad / escala
  log_dist_competidor ln(distancia media al competidor más cercano, m)    aislamiento
  diversidad_giros    entropía de Shannon de los 14 tipos de negocio      variedad de oferta
  log_afluencia       ln(1 + escuelas y centros de salud en la celda)     demanda cautiva
  pct_semifijos       % de negocios semifijos                             comercio de calle
  pct_taquerias       % de negocios que son taquerías                     especialización taquera

Salidas (oro):
  perfiles_celdas.csv   matriz + componentes PC1 y PC2 + perfil, con linaje
  perfiles_pca.json     autovalores, varianza explicada, cargas y nombres de los componentes
"""

from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy import stats
from scipy.spatial import cKDTree

from extractores.config import DATA, cargar_config
from pipeline.geo import CAJA_CONTINENTAL
from pipeline.linaje import origenes_por_grupo, unir_origenes

MIN_NEGOCIOS = 5
VARIABLES = [
    "log_negocios",
    "pct_micro",
    "log_dist_competidor",
    "diversidad_giros",
    "log_afluencia",
    "pct_semifijos",
    "pct_taquerias",
]
GRUPOS = {"06002": "Colima", "06010": "Villa de Álvarez", "06007": "Manzanillo", "06009": "Tecomán"}
RESTO = "Resto del estado"


def grupo_municipio(clave: str) -> str:
    return GRUPOS.get(str(clave), RESTO)


def _shannon(serie: pd.Series) -> float:
    p = serie.value_counts(normalize=True).to_numpy()
    return float(-(p * np.log(p)).sum())


def construir_matriz(datos: Path = DATA) -> pd.DataFrame:
    cfg = cargar_config()["geo"]
    crs_m, celda = cfg["crs_metrico"], cfg["celda_m"]
    neg = pd.read_csv(datos / "plata" / "denue_negocios.csv", dtype={"municipio_clave": str})
    afl = pd.read_csv(datos / "plata" / "denue_afluencia.csv", dtype={"municipio_clave": str})
    marco = gpd.read_file(datos / "plata" / "marco_municipios.geojson").to_crs(crs_m)
    marco["geometry"] = marco.geometry.intersection(gpd.GeoSeries([CAJA_CONTINENTAL], crs=4326).to_crs(crs_m).iloc[0])

    g = gpd.GeoDataFrame(neg, geometry=gpd.points_from_xy(neg["longitud"], neg["latitud"]), crs=4326).to_crs(crs_m)
    xy = np.c_[g.geometry.x, g.geometry.y]
    # Distancia de cada negocio a su competidor más cercano (k=2: el primero es él mismo).
    dist, _ = cKDTree(xy).query(xy, k=2)
    g["dist_competidor"] = dist[:, 1]
    g["celda"] = [f"{a}_{b}" for a, b in np.floor(xy / celda).astype(int)]
    g["micro_0a5"] = g["estrato"].eq("0 a 5 personas")

    a = gpd.GeoDataFrame(afl, geometry=gpd.points_from_xy(afl["longitud"], afl["latitud"]), crs=4326).to_crs(crs_m)
    a["celda"] = [f"{x}_{y}" for x, y in np.floor(np.c_[a.geometry.x, a.geometry.y] / celda).astype(int)]
    afluencia = a.groupby("celda").size()

    # Optimización E3: porcentajes como medias de columnas booleanas (funciones nativas, sin lambdas por grupo)
    # y diversidad de Shannon con una tabla cruzada en lugar de value_counts por celda.
    g["_semifijo"] = g["establecimiento"].eq("Semifijo")
    g["_taqueria"] = g["tipo_negocio"].eq("taqueria")
    por_celda = g.groupby("celda")
    m = por_celda.agg(
        negocios=("clee", "size"),
        pct_micro=("micro_0a5", "mean"),
        dist_competidor_m=("dist_competidor", "mean"),
        pct_semifijos=("_semifijo", "mean"),
        pct_taquerias=("_taqueria", "mean"),
        capturado_utc=("capturado_utc", "max"),
    )
    for c in ("pct_micro", "pct_semifijos", "pct_taquerias"):
        m[c] = 100 * m[c]
    proporciones = pd.crosstab(g["celda"], g["tipo_negocio"], normalize="index").to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        entropia = -np.nansum(np.where(proporciones > 0, proporciones * np.log(proporciones), 0.0), axis=1)
    m["diversidad_giros"] = pd.Series(entropia, index=pd.crosstab(g["celda"], g["tipo_negocio"]).index).reindex(m.index)
    m["archivos_denue"] = origenes_por_grupo(g, "celda").reindex(m.index)
    m = m[m["negocios"] >= MIN_NEGOCIOS].copy()
    m["afluencia"] = afluencia.reindex(m.index).fillna(0).astype(int)
    m["log_negocios"] = np.log(m["negocios"])
    m["log_dist_competidor"] = np.log(m["dist_competidor_m"])
    m["log_afluencia"] = np.log1p(m["afluencia"])

    # Centro de la celda y municipio donde cae (Marco Geoestadístico).
    ij = np.array([[int(v) for v in c.split("_")] for c in m.index])
    centros = gpd.GeoDataFrame(
        index=m.index, geometry=gpd.points_from_xy((ij[:, 0] + 0.5) * celda, (ij[:, 1] + 0.5) * celda), crs=crs_m
    )
    clave = _columna_clave(marco)
    unido = gpd.sjoin(centros, marco[[clave, "geometry"]], how="left", predicate="within")
    unido = unido[~unido.index.duplicated()]
    m["municipio_clave"] = unido[clave].astype(str).str[-5:].reindex(m.index)
    # El centro de una celda costera puede caer en el mar: se asigna el municipio de la mayoría de sus negocios.
    mayoria = g.groupby("celda")["municipio_clave"].agg(lambda s: s.mode().iloc[0])
    m["municipio_clave"] = m["municipio_clave"].where(m["municipio_clave"].str.match(r"^06\d{3}$", na=False), mayoria)
    m["grupo"] = m["municipio_clave"].map(grupo_municipio)
    wgs = centros.to_crs(4326)
    m["latitud"], m["longitud"] = wgs.geometry.y.round(5), wgs.geometry.x.round(5)
    marco_archivo = str(marco["archivo_origen"].iloc[0]) if "archivo_origen" in marco else ""
    afl_archivo = unir_origenes(afl["archivo_origen"])
    m["archivos_bronce"] = m["archivos_denue"] + ";" + afl_archivo + (";" + marco_archivo if marco_archivo else "")
    m["fuente"] = "INEGI, DENUE y Marco Geoestadístico"
    return m.drop(columns=["archivos_denue"]).reset_index()


def _columna_clave(marco: gpd.GeoDataFrame) -> str:
    for c in ("cvegeo", "CVEGEO", "cve_mun", "municipio_clave"):
        if c in marco.columns:
            return c
    raise KeyError("El Marco no trae clave de municipio")


# ------------------------------------------------------------------ estadística multivariada


def mardia(X: np.ndarray) -> dict:
    """Prueba de Mardia de asimetría y curtosis multivariadas."""
    n, p = X.shape
    Xc = X - X.mean(axis=0)
    S = Xc.T @ Xc / n
    D = Xc @ np.linalg.inv(S) @ Xc.T
    b1 = (D**3).sum() / n**2
    b2 = (np.diag(D) ** 2).mean()
    asim = n * b1 / 6
    gl = p * (p + 1) * (p + 2) / 6
    curt = (b2 - p * (p + 2)) / np.sqrt(8 * p * (p + 2) / n)
    return {
        "asimetria_b1": float(b1),
        "asimetria_chi2": float(asim),
        "asimetria_gl": float(gl),
        "asimetria_p": float(stats.chi2.sf(asim, gl)),
        "curtosis_b2": float(b2),
        "curtosis_esperada": float(p * (p + 2)),
        "curtosis_z": float(curt),
        "curtosis_p": float(2 * stats.norm.sf(abs(curt))),
    }


def henze_zirkler(X: np.ndarray) -> dict:
    """Prueba de Henze-Zirkler (estadístico HZ con aproximación lognormal)."""
    n, p = X.shape
    Xc = X - X.mean(axis=0)
    S = np.cov(X, rowvar=False, bias=True)
    Si = np.linalg.pinv(S)
    Dj = np.einsum("ij,jk,ik->i", Xc, Si, Xc)
    Y = Xc @ Si @ Xc.T
    Djk = -2 * Y + np.add.outer(np.diag(Y), np.diag(Y))
    b = (1 / np.sqrt(2)) * ((n * (2 * p + 1)) / 4) ** (1 / (p + 4))
    hz = n * (
        (1 / n**2) * np.exp(-(b**2) / 2 * Djk).sum()
        - 2 * (1 + b**2) ** (-p / 2) * (1 / n) * np.exp(-(b**2) / (2 * (1 + b**2)) * Dj).sum()
        + (1 + 2 * b**2) ** (-p / 2)
    )
    wb = (1 + b**2) * (1 + 3 * b**2)
    a = 1 + 2 * b**2
    mu = 1 - a ** (-p / 2) * (1 + p * b**2 / a + p * (p + 2) * b**4 / (2 * a**2))
    si2 = (
        2 * (1 + 4 * b**2) ** (-p / 2)
        + 2 * a**-p * (1 + 2 * p * b**4 / a**2 + 3 * p * (p + 2) * b**8 / (4 * a**4))
        - 4 * wb ** (-p / 2) * (1 + 3 * p * b**4 / (2 * wb) + p * (p + 2) * b**8 / (2 * wb**2))
    )
    pmu = np.log(np.sqrt(mu**4 / (si2 + mu**2)))
    psi = np.sqrt(np.log((si2 + mu**2) / mu**2))
    return {"HZ": float(hz), "p": float(stats.lognorm.sf(hz, psi, scale=np.exp(pmu)))}


def mahalanobis2(X: np.ndarray) -> np.ndarray:
    Xc = X - X.mean(axis=0)
    return np.einsum("ij,jk,ik->i", Xc, np.linalg.inv(np.cov(X, rowvar=False)), Xc)


def pca(X: np.ndarray) -> dict:
    """PCA sobre la matriz de correlaciones (variables estandarizadas)."""
    Z = (X - X.mean(axis=0)) / X.std(axis=0, ddof=1)
    R = np.corrcoef(Z, rowvar=False)
    valores, vectores = np.linalg.eigh(R)
    orden = np.argsort(valores)[::-1]
    valores, vectores = valores[orden], vectores[:, orden]
    # Signo fijo: la carga de mayor valor absoluto de cada componente es positiva (resultado reproducible).
    signos = np.sign(vectores[np.abs(vectores).argmax(axis=0), range(vectores.shape[1])])
    vectores = vectores * signos
    return {
        "autovalores": valores,
        "vectores": vectores,
        "varianza": valores / valores.sum(),
        "cargas": vectores * np.sqrt(valores),  # correlación variable-componente
        "puntajes": Z @ vectores,
        "Z": Z,
    }


def construir_perfiles(datos: Path = DATA) -> dict:
    m = construir_matriz(datos)
    X = m[VARIABLES].to_numpy(float)
    r = pca(X)
    m["pc1"], m["pc2"] = r["puntajes"][:, 0].round(4), r["puntajes"][:, 1].round(4)
    nombres = nombrar_componentes(r["cargas"])
    m["perfil"] = perfil(m["pc1"], m["pc2"], nombres)
    oro = datos / "oro"
    cols = ["celda", "grupo", "municipio_clave", "latitud", "longitud", "negocios", "afluencia", "dist_competidor_m"]
    m[cols + VARIABLES + ["pc1", "pc2", "perfil", "fuente", "archivos_bronce", "capturado_utc"]].to_csv(
        oro / "perfiles_celdas.csv", index=False
    )
    resumen = {
        "unidad": "celda de 1 km con al menos %d negocios" % MIN_NEGOCIOS,
        "n": int(len(m)),
        "variables": VARIABLES,
        "autovalores": [round(float(v), 4) for v in r["autovalores"]],
        "varianza_explicada": [round(float(v), 4) for v in r["varianza"]],
        "cargas": {v: [round(float(c), 4) for c in r["cargas"][i]] for i, v in enumerate(VARIABLES)},
        "nombres": nombres,
    }
    (oro / "perfiles_pca.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"perfiles_celdas": int(len(m))}


def nombrar_componentes(cargas: np.ndarray) -> dict:
    """Nombre de negocio de PC1 y PC2 según las variables que más cargan (se documenta en el cuaderno)."""
    nombres = {}
    for k in (0, 1):
        c = pd.Series(cargas[:, k], index=VARIABLES)
        top = c.abs().sort_values(ascending=False).index[:3]
        nombres[f"pc{k + 1}"] = {
            "variables_principales": {v: round(float(c[v]), 3) for v in top},
            "nombre": ETIQUETAS.get(k, f"Componente {k + 1}"),
        }
    return nombres


# Nombres de negocio, decididos con las cargas reales (laboratorio/E3_multivariado.ipynb, §4):
#   PC1 carga alto en número de negocios, afluencia y diversidad de giros, y negativo en semifijos.
#   PC2 carga alto en micronegocios, peso de las taquerías y distancia al competidor.
ETIQUETAS = {0: "Centralidad comercial", 1: "Antojo de barrio"}


def perfil(pc1: pd.Series, pc2: pd.Series, nombres: dict) -> pd.Series:
    alto1, alto2 = pc1 >= 0, pc2 >= 0
    n1, n2 = nombres["pc1"]["nombre"], nombres["pc2"]["nombre"]
    return np.select(
        [alto1 & alto2, alto1 & ~alto2, ~alto1 & alto2],
        [f"{n1} alto · {n2} alto", f"{n1} alto · {n2} bajo", f"{n1} bajo · {n2} alto"],
        default=f"{n1} bajo · {n2} bajo",
    )


# ------------------------------------------------------------------ supuestos y pruebas de grupos


def box_m(X: np.ndarray, grupos: np.ndarray) -> dict:
    """Prueba M de Box de igualdad de matrices de covarianza (aproximación chi-cuadrada)."""
    etiquetas = np.unique(grupos)
    n, p = X.shape
    k = len(etiquetas)
    covs, ns = [], []
    for g in etiquetas:
        Xg = X[grupos == g]
        covs.append(np.cov(Xg, rowvar=False))
        ns.append(len(Xg))
    ns = np.array(ns)
    Sp = sum((ni - 1) * C for ni, C in zip(ns, covs, strict=True)) / (n - k)
    M = (n - k) * np.linalg.slogdet(Sp)[1] - sum((ni - 1) * np.linalg.slogdet(C)[1] for ni, C in zip(ns, covs, strict=True))
    c = (sum(1 / (ns - 1)) - 1 / (n - k)) * (2 * p**2 + 3 * p - 1) / (6 * (p + 1) * (k - 1))
    gl = p * (p + 1) * (k - 1) / 2
    chi = M * (1 - c)
    return {"M": float(M), "chi2": float(chi), "gl": float(gl), "p": float(stats.chi2.sf(chi, gl))}


def pillai(X: np.ndarray, grupos: np.ndarray) -> float:
    medias = X.mean(axis=0)
    H = np.zeros((X.shape[1], X.shape[1]))
    E = np.zeros_like(H)
    for g in np.unique(grupos):
        Xg = X[grupos == g]
        d = (Xg.mean(axis=0) - medias)[:, None]
        H += len(Xg) * d @ d.T
        Xc = Xg - Xg.mean(axis=0)
        E += Xc.T @ Xc
    return float(np.trace(H @ np.linalg.inv(H + E)))


def manova_permutacion(X: np.ndarray, grupos: np.ndarray, repeticiones: int = 4999, semilla: int = 2026) -> dict:
    """MANOVA por permutaciones sobre la traza de Pillai: no supone normalidad multivariada."""
    rng = np.random.default_rng(semilla)
    observado = pillai(X, grupos)
    mayores = sum(pillai(X, rng.permutation(grupos)) >= observado for _ in range(repeticiones))
    return {"pillai": observado, "p": (mayores + 1) / (repeticiones + 1), "repeticiones": repeticiones}
