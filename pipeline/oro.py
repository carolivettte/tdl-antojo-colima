"""Capa oro: el modelo de datos integrado que usan el pronóstico y el tablero.

Integra fuentes heterogéneas resolviendo sus conflictos:
  - Fechas: el SNIIM usa dd/mm/aaaa diario; el INPC usa aaaa/mm mensual -> todo a mes "aaaa-mm".
  - Unidades: $/kg (SNIIM) e índice (INPC) -> se guardan en columnas separadas, nunca se mezclan.
  - Nombres: "Limón c/semilla # 5 - Primera" -> "limon" (catálogo en pipeline/catalogos.py).
  - Geografía: mercado del SNIIM y municipio del DENUE -> clave de municipio del INEGI (06002...).

Tablas:
  dim_insumo.csv            jerarquía insumo -> tipo -> canasta
  dim_municipio.csv         jerarquía municipio -> estado, con lo que cada fuente aporta
  precios_mensuales.csv     precio mensual por insumo (reducción diario -> mensual)
  indice_costo_taco.csv     índice de la canasta taquera (base promedio 2021 = 100)
  competencia_municipio.csv negocios por municipio y tipo (DENUE)

Linaje (E2): toda tabla lleva archivos_bronce (archivos de data/bronce de los que sale cada fila,
separados por ";") y su fecha de ingesta (capturado_utc, o ingesta_min / ingesta_max si agrega
varios archivos). El catálogo completo con SHA-256 queda en data/oro/linaje.csv (pipeline/linaje.py).
"""

from pathlib import Path

import pandas as pd

from extractores.config import DATA, RAIZ
from pipeline.catalogos import MUNICIPIOS, PRODUCTOS_SNIIM
from pipeline.linaje import origenes_por_grupo, separar_origenes, unir_origenes

ORO = DATA / "oro"
DICCIONARIO = RAIZ / "docs" / "E1" / "diccionario_oro.md"
ANIO_BASE = 2021


def dim_insumo(plata: pd.DataFrame | None = None) -> pd.DataFrame:
    filas = [{"insumo": i, "tipo": t, "canasta": c, "producto_sniim": p} for p, (i, t, c) in PRODUCTOS_SNIIM.items()]
    salida = pd.DataFrame(filas).sort_values(["canasta", "tipo", "insumo"]).reset_index(drop=True)
    if plata is not None and len(plata):
        lin = linaje_por(plata, "insumo")
        salida = salida.merge(lin, on="insumo", how="left")
    return salida


def linaje_por(df: pd.DataFrame, claves) -> pd.DataFrame:
    """archivos_bronce + rango de fechas de ingesta por grupo, a partir de las columnas de plata."""
    captura = pd.to_datetime(df["capturado_utc"], utc=True, errors="coerce")
    tmp = df.assign(_captura=captura)
    # Optimización E3: mínimo y máximo con las funciones nativas de pandas y los orígenes en una sola pasada.
    salida = tmp.groupby(claves).agg(ingesta_min=("_captura", "min"), ingesta_max=("_captura", "max"))
    salida.insert(0, "archivos_bronce", origenes_por_grupo(tmp, claves).reindex(salida.index))
    salida = salida.reset_index()
    for c in ("ingesta_min", "ingesta_max"):
        salida[c] = salida[c].dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    return salida


def precios_mensuales(plata: pd.DataFrame) -> pd.DataFrame:
    """Agrega de diario a mensual con la mediana (robusta a atípicos) y rellena meses sin publicación.

    Los meses faltantes se rellenan por interpolación lineal en el tiempo y quedan marcados
    (imputado=True). No se rellena antes del primer ni después del último dato observado.
    """
    df = plata.copy()
    df["fecha"] = pd.to_datetime(df["fecha"])
    df["mes"] = df["fecha"].dt.to_period("M")
    df["atipico"] = df["atipico"].astype(str).str.lower().eq("true")
    agg = (
        df.groupby(["insumo", "mes"])
        .agg(
            precio_mediana=("precio_frec", "median"),
            precio_promedio=("precio_frec", "mean"),
            precio_min=("precio_min", "min"),
            precio_max=("precio_max", "max"),
            n_registros=("precio_frec", "size"),
            n_atipicos=("atipico", "sum"),
        )
        .reset_index()
    )
    con_linaje = {"archivo_origen", "capturado_utc"} <= set(df.columns)
    if con_linaje:
        agg = agg.merge(linaje_por(df, ["insumo", "mes"]), on=["insumo", "mes"], how="left")
    partes = []
    for insumo, g in agg.groupby("insumo"):
        meses = pd.period_range(g["mes"].min(), g["mes"].max(), freq="M")
        g = g.set_index("mes").reindex(meses)
        g.index.name = "mes"
        g["insumo"] = insumo
        g["imputado"] = g["precio_mediana"].isna()
        g["n_registros"] = g["n_registros"].fillna(0).astype(int)
        g["n_atipicos"] = g["n_atipicos"].fillna(0).astype(int)
        serie = g["precio_mediana"].copy()
        serie.index = serie.index.to_timestamp()
        g["precio_mediana"] = serie.interpolate(method="time").values
        g["metodo"] = g["imputado"].map({True: "interpolacion_lineal", False: "observado"})
        # Un mes imputado sale de los meses observados vecinos: su linaje es la unión de ambos.
        for c, como in (("archivos_bronce", None), ("ingesta_min", "min"), ("ingesta_max", "max")) if con_linaje else ():
            antes, despues = g[c].ffill(), g[c].bfill()
            if como is None:
                g[c] = [unir_origenes(separar_origenes(a) + separar_origenes(b)) for a, b in zip(antes, despues, strict=True)]
            else:
                g[c] = pd.concat([antes, despues], axis=1).agg(como, axis=1)
        partes.append(g.reset_index())
    salida = pd.concat(partes, ignore_index=True)
    salida = salida.merge(dim_insumo()[["insumo", "tipo", "canasta"]], on="insumo", how="left")
    salida["mes"] = salida["mes"].astype(str)
    cols = [
        "mes",
        "insumo",
        "tipo",
        "canasta",
        "precio_mediana",
        "precio_promedio",
        "precio_min",
        "precio_max",
        "n_registros",
        "n_atipicos",
        "imputado",
        "metodo",
    ]
    if con_linaje:
        cols += ["archivos_bronce", "ingesta_min", "ingesta_max"]
    return salida[cols].sort_values(["insumo", "mes"]).round(2).reset_index(drop=True)


def precio_tortilla_mensual(plata: pd.DataFrame) -> pd.DataFrame:
    """E4: precio mensual del kilo de tortilla en tortillerías de Colima (mediana de los días levantados).

    Los meses sin levantamiento (el SNIIM suspendió la encuesta en 2020 por la contingencia sanitaria)
    no se rellenan: la calculadora usa el último mes observado y dice de qué mes es.
    """
    df = plata.copy()
    df["fecha"] = pd.to_datetime(df["fecha"])
    df["mes"] = df["fecha"].dt.to_period("M").astype(str)
    agg = (
        df.groupby("mes")
        .agg(
            precio_kg=("precio_kg", "median"),
            precio_min=("precio_kg", "min"),
            precio_max=("precio_kg", "max"),
            dias_levantados=("precio_kg", "size"),
        )
        .reset_index()
    )
    agg.insert(1, "ciudad", "Colima")
    agg.insert(2, "canal", "tortillerias")
    if {"archivo_origen", "capturado_utc"} <= set(df.columns):
        agg = agg.merge(linaje_por(df, ["mes"]), on="mes", how="left")
    return agg.sort_values("mes").round(2).reset_index(drop=True)


def indice_costo_taco(mensual: pd.DataFrame, anio_base: int = ANIO_BASE) -> pd.DataFrame:
    """Índice de Laspeyres simplificado con pesos iguales: 100 = costo promedio de la canasta en el año base.

    Solo se calcula en meses donde están los 8 insumos (observados o imputados).
    """
    tabla = mensual.pivot(index="mes", columns="insumo", values="precio_mediana")
    tabla = tabla.dropna()
    base = tabla[tabla.index.str.startswith(str(anio_base))].mean()
    relativos = tabla.div(base) * 100
    indice = relativos.mean(axis=1)
    imputados = mensual[mensual["imputado"]].groupby("mes")["insumo"].apply(lambda s: ",".join(sorted(s)))
    salida = pd.DataFrame({"mes": indice.index, "indice": indice.values})
    salida["variacion_mensual_pct"] = salida["indice"].pct_change() * 100
    salida["variacion_anual_pct"] = salida["indice"].pct_change(12) * 100
    salida["costo_canasta_kg"] = tabla.sum(axis=1).values
    salida["insumos_imputados"] = salida["mes"].map(imputados).astype(object).fillna("")
    if "archivos_bronce" in mensual.columns:
        lin = mensual.groupby("mes").agg(
            archivos_bronce=("archivos_bronce", lambda s: unir_origenes(a for v in s for a in separar_origenes(v))),
            ingesta_min=("ingesta_min", "min"),
            ingesta_max=("ingesta_max", "max"),
        )
        salida = salida.merge(lin, left_on="mes", right_index=True, how="left")
    return salida.round(2)


def competencia_municipio(denue: pd.DataFrame) -> pd.DataFrame:
    df = denue.copy()
    df["es_micro"] = df["tamano"].eq("micro")
    df["es_semifijo"] = df["establecimiento"].eq("Semifijo")
    salida = (
        df.groupby(["municipio_clave", "municipio", "tipo_negocio"])
        .agg(negocios=("clee", "size"), micro=("es_micro", "sum"), semifijos=("es_semifijo", "sum"))
        .reset_index()
    )
    salida["pct_micro"] = (salida["micro"] / salida["negocios"] * 100).round(1)
    total = salida.groupby("municipio_clave")["negocios"].transform("sum")
    salida["pct_del_municipio"] = (salida["negocios"] / total * 100).round(1)
    if "archivo_origen" in df.columns:
        salida = salida.merge(linaje_por(df, ["municipio_clave", "tipo_negocio"]), on=["municipio_clave", "tipo_negocio"])
    return salida.sort_values(["municipio_clave", "negocios"], ascending=[True, False]).reset_index(drop=True)


def dim_municipio(denue: pd.DataFrame, plata_sniim: pd.DataFrame) -> pd.DataFrame:
    negocios = denue.groupby("municipio_clave").size() if len(denue) else pd.Series(dtype=int)
    con_precios = set(plata_sniim["municipio_clave"].astype(str)) if len(plata_sniim) else set()
    filas = []
    for clave3, nombre in MUNICIPIOS.items():
        clave = "06" + clave3
        filas.append(
            {
                "municipio_clave": clave,
                "municipio": nombre,
                "estado": "Colima",
                "negocios_denue": int(negocios.get(clave, 0)),
                "mercado_sniim": clave in con_precios,
            }
        )
    salida = pd.DataFrame(filas)
    if len(denue) and "archivo_origen" in denue.columns:
        salida = salida.merge(linaje_por(denue, "municipio_clave"), on="municipio_clave", how="left")
    return salida


def inpc_mensual(carpeta_bronce: Path) -> pd.DataFrame:
    """Integra el INPC si ya hay series en bronce (se activa en cuanto se configuren en fuentes.yaml)."""
    archivos = sorted((carpeta_bronce / "inegi").glob("fecha=*/*.csv"))
    if not archivos:
        return pd.DataFrame()
    df = pd.read_csv(archivos[-1], dtype=str)
    df["mes"] = df["TIME_PERIOD"].str.replace("/", "-", regex=False).str[:7]
    df["valor"] = pd.to_numeric(df["OBS_VALUE"], errors="coerce")
    return df.pivot_table(index="mes", columns="serie", values="valor").reset_index()


DESCRIPCIONES = {
    "dim_insumo": {
        "_tabla": "Jerarquía conceptual de insumos: insumo -> tipo -> canasta.",
        "insumo": "Nombre normalizado del insumo en el observatorio.",
        "tipo": "Subcategoría: fruta, verdura o chile.",
        "canasta": "Categoría: canasta del tipo de negocio al que pertenece (taquera).",
        "producto_sniim": "Nombre original del producto en el SNIIM (resolución de nombres).",
        "archivos_bronce": "Linaje: archivos de data/bronce de los que sale la fila (separados por ;).",
        "ingesta_min": "Linaje: primera fecha de ingesta (UTC) de los registros de bronce usados.",
        "ingesta_max": "Linaje: última fecha de ingesta (UTC) de los registros de bronce usados.",
    },
    "dim_municipio": {
        "_tabla": "Jerarquía geográfica municipio -> estado con lo que aporta cada fuente.",
        "municipio_clave": "Clave INEGI de 5 dígitos (estado 06 + municipio).",
        "municipio": "Nombre oficial del municipio.",
        "estado": "Entidad federativa.",
        "negocios_denue": "Negocios de preparación de alimentos registrados en el DENUE.",
        "mercado_sniim": "True si el SNIIM reporta precios de un mercado en ese municipio.",
        "archivos_bronce": "Linaje: archivos de data/bronce de los que sale la fila (separados por ;).",
        "ingesta_min": "Linaje: primera fecha de ingesta (UTC) de los registros de bronce usados.",
        "ingesta_max": "Linaje: última fecha de ingesta (UTC) de los registros de bronce usados.",
    },
    "precio_tortilla_mensual": {
        "_tabla": "E4: precio mensual del kilo de tortilla de maíz en tortillerías de Colima (SNIIM).",
        "mes": "Mes aaaa-mm.",
        "ciudad": "Ciudad levantada por el SNIIM (Colima, capital).",
        "canal": "tortillerias (donde compra el taquero).",
        "precio_kg": "Mediana de los precios diarios del mes ($/kg).",
        "precio_min": "Precio diario más bajo del mes.",
        "precio_max": "Precio diario más alto del mes.",
        "dias_levantados": "Días con precio publicado en el mes.",
        "archivos_bronce": "Linaje: archivos de data/bronce de los que sale la fila (separados por ;).",
        "ingesta_min": "Linaje: primera fecha de ingesta.",
        "ingesta_max": "Linaje: última fecha de ingesta.",
    },
    "precios_mensuales": {
        "_tabla": "Precio mensual por insumo en los Centros de distribución de Colima (reducción de diario a mensual).",
        "mes": "Mes en formato aaaa-mm.",
        "insumo": "Insumo normalizado (ver dim_insumo).",
        "tipo": "Subcategoría del insumo.",
        "canasta": "Categoría del insumo.",
        "precio_mediana": "Mediana mensual del precio frecuente (MXN/kg); en meses imputados, interpolación lineal.",
        "precio_promedio": "Promedio mensual del precio frecuente (MXN/kg); vacío en meses imputados.",
        "precio_min": "Mínimo de los precios mínimos del mes (MXN/kg).",
        "precio_max": "Máximo de los precios máximos del mes (MXN/kg).",
        "n_registros": "Registros diarios válidos usados en el mes.",
        "n_atipicos": "Registros del mes marcados como atípicos (z robusto > 3.5).",
        "imputado": "True si el mes no tuvo publicación y se rellenó.",
        "metodo": "observado o interpolacion_lineal.",
        "archivos_bronce": "Linaje: archivos de data/bronce de los que sale la fila (separados por ;).",
        "ingesta_min": "Linaje: primera fecha de ingesta (UTC) de los registros de bronce usados.",
        "ingesta_max": "Linaje: última fecha de ingesta (UTC) de los registros de bronce usados.",
    },
    "indice_costo_taco": {
        "_tabla": "Índice de Costo del Taco: canasta de 8 insumos con pesos iguales, base promedio 2021 = 100.",
        "mes": "Mes en formato aaaa-mm.",
        "indice": "Valor del índice (100 = costo promedio de 2021).",
        "variacion_mensual_pct": "Cambio porcentual contra el mes anterior.",
        "variacion_anual_pct": "Cambio porcentual contra el mismo mes del año anterior.",
        "costo_canasta_kg": "Suma de la mediana mensual de los 8 insumos (1 kg de cada uno, MXN).",
        "insumos_imputados": "Insumos cuyo precio de ese mes fue imputado.",
        "archivos_bronce": "Linaje: archivos de data/bronce de los que sale la fila (separados por ;).",
        "ingesta_min": "Linaje: primera fecha de ingesta (UTC) de los registros de bronce usados.",
        "ingesta_max": "Linaje: última fecha de ingesta (UTC) de los registros de bronce usados.",
    },
    "competencia_municipio": {
        "_tabla": "Negocios de comida por municipio y tipo de negocio (DENUE, sin datos personales).",
        "municipio_clave": "Clave INEGI del municipio.",
        "municipio": "Nombre del municipio.",
        "tipo_negocio": "Tipo de negocio derivado de la clase SCIAN.",
        "negocios": "Número de establecimientos.",
        "micro": "Establecimientos con 0 a 10 personas.",
        "semifijos": "Establecimientos semifijos (puestos).",
        "pct_micro": "Porcentaje de micronegocios del tipo en el municipio.",
        "pct_del_municipio": "Porcentaje que representa el tipo dentro del municipio.",
        "archivos_bronce": "Linaje: archivos de data/bronce de los que sale la fila (separados por ;).",
        "ingesta_min": "Linaje: primera fecha de ingesta (UTC) de los registros de bronce usados.",
        "ingesta_max": "Linaje: última fecha de ingesta (UTC) de los registros de bronce usados.",
    },
}

LINAJE_COLS = {
    "fuente": "Fuente de origen con su organismo (atribución exigida por los términos del INEGI).",
    "archivos_bronce": "Linaje: archivos de data/bronce de los que sale la fila (separados por ;).",
    "capturado_utc": "Linaje: fecha y hora UTC de ingesta del archivo de bronce.",
}
DESCRIPCIONES.update(
    {
        "geo_municipios": {
            "_tabla": "Indicadores espaciales por municipio: límites del Marco Geoestadístico + puntos del DENUE.",
            "municipio_clave": "Clave INEGI del municipio (Marco Geoestadístico).",
            "municipio": "Nombre del municipio.",
            "area_km2": "Área continental en km², medida en UTM 13N (EPSG:32613).",
            "escuela": "Escuelas (SCIAN 611) dentro del polígono.",
            "salud": "Consultorios públicos, centros sin hospitalización y hospitales dentro del polígono.",
            "taqueria_fija": "Taquerías fijas del DENUE dentro del polígono.",
            "taqueria_semifija": "Taquerías semifijas del DENUE dentro del polígono.",
            "taquerias": "Total de taquerías registradas.",
            "afluencia": "Escuelas + salud (generadores de afluencia).",
            "taquerias_km2": "Taquerías por km².",
            "afluencia_km2": "Generadores de afluencia por km².",
            "afluencia_por_taqueria": "Afluencia por taquería registrada.",
            "pct_semifijas": "Porcentaje de taquerías que son semifijas.",
            **LINAJE_COLS,
        },
        "geo_zonas": {
            "_tabla": "Cuadrícula de 1 km: afluencia contra competencia registrada (índice relativo, no conteo).",
            "celda": "Identificador de la celda (columna_fila en km de UTM 13N).",
            "municipio_clave": "Municipio donde cae el centro de la celda.",
            "latitud": "Latitud del centro de la celda (WGS84).",
            "longitud": "Longitud del centro de la celda (WGS84).",
            "escuela": "Escuelas en la celda.",
            "salud": "Centros de salud y hospitales en la celda.",
            "afluencia": "Escuelas + salud.",
            "taqueria_fija": "Taquerías fijas en la celda.",
            "taqueria_semifija": "Taquerías semifijas en la celda.",
            "taquerias_registradas": "Fijas + semifijas.",
            "presion_demanda": "afluencia / (taquerías registradas + 1).",
            "categoria_zona": "alta, media o baja por terciles; afluencia insuficiente si hay menos de 3 puntos.",
            **LINAJE_COLS,
        },
        "perfiles_celdas": {
            "_tabla": "E3: matriz multivariada por celda de 1 km (7 variables), componentes principales y perfil.",
            "celda": "Identificador de la celda (columna_fila en km de UTM 13N).",
            "grupo": "Grupo de E0: Colima, Villa de Álvarez, Manzanillo, Tecomán o Resto del estado.",
            "municipio_clave": "Municipio donde cae el centro de la celda (Marco Geoestadístico).",
            "latitud": "Latitud del centro de la celda (WGS84).",
            "longitud": "Longitud del centro de la celda (WGS84).",
            "negocios": "Negocios de preparación de alimentos (DENUE 722) en la celda.",
            "afluencia": "Escuelas y centros de salud en la celda.",
            "dist_competidor_m": "Distancia media de cada negocio a su competidor más cercano (m).",
            "log_negocios": "ln(negocios).",
            "pct_micro": "% de negocios con 0 a 5 personas.",
            "log_dist_competidor": "ln(distancia media al competidor más cercano).",
            "diversidad_giros": "Entropía de Shannon de los tipos de negocio (0 = un solo giro).",
            "log_afluencia": "ln(1 + afluencia).",
            "pct_semifijos": "% de negocios semifijos.",
            "pct_taquerias": "% de negocios que son taquerías.",
            "pc1": "Puntaje en el componente 1 (Centralidad comercial).",
            "pc2": "Puntaje en el componente 2 (Antojo de barrio).",
            "perfil": "Cuadrante del mapa de perfiles (alto o bajo en cada componente).",
            "fuente": "Fuente de origen con su organismo.",
            "archivos_bronce": "Linaje: archivos de data/bronce de los que sale la fila (separados por ;).",
            "capturado_utc": "Linaje: fecha y hora UTC de ingesta más reciente de los negocios de la celda.",
        },
        "geo_puntos": {
            "_tabla": "Puntos para el mapa, sin nombres ni domicilios.",
            "clee": "Clave única del establecimiento en el DENUE.",
            "categoria": "taqueria_fija, taqueria_semifija, escuela o salud.",
            "municipio_clave": "Municipio que declara el DENUE.",
            "latitud": "Latitud (WGS84).",
            "longitud": "Longitud (WGS84).",
            "municipio_clave_marco": "Municipio donde cae el punto según el Marco Geoestadístico.",
            "municipio_marco": "Nombre de ese municipio.",
            **LINAJE_COLS,
        },
        "linaje": {
            "_tabla": "Catálogo de linaje: cada archivo de bronce que alimenta cada tabla de oro.",
            "tabla_oro": "Tabla de oro.",
            "fuente": "Fuente del archivo de bronce.",
            "archivo_bronce": "Nombre del archivo de bronce.",
            "ruta_bronce": "Ruta en el repositorio.",
            "capturado_utc": "Fecha y hora UTC de ingesta.",
            "registros_bronce": "Registros del archivo al capturarlo.",
            "sha256_registrado": "SHA-256 guardado en el .meta.json al capturar.",
            "sha256_actual": "SHA-256 recalculado en esta corrida.",
            "integro": "True si ambos SHA-256 coinciden.",
        },
        "pronostico": {
            "_tabla": "Serie observada y pronóstico del Índice de Costo del Taco (ver contrato abajo).",
            "mes": "Mes aaaa-mm.",
            "valor": "Índice observado o pronosticado.",
            "tipo": "observado o pronostico.",
            "li_95": "Límite inferior del intervalo de 95 %.",
            "ls_95": "Límite superior del intervalo de 95 %.",
            "modelo": "Modelo elegido.",
            "derivado_de": "Linaje: tabla de oro de la que se deriva (hereda su archivos_bronce).",
        },
        "comparacion_modelos": {
            "_tabla": "Errores de cada modelo en los 12 meses de prueba.",
            "modelo": "SES, Holt, Holt-Winters o ARIMA.",
            "mae": "Error absoluto medio.",
            "rmse": "Raíz del error cuadrático medio.",
            "mape": "Error porcentual absoluto medio.",
            "aic": "Criterio de información de Akaike.",
            "detalle": "Orden del ARIMA.",
            "elegido": "True en el de menor RMSE.",
            "derivado_de": "Linaje: tabla de oro de la que se deriva.",
        },
    }
)


def actualizar_diccionario(datos: Path = DATA, diccionario: Path = DICCIONARIO) -> None:
    """Regenera el diccionario con TODAS las tablas de oro (incluidas las geoespaciales y el linaje)."""
    orden = list(DESCRIPCIONES)
    rutas = sorted((datos / "oro").glob("*.csv"), key=lambda r: orden.index(r.stem) if r.stem in orden else 99)
    escribir_diccionario({r.stem: pd.read_csv(r, dtype=str) for r in rutas}, diccionario)


CONTRATO_PRONOSTICO = [
    "## Contrato del pronóstico (lo escribe el cuaderno de pronóstico, lo lee el tablero)",
    "",
    "`pronostico.csv`: serie objetivo `indice_costo_taco.indice`.",
    "",
    "| Columna | Tipo | Descripción |",
    "|---|---|---|",
    "| `mes` | texto aaaa-mm | Mes. |",
    "| `valor` | float | Índice observado o pronosticado. |",
    "| `tipo` | texto | `observado` o `pronostico`. |",
    "| `li_95` | float | Límite inferior del intervalo de 95% (vacío en observados). |",
    "| `ls_95` | float | Límite superior del intervalo de 95% (vacío en observados). |",
    "| `modelo` | texto | Modelo elegido (SES, Holt, Holt-Winters o ARIMA). |",
    "",
    "`comparacion_modelos.csv`: una fila por modelo con `modelo`, `mae`, `rmse`, `mape` (sobre los 12 meses de prueba), "
    "`aic`, `detalle` (orden del ARIMA) y `elegido` (True en el de menor RMSE). Los escribe `pipeline/pronostico.py`.",
    "",
]


def escribir_diccionario(tablas: dict[str, pd.DataFrame], ruta: Path = DICCIONARIO) -> None:
    lineas = [
        "# Diccionario de datos · capa oro",
        "",
        "Generado automáticamente por `pipeline/oro.py` en cada ejecución del pipeline.",
        "",
    ]
    for nombre, df in tablas.items():
        desc = DESCRIPCIONES.get(nombre, {})
        lineas += [f"## `{nombre}.csv`", "", desc.get("_tabla", ""), "", f"Filas: **{len(df):,}**", ""]
        lineas += ["| Columna | Tipo | Descripción | Ejemplo |", "|---|---|---|---|"]
        for c in df.columns:
            ejemplo = df[c].dropna().iloc[0] if df[c].notna().any() else ""
            lineas.append(f"| `{c}` | {df[c].dtype} | {desc.get(c, '')} | {ejemplo} |")
        lineas.append("")
    lineas += CONTRATO_PRONOSTICO
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text("\n".join(lineas), encoding="utf-8")


def construir_oro(datos: Path = DATA, diccionario: Path = DICCIONARIO) -> dict[str, int]:
    plata_sniim = pd.read_csv(datos / "plata" / "sniim_precios.csv", dtype={"municipio_clave": str})
    ruta_denue = datos / "plata" / "denue_negocios.csv"
    denue = pd.read_csv(ruta_denue, dtype={"municipio_clave": str, "cp": str}) if ruta_denue.exists() else pd.DataFrame()

    mensual = precios_mensuales(plata_sniim)
    tablas = {
        "dim_insumo": dim_insumo(plata_sniim),
        "dim_municipio": dim_municipio(denue, plata_sniim),
        "precios_mensuales": mensual,
        "indice_costo_taco": indice_costo_taco(mensual),
    }
    if len(denue):
        tablas["competencia_municipio"] = competencia_municipio(denue)
    ruta_tortilla = datos / "plata" / "sniim_tortilla.csv"
    if ruta_tortilla.exists():
        tablas["precio_tortilla_mensual"] = precio_tortilla_mensual(pd.read_csv(ruta_tortilla))
    inpc = inpc_mensual(datos / "bronce")
    if len(inpc):
        tablas["indice_costo_taco"] = tablas["indice_costo_taco"].merge(inpc, on="mes", how="left")

    (datos / "oro").mkdir(parents=True, exist_ok=True)
    for nombre, df in tablas.items():
        df.to_csv(datos / "oro" / f"{nombre}.csv", index=False)
    escribir_diccionario(tablas, diccionario)
    return {k: len(v) for k, v in tablas.items()}
