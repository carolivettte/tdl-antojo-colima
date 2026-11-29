"""E3 · Retrospectiva PSP con los registros individuales de E0 a E3.

Lee calidad/tiempo-<persona>.csv, calidad/defectos-<persona>.csv y calidad/estimaciones.csv y calcula, por
persona y por entrega:
  - Horas por fase (tiempo neto = fin - inicio - interrupciones).
  - Defectos inyectados por fase y eliminados por fase.
  - Rendimiento de las revisiones (yield PSP): % de los defectos que se eliminaron en una revisión, antes de
    llegar a pruebas o a integración. Mientras más alto, menos defectos "se escapan" a fases caras.
  - Densidad de defectos (defectos por hora) y minutos promedio para corregir uno.
  - Exactitud de las estimaciones: error relativo |real - estimado| / estimado (solo desde E3: en E0 a E2
    no se registraron estimaciones, y eso se reporta como brecha, no se inventa).

Uso:
    python -m scripts.retrospectiva_psp     # escribe calidad/retrospectiva-psp.md y calidad/psp/*.png
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from extractores.config import RAIZ  # noqa: E402

CALIDAD = RAIZ / "calidad"
FIGURAS = CALIDAD / "psp"
PERSONAS = {"carol": "Carol", "avlix": "Avlix"}
# Fin de cada entrega (fecha de su etiqueta); un registro pertenece a la primera entrega cuyo fin no ha pasado.
ENTREGAS = [("E0", "2026-11-09"), ("E1", "2026-11-13"), ("E2", "2026-11-23"), ("E3", "2026-11-30")]
FASES = ["planeacion", "diseno", "codificacion", "revision", "integracion", "pruebas"]
REVISION = {"revision"}
AZUL, NARANJA = "#2a78d6", "#eb6834"


def entrega(fecha: str) -> str:
    for nombre, fin in ENTREGAS:
        if fecha <= fin:
            return nombre
    return ENTREGAS[-1][0]


def minutos(fila) -> float:
    ini = pd.Timestamp(f"{fila.fecha} {fila.inicio}")
    fin = pd.Timestamp(f"{fila.fecha} {fila.fin}")
    return (fin - ini).total_seconds() / 60 - float(fila.interrupcion_min or 0)


def cargar() -> tuple[pd.DataFrame, pd.DataFrame]:
    tiempos, defectos = [], []
    for clave, nombre in PERSONAS.items():
        t = pd.read_csv(CALIDAD / f"tiempo-{clave}.csv").fillna({"interrupcion_min": 0})
        t["minutos"] = t.apply(minutos, axis=1)
        t["persona"] = nombre
        t["entrega"] = t["fecha"].map(entrega)
        tiempos.append(t)
        d = pd.read_csv(CALIDAD / f"defectos-{clave}.csv")
        d["persona"] = nombre
        d["entrega"] = d["fecha"].map(entrega)
        defectos.append(d)
    return pd.concat(tiempos, ignore_index=True), pd.concat(defectos, ignore_index=True)


def tabla_md(df: pd.DataFrame, indice: bool = True) -> str:
    df = df.reset_index() if indice else df
    cab = "| " + " | ".join(map(str, df.columns)) + " |"
    sep = "|" + "---|" * len(df.columns)
    filas = [
        "| " + " | ".join("" if pd.isna(v) else (f"{v:,.1f}" if isinstance(v, float) else str(v)) for v in r) + " |"
        for r in df.itertuples(index=False)
    ]
    return "\n".join([cab, sep, *filas])


def metricas(t: pd.DataFrame, d: pd.DataFrame) -> pd.DataFrame:
    filas = []
    for (persona, ent), g in t.groupby(["persona", "entrega"]):
        dd = d[(d.persona == persona) & (d.entrega == ent)]
        horas = g["minutos"].sum() / 60
        en_revision = dd["fase_eliminado"].isin(REVISION).sum()
        filas.append(
            {
                "persona": persona,
                "entrega": ent,
                "horas": horas,
                "defectos": len(dd),
                "defectos_por_hora": len(dd) / horas if horas else None,
                "yield_revision_pct": 100 * en_revision / len(dd) if len(dd) else None,
                "min_correccion_prom": dd["minutos_correccion"].mean() if len(dd) else None,
                "pct_tiempo_planeacion": 100 * g.loc[g.fase == "planeacion", "minutos"].sum() / g["minutos"].sum(),
                "pct_tiempo_revision": 100 * g.loc[g.fase == "revision", "minutos"].sum() / g["minutos"].sum(),
            }
        )
    return pd.DataFrame(filas)


def estimaciones() -> pd.DataFrame | None:
    ruta = CALIDAD / "estimaciones.csv"
    if not ruta.exists():
        return None
    e = pd.read_csv(ruta)
    e = e[e["real_min"].notna()].copy()
    if e.empty:
        return None
    e["error_rel_pct"] = 100 * (e["real_min"] - e["estimado_min"]) / e["estimado_min"]
    return e


def graficas(t: pd.DataFrame, d: pd.DataFrame, m: pd.DataFrame) -> None:
    FIGURAS.mkdir(parents=True, exist_ok=True)
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.6))
    for ax, persona in zip(axs, PERSONAS.values(), strict=True):
        dd = d[d.persona == persona]
        iny = dd.groupby("fase_introducido").size().reindex(FASES, fill_value=0)
        eli = dd.groupby("fase_eliminado").size().reindex(FASES, fill_value=0)
        x = range(len(FASES))
        ax.bar([i - 0.2 for i in x], iny.values, width=0.38, color=AZUL, label="inyectados")
        ax.bar([i + 0.2 for i in x], eli.values, width=0.38, color=NARANJA, label="eliminados")
        ax.set_xticks(list(x))
        ax.set_xticklabels(FASES, rotation=30, ha="right")
        ax.set_title(f"{persona}: defectos por fase (E0 a E3)")
        ax.spines[["top", "right"]].set_visible(False)
    axs[0].legend(frameon=False)
    plt.tight_layout()
    fig.savefig(FIGURAS / "defectos_por_fase.png", dpi=110)
    plt.close(fig)
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.4))
    for persona, color in zip(PERSONAS.values(), (AZUL, NARANJA), strict=True):
        g = m[m.persona == persona].set_index("entrega").reindex([e for e, _ in ENTREGAS])
        axs[0].plot(g.index, g["yield_revision_pct"], "o-", color=color, lw=2, label=persona)
        axs[1].plot(g.index, g["defectos_por_hora"], "o-", color=color, lw=2, label=persona)
    axs[0].set_title("Rendimiento de las revisiones (%)")
    axs[1].set_title("Defectos por hora")
    for ax in axs:
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False)
    plt.tight_layout()
    fig.savefig(FIGURAS / "tendencias.png", dpi=110)
    plt.close(fig)


def tendencia(sesgo: float) -> str:
    if abs(sesgo) < 10:
        return "sin sesgo claro"
    return "tiende a sobreestimar" if sesgo < 0 else "tiende a subestimar"


def lectura(m: pd.DataFrame, d: pd.DataFrame, est: pd.DataFrame | None) -> list[str]:
    def v(persona, ent, col):
        fila = m[(m.persona == persona) & (m.entrega == ent)]
        return float(fila[col].iloc[0]) if len(fila) else float("nan")

    iny = d["fase_introducido"].value_counts()
    eli = d["fase_eliminado"].value_counts()
    origen = 100 * (iny.get("diseno", 0) + iny.get("codificacion", 0)) / len(d)
    en_pruebas = 100 * eli.get("pruebas", 0) / len(d)
    lineas = [
        "## 5. Lectura y plan de mejora",
        "",
        f"- **Dónde nacen y dónde se encuentran.** El {origen:.0f} % de los {len(d)} defectos nació en diseño o "
        f"codificación, pero el {en_pruebas:.0f} % se encontró hasta pruebas. Cada defecto que llega a pruebas "
        "cuesta más porque ya hay código encima.",
        f"- **El rendimiento de las revisiones cayó de E0 a E2 y se recuperó en E3.** Avlix: "
        f"{v('Avlix', 'E0', 'yield_revision_pct'):.0f} % → {v('Avlix', 'E2', 'yield_revision_pct'):.0f} % → "
        f"{v('Avlix', 'E3', 'yield_revision_pct'):.0f} %; Carol: {v('Carol', 'E0', 'yield_revision_pct'):.0f} % → "
        f"{v('Carol', 'E2', 'yield_revision_pct'):.0f} % → {v('Carol', 'E3', 'yield_revision_pct'):.0f} %. En E2 "
        "hubo más código nuevo (experimento y capa geoespacial) y menos tiempo de revisión antes de probar; en E3 "
        "se revisó con ruff y contra la rúbrica antes de correr las pruebas.",
        f"- **Corregir es más rápido.** El tiempo promedio por defecto bajó de {v('Carol', 'E0', 'min_correccion_prom'):.0f} "
        f"a {v('Carol', 'E3', 'min_correccion_prom'):.0f} min (Carol) y de {v('Avlix', 'E0', 'min_correccion_prom'):.0f} a "
        f"{v('Avlix', 'E3', 'min_correccion_prom'):.0f} min (Avlix): las pruebas automáticas y la CI señalan el lugar exacto.",
        "- **Tipos que se repiten.** Carol: defectos de entorno (instalación, rutas, Windows) y de datos; Avlix: "
        "documentación de gráficas y función. Son los dos puntos de la lista de revisión de E3.",
    ]
    if est is not None:
        r = est.groupby("persona")["error_rel_pct"]
        lineas.append(
            f"- **Estimaciones de E3.** Error medio absoluto: Carol {r.apply(lambda s: s.abs().mean())['Carol']:.0f} %, "
            f"Avlix {r.apply(lambda s: s.abs().mean())['Avlix']:.0f} %. Sesgo (negativo = tardamos menos de lo "
            f"estimado): Carol {r.mean()['Carol']:+.0f} %, {tendencia(r.mean()['Carol'])}; Avlix "
            f"{r.mean()['Avlix']:+.0f} %, {tendencia(r.mean()['Avlix'])}. Ninguno subestima de forma sistemática, pero "
            "cada tarea por separado varía bastante: las de documentos y auditoría se sobreestimaron y las de pruebas "
            "y revisión se subestimaron."
        )
    lineas += [
        "",
        "**Plan de mejora (proceso PSP del equipo):**",
        "",
        "1. Revisión personal con lista de verificación **antes** de correr pruebas (ruff, rúbrica, entorno Windows, "
        "textos de gráficas). Meta: rendimiento de revisión ≥ 60 % por persona.",
        "2. Estimar cada tarea antes de empezarla en `calidad/estimaciones.csv` y usar las tareas reales de E3 como "
        "base histórica (estimación por analogía, como PROBE). Meta: error medio absoluto ≤ 20 %.",
        "3. Registrar el defecto en el momento en que se encuentra, no al final de la sesión.",
        "",
    ]
    return lineas


def main() -> None:
    t, d = cargar()
    m = metricas(t, d)
    graficas(t, d, m)
    horas_fase = t.pivot_table(index=["persona", "entrega"], columns="fase", values="minutos", aggfunc="sum", fill_value=0)
    horas_fase = (horas_fase / 60).reindex(columns=[f for f in FASES if f in horas_fase.columns])
    iny = d.pivot_table(index=["persona", "entrega"], columns="fase_introducido", values="numero", aggfunc="count", fill_value=0)
    eli = d.pivot_table(index=["persona", "entrega"], columns="fase_eliminado", values="numero", aggfunc="count", fill_value=0)
    tipos = d.pivot_table(index="tipo", columns="persona", values="numero", aggfunc="count", fill_value=0)
    est = estimaciones()
    lineas = [
        "# Retrospectiva PSP · E0 a E3",
        "",
        "Generado por `python -m scripts.retrospectiva_psp` con los registros individuales "
        "(`calidad/tiempo-*.csv`, `calidad/defectos-*.csv`, `calidad/estimaciones.csv`). Cada registro se asigna "
        "a la entrega cuya fecha de cierre no ha pasado: " + ", ".join(f"{e} hasta {f}" for e, f in ENTREGAS) + ".",
        "",
        "## 1. Indicadores por persona y entrega",
        "",
        tabla_md(m.round(1), indice=False),
        "",
        "*Rendimiento de las revisiones (yield)*: % de los defectos de esa entrega que se eliminaron en una fase de "
        "revisión, antes de pruebas o integración. *Defectos por hora*: defectos registrados entre horas registradas.",
        "",
        "![Tendencias](psp/tendencias.png)",
        "",
        "## 2. Horas por fase",
        "",
        tabla_md(horas_fase.round(1)),
        "",
        "## 3. Defectos inyectados y eliminados por fase",
        "",
        "**Inyectados (fase en que nació el defecto)**",
        "",
        tabla_md(iny),
        "",
        "**Eliminados (fase en que se encontró y corrigió)**",
        "",
        tabla_md(eli),
        "",
        "![Defectos por fase](psp/defectos_por_fase.png)",
        "",
        "**Por tipo de defecto**",
        "",
        tabla_md(tipos),
        "",
        "## 4. Exactitud de las estimaciones",
        "",
    ]
    if est is None:
        lineas.append("Sin estimaciones con tiempo real registrado todavía.")
    else:
        resumen = est.groupby("persona").agg(
            tareas=("tarea", "size"),
            error_medio_abs_pct=("error_rel_pct", lambda s: s.abs().mean()),
            sesgo_pct=("error_rel_pct", "mean"),
        )
        lineas += [
            tabla_md(est[["persona", "entrega", "tarea", "estimado_min", "real_min", "error_rel_pct"]].round(1), indice=False),
            "",
            tabla_md(resumen.round(1)),
            "",
            "*Error relativo* = (real − estimado) / estimado. Positivo: tardamos más de lo estimado.",
        ]
    lineas += [
        "",
        "**Brecha de E0 a E2:** no se registraron estimaciones antes de cada tarea, solo tiempos reales. La "
        "exactitud de estimación solo puede medirse desde E3, cuando se empezó a anotar la estimación antes "
        "de empezar.",
        "",
    ]
    lineas += lectura(m, d, est)
    (CALIDAD / "retrospectiva-psp.md").write_text("\n".join(lineas), encoding="utf-8")
    print(m.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
