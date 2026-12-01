import marimo

__generated_with = "0.26.0"
app = marimo.App(
    width="full",
    app_title="EDA Licitaciones OCDS y Marco Legal (DNCP)",
)


@app.cell
def _():
    import marimo as mo
    import numpy as np
    import pandas as pd
    import plotly.express as px
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    from tfm_dncp.config import config
    from tfm_dncp.eda import disponibilidad as d
    from tfm_dncp.eda.quality_profiler import QualityProfiler
    from tfm_dncp.eda.visualizaciones import (
        THEME,
        apply_plotly_theme,
        generar_todas_las_figuras,
    )

    con = d.connect_readonly(
        config.db_licitaciones_path,
        memory_limit=config.duckdb_memory_limit,
        threads=config.duckdb_threads,
        temp_dir=config.duckdb_tmp_dir,
    )
    d.prepare_views(con)
    profiler = QualityProfiler(con)
    figs_dir = config.docs_eda_dir / "05_informe_de_hallazgos" / "figuras"
    return (
        QualityProfiler,
        THEME,
        apply_plotly_theme,
        con,
        config,
        d,
        figs_dir,
        generar_todas_las_figuras,
        go,
        make_subplots,
        mo,
        np,
        pd,
        profiler,
        px,
    )


@app.cell
def _(con, d, mo):
    df_slices = d.slice_metrics(con, d.default_slices())
    df_regime = d.regime_comparison(con)
    df_stages = d.four_stage_evolution(con)
    df_mnar = d.mnar_enquiries_signal(con)
    df_card = d.cardinality_summary(con)
    df_cohort = d.cohort_vs_date(con)
    df_monthly = d.monthly_series(con)
    df_labels = d.yearly_label_coverage(con)
    df_methods = d.method_mix(con)
    df_quantiles = d.yearly_award_quantiles(con)
    df_tukey = d.global_award_tukey(con)
    df_quality6d = d.quality_6d_summary(con)
    uniq_info = d.llamados_unicos(con)
    children_info = d.window_children(con)

    _smap = df_slices.set_index("corte").to_dict(orient="index")
    _tot_rec = int(_smap["completo"]["procesos"])
    _win_rec = int(_smap["ventana_2023_2026"]["procesos"])
    _win_pu = float(_smap["ventana_2023_2026"]["tasa_protesta_pct"])
    _l7021_rec = int(_smap["ventana_post_quiebre_sep2023_2026"]["procesos"])
    _l7021_pu = float(_smap["ventana_post_quiebre_sep2023_2026"]["tasa_protesta_pct"])

    _k1 = mo.stat(label="Corpus Histórico (2010–2026)", value=f"{_tot_rec:,}", caption=f"{uniq_info['llamados_unicos']:,} llamados únicos (ocid)")
    _k2 = mo.stat(label="Ventana TFM (2023–2026)", value=f"{_win_rec:,}", caption=f"Corte t0 | {children_info['adjudicaciones']:,} adjudicaciones")
    _k3 = mo.stat(label="Régimen Ley N.° 7021/2022", value=f"{_l7021_rec:,}", caption=f"Desde sep. 2023 (tasa PU: {_l7021_pu:.2f}%)")
    _k4 = mo.stat(label="Tasa Base PU (Ventana)", value=f"{_win_pu:.2f}%", caption=f"Razón 1:14.1 | Δ_mad = {d.MATURATION_DAYS} días")
    _k5 = mo.stat(label="Almacenamiento DuckDB", value="91 tablas", caption="110.85M filas | 83.08% compresión")

    _header = mo.md(r"""
    # Estudio EDA Maestro: Corpus de Licitaciones OCDS y Dinámica Legal (DNCP 2010–2026)

    **Proyecto:** TFM — Evaluación de MSU para seleccionar características orientadas a priorizar señales de riesgo en contratación pública paraguaya (2023–2026)  
    **Autor:** Richard D. Jiménez-R. (MIAyCD - FP-UNA) · **Orientador:** Prof. Dr. Gustavo Daniel Sosa Cabrera  
    **Estándar OCDS:** 1.0.0 / 1.1 (`ocds-03ad3f`, licencia CC BY 4.0) · **Corte de extracción:** 26 de noviembre de 2026  

    ---
    Este cuaderno centraliza la evidencia empírica de la **Fase 2 (Comprensión de los Datos)** bajo **CRISP-DM / CRISP-ML(Q)**, fundamenta el acotamiento del TFM a la ventana **2023–2026** y **Ley N.° 7021/2022**, y reproduce de forma automática todas las figuras oficiales (`fig01`–`fig11`) del informe técnico.
    """)

    export_figures_switch = mo.ui.switch(
        value=True,
        label="Reproducir y guardar automáticamente las figuras PNG (fig01–fig11) en docs/eda/05_informe_de_hallazgos/figuras/",
    )

    mo.vstack(
        [
            _header,
            mo.hstack([_k1, _k2, _k3, _k4, _k5], justify="space-around"),
            mo.hstack([export_figures_switch], justify="start"),
        ]
    )
    return (
        children_info,
        df_card,
        df_cohort,
        df_labels,
        df_methods,
        df_mnar,
        df_monthly,
        df_quality6d,
        df_quantiles,
        df_regime,
        df_slices,
        df_stages,
        df_tukey,
        export_figures_switch,
        uniq_info,
    )


@app.cell
def _(con, export_figures_switch, figs_dir, generar_todas_las_figuras, mo, pd):
    if export_figures_switch.value:
        df_manifest = generar_todas_las_figuras(con, figs_dir)
        _status_msg = mo.callout(
            mo.md(
                f"**Reproducibilidad verificada:** Se generaron y guardaron **{len(df_manifest)} figuras PNG** "
                f"(220 DPI, estilo minimalista FP-UNA) en `{figs_dir.as_posix()}`."
            ),
            kind="success",
        )
    else:
        _rows = []
        for _p in sorted(figs_dir.glob("fig*.png")):
            _rows.append(
                {
                    "Figura": _p.stem[:5],
                    "Archivo": _p.name,
                    "Descripcion": "Exportación pausada por usuario",
                    "Estado": "EXISTENTE",
                    "Tamaño (KB)": round(_p.stat().st_size / 1024.0, 1),
                    "Ruta": str(_p),
                }
            )
        df_manifest = pd.DataFrame(_rows)
        _status_msg = mo.callout(
            mo.md("Exportación automática pausada. Active el interruptor superior para regenerar las figuras desde DuckDB."),
            kind="warn",
        )
    _status_msg
    return (df_manifest,)


@app.cell
def _(con, df_quality6d, figs_dir, mo, profiler):
    _tables_lic = [
        _r[0]
        for _r in con.execute(
            """
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'licitaciones' AND table_type = 'BASE TABLE'
            ORDER BY table_name;
            """
        ).fetchall()
    ]
    lic_table_selector = mo.ui.dropdown(
        options=_tables_lic,
        value="records" if "records" in _tables_lic else _tables_lic[0],
        label="Inspeccionar tabla de licitaciones (1 pasada SQL):",
    )

    _fig06_path = figs_dir / "fig06_linaje_datos.png"
    _fig06_view = mo.image(src=str(_fig06_path), width="100%") if _fig06_path.exists() else mo.md("")

    mo.vstack(
        [
            mo.md("---\n## 1. Linaje de Datos y Auditoría de Calidad (6 Dimensiones CRISP-DM)"),
            _fig06_view,
            mo.ui.table(df_quality6d, selection=None, pagination=False),
            mo.hstack([lic_table_selector], justify="start"),
        ]
    )
    return (lic_table_selector,)


@app.cell
def _(lic_table_selector, mo, profiler):
    mo.stop(lic_table_selector.value is None, mo.md("Seleccione una tabla."))
    _df_prof = profiler.profile_table_columns("licitaciones", lic_table_selector.value)
    mo.ui.table(_df_prof, selection=None, pagination=True, page_size=8)
    return


@app.cell
def _(THEME, apply_plotly_theme, df_cohort, df_slices, go, mo):
    _df = df_cohort.sort_values("anio_archivo").copy()
    _fig_coh = go.Figure()
    _fig_coh.add_bar(
        x=_df["anio_archivo"],
        y=_df["mismo_anio"],
        name="Convocado el mismo año del archivo",
        marker_color=THEME.teal,
    )
    _fig_coh.add_bar(
        x=_df["anio_archivo"],
        y=_df["convocado_antes"],
        name="Recompilado de años anteriores (t0 < anho_cohorte)",
        marker_color=THEME.amber,
    )
    _fig_coh.add_bar(
        x=_df["anio_archivo"],
        y=_df["sin_fecha"],
        name="Sin fecha t0",
        marker_color=THEME.slate_soft,
    )
    _fig_coh.update_layout(barmode="stack")
    _fig_coh.update_xaxes(dtick=1, title_text="Año del archivo CSV (anho_cohorte)")
    _fig_coh.update_yaxes(title_text="Registros de proceso")
    apply_plotly_theme(
        _fig_coh,
        "Hallazgo Crítico: Año de Archivo (anho_cohorte) vs. Fecha Real de Convocatoria (t0)",
        "En 2024, 5,742 de 12,328 registros (46.6%) provienen de convocatorias de años anteriores recompiladas",
        height=430,
    )

    _df_slices_disp = df_slices[
        [
            "corte",
            "procesos",
            "con_adjudicacion",
            "con_protesta",
            "tasa_protesta_pct",
            "convocantes",
            "rubros",
            "pct_monto_convocatoria_nulo",
        ]
    ].copy()
    _df_slices_disp.columns = [
        "Corte Temporal (t0)",
        "Procesos",
        "Con Adjudicación",
        "Con Protesta",
        "Tasa PU (%)",
        "Convocantes",
        "Rubros",
        "% Monto Nulo",
    ]

    _callout_t0 = mo.callout(
        mo.md(
            "**Regla de cero *data leakage*:** `t0 = coalesce(tenderPeriod/startDate, tender/datePublished, planning/estimatedDate)`. "
            "Particionar por `anho_cohorte` mezcla procesos de la **Ley N.° 2051/2003** dentro de cohortes recientes; "
            "los `3,508` registros sin `t0` quedan excluidos de todo corte temporal."
        ),
        kind="info",
    )

    mo.vstack(
        [
            mo.md("---\n## 2. Delimitación Temporal por $t_0$ y Cortes Oficiales de Disponibilidad"),
            _callout_t0,
            mo.ui.plotly(_fig_coh),
            mo.ui.table(_df_slices_disp, selection=None, pagination=False),
        ]
    )
    return


@app.cell
def _(
    THEME,
    apply_plotly_theme,
    df_methods,
    df_mnar,
    df_regime,
    df_stages,
    figs_dir,
    go,
    make_subplots,
    mo,
    px,
):
    _fig07_path = figs_dir / "fig07_quiebre_normativo.png"
    _fig07_view = mo.image(src=str(_fig07_path), width="100%") if _fig07_path.exists() else mo.md("")

    # Tabla comparativa Ley 2051/2003 vs Ley 7021/2022 y sus 4 etapas
    _df_stg_disp = df_stages[
        [
            "etapa_etiqueta",
            "procesos",
            "pct_con_adjudicacion",
            "pct_monto_valido",
            "pct_modalidad_def",
            "rubros_unicos",
            "tasa_pu_pct",
            "mediana_tender_gs",
            "mediana_duracion_dias",
        ]
    ].copy()
    _df_stg_disp["mediana_tender_gs"] = (_df_stg_disp["mediana_tender_gs"] / 1e6).round(1)
    _df_stg_disp.columns = [
        "Etapa Normativa (por t0)",
        "Procesos",
        "% Con Adj.",
        "% Monto Válido",
        "% Modalidad Def.",
        "Rubros Únicos",
        "Tasa PU (%)",
        "Mediana Tender (M Gs.)",
        "Duración Mediana (días)",
    ]

    # Gráfico comparativo interactivo Ley 2051 vs Ley 7021 (Calidad, Estructura y MNAR)
    _r2051 = df_regime[df_regime["regimen_legal"] == "Ley 2051/2003 (Histórico)"].iloc[0]
    _r7021 = df_regime[df_regime["regimen_legal"] == "Ley 7021/2022 (Vigente)"].iloc[0]
    _pleno = df_stages[df_stages["etapa"] == "4_Pleno_Feb2024_Nov2026_Ley7021"].iloc[0]
    _m2051 = df_mnar[df_mnar["corte"] == "Ley 2051/2003 (Histórico)"].iloc[0]
    _m7021 = df_mnar[df_mnar["corte"] == "Ley 7021/2022 (Vigente)"].iloc[0]

    _fig_legal = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=(
            "A. Completitud y Trazabilidad OCDS (%)",
            "B. Señal MNAR en Consultas al Pliego (% Protestas)",
        ),
        horizontal_spacing=0.12,
    )
    _cats_a = ["Monto Válido (>0)", "Modalidad Definida", "Con Adjudicación", "Con Consultas (ten_enquiries)"]
    _fig_legal.add_trace(
        go.Bar(
            name="Ley 2051/2003 (Histórico)",
            x=_cats_a,
            y=[
                float(_r2051["pct_monto_valido"]),
                float(_r2051["pct_modalidad_def"]),
                float(_r2051["pct_con_adjudicacion"]),
                float(_m2051["pct_con_consultas"]),
            ],
            marker_color=THEME.slate,
            texttemplate="%{y:.1f}%",
            textposition="outside",
        ),
        row=1,
        col=1,
    )
    _fig_legal.add_trace(
        go.Bar(
            name="Ley 7021/2022 (Pleno Feb. 2024+)",
            x=_cats_a,
            y=[
                float(_pleno["pct_monto_valido"]),
                float(_pleno["pct_modalidad_def"]),
                float(_r7021["pct_con_adjudicacion"]),
                float(_m7021["pct_con_consultas"]),
            ],
            marker_color=THEME.teal,
            texttemplate="%{y:.1f}%",
            textposition="outside",
        ),
        row=1,
        col=1,
    )

    _cats_b = ["Ley 2051/2003", "Ley 7021/2022"]
    _fig_legal.add_trace(
        go.Bar(
            name="Sin consultas (nulo)",
            x=_cats_b,
            y=[float(_m2051["tasa_pu_sin_consultas"]), float(_m7021["tasa_pu_sin_consultas"])],
            marker_color=THEME.slate_soft,
            texttemplate="%{y:.2f}%",
            textposition="outside",
        ),
        row=1,
        col=2,
    )
    _fig_legal.add_trace(
        go.Bar(
            name="Con consultas (ten_enquiries)",
            x=_cats_b,
            y=[float(_m2051["tasa_pu_con_consultas"]), float(_m7021["tasa_pu_con_consultas"])],
            marker_color=THEME.amber,
            texttemplate="%{y:.2f}%",
            textposition="outside",
        ),
        row=1,
        col=2,
    )
    _fig_legal.update_layout(barmode="group")
    _fig_legal.update_yaxes(range=[0, 115], row=1, col=1)
    _fig_legal.update_yaxes(range=[0, 26], row=1, col=2)
    apply_plotly_theme(
        _fig_legal,
        "Contraste Estructural: Ley N.° 2051/2003 vs. Ley N.° 7021/2022",
        "Salto de completitud (>99%), expansión taxonómica (64 -> 189 rubros) y poder discriminante MNAR (6.5x–8.4x)",
        height=440,
        margin_top=85,
    )

    # Deriva de modalidades (3 periodos)
    _period_labels = {
        "1_pre_sep2023": "1. Ley 2051 (Antes sep. 2023)",
        "2_transicion_sep2023_ene2024": "2. Transición (Sep. 2023–Ene. 2024)",
        "3_post_feb2024": "3. Ley 7021 Pleno (Desde feb. 2024)",
    }
    _df_mod = df_methods.copy()
    _df_mod["Periodo"] = _df_mod["periodo"].map(_period_labels)
    _fig_drift = px.bar(
        _df_mod.sort_values(["periodo", "pct"], ascending=[True, True]),
        x="pct",
        y="modalidad",
        color="Periodo",
        facet_col="Periodo",
        orientation="h",
        text= _df_mod.sort_values(["periodo", "pct"], ascending=[True, True])["pct"].map(lambda v: f"{v:.1f}%"),
        color_discrete_map={
            "1. Ley 2051 (Antes sep. 2023)": THEME.slate,
            "2. Transición (Sep. 2023–Ene. 2024)": THEME.amber,
            "3. Ley 7021 Pleno (Desde feb. 2024)": THEME.teal,
        },
        labels={"pct": "% de procesos", "modalidad": "Modalidad"},
    )
    _fig_drift.update_yaxes(matches=None, showticklabels=True)
    _fig_drift.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
    _fig_drift.update_xaxes(range=[0, 86])
    apply_plotly_theme(
        _fig_drift,
        "Deriva Conceptual (Concept Drift) en Modalidades de Contratación",
        "Quiebre operativo del 07/02/2024: Menor cuantía nacional pasa a concentrar el 70.82% de los llamados",
        height=420,
        margin_top=80,
    )

    _justification_callout = mo.callout(
        mo.md(
            "### ¿Por qué el TFM delimita su alcance principal a la ventana 2023–2026 (Ley N.° 7021/2022)?\n"
            "1. **Cambio de taxonomía y procedimientos (*concept drift*):** La Ley N.° 7021/2022 sustituye *Contratación Directa* (`47.8%`) por *Menor cuantía nacional* (`70.82%` post feb. 2024) y amplía la granularidad de rubros de `64` a `189` (`3.0×`).\n"
            "2. **Salto de calidad estructural:** La completitud de monto estimado sube de `75.85%` (Ley 2051) a `99.07%` (Ley 7021 Pleno), y la de modalidad definida de `76.38%` a `99.52%`.\n"
            "3. **Trazabilidad MNAR y adjudicaciones:** Las consultas al pliego (`ten_enquiries`) pasan de `6.57%` a `37.48%` manteniendo un lift de `6.5×` en protestas, y la tasa de procesos con adjudicación sube de `64.47%` a `82.25%`.\n"
            "4. **Estabilidad de etiquetas PU:** En `2010–2014` hubo subregistro severo (`≤ 0.14%`); en `2023–2026` la tasa PU se estabiliza en `6.63%` (`1:14.1`).\n"
            "5. **Valor científico del corpus histórico (`2011–2023`):** Lejos de descartarse, se preserva como **experimento secundario controlado** de transferencia y deriva normativa entre regímenes."
        ),
        kind="success",
    )

    mo.vstack(
        [
            mo.md("---\n## 3. Análisis Comparativo del Marco Legal: Ley N.° 2051/2003 vs. Ley N.° 7021/2022"),
            _fig07_view,
            mo.ui.table(_df_stg_disp, selection=None, pagination=False),
            mo.ui.plotly(_fig_legal),
            mo.ui.plotly(_fig_drift),
            _justification_callout,
        ]
    )
    return


@app.cell
def _(THEME, apply_plotly_theme, d, df_labels, df_monthly, go, make_subplots, mo):
    _df_m = df_monthly.copy()
    _df_m["mes_dt"] = _df_m["mes"].astype("datetime64[ns]")
    _df_m["tasa_pu"] = (100.0 * _df_m["con_protesta"] / _df_m["procesos"]).round(2)
    _df_m["regimen"] = _df_m["mes_dt"].map(
        lambda dt: (
            "Ley 2051 (Ene.–Ago. 2023)"
            if dt.date() < d.BREAK_DATE
            else (
                "Transición (Sep. 2023–Ene. 2024)"
                if dt.date() < d.DATA_BREAK_DATE
                else (
                    "No maduros (t0 > 27/09/2026)"
                    if dt.date() > d.MATURATION_CUTOFF
                    else "Ley 7021 Pleno (maduro)"
                )
            )
        )
    )

    _fig_m = make_subplots(specs=[[{"secondary_y": True}]])
    _color_reg = {
        "Ley 2051 (Ene.–Ago. 2023)": THEME.slate,
        "Transición (Sep. 2023–Ene. 2024)": "#EAB308",
        "Ley 7021 Pleno (maduro)": THEME.navy,
        "No maduros (t0 > 27/09/2026)": THEME.slate_soft,
    }
    for _reg_name, _col in _color_reg.items():
        _sub = _df_m[_df_m["regimen"] == _reg_name]
        _fig_m.add_trace(
            go.Bar(x=_sub["mes_dt"], y=_sub["procesos"], name=_reg_name, marker_color=_col),
            secondary_y=False,
        )
    _fig_m.add_trace(
        go.Scatter(
            x=_df_m["mes_dt"],
            y=_df_m["tasa_pu"],
            name="% con protesta",
            mode="lines+markers",
            line=dict(color=THEME.amber, width=2.3),
            marker=dict(size=5),
        ),
        secondary_y=True,
    )
    _fig_m.add_vline(x="2023-09-01", line_dash="dash", line_color=THEME.crimson)
    _fig_m.add_vline(x="2024-02-01", line_dash="dot", line_color=THEME.teal)
    _fig_m.add_vrect(
        x0="2026-09-27",
        x1="2026-11-30",
        fillcolor=THEME.slate_soft,
        opacity=0.28,
        line_width=0,
        annotation_text="Δ_mad = 60 d.",
        annotation_position="top left",
    )
    _fig_m.update_yaxes(title_text="Procesos convocados por mes", secondary_y=False)
    _fig_m.update_yaxes(title_text="% con protesta", secondary_y=True, showgrid=False)
    apply_plotly_theme(
        _fig_m,
        "Dinámica Mensual (2023–2026), Quiebres Operativos y Ventana de Maduración PU",
        "36,178 procesos en 48 meses; observaciones posteriores al 27/09/2026 permanecen como no maduras (no negativas)",
        height=440,
    )

    _df_y = df_labels[df_labels["anio"] >= 2010].sort_values("anio").copy()
    _fig_y = go.Figure()
    _fig_y.add_bar(
        x=_df_y["anio"],
        y=_df_y["tasa_protesta_pct"],
        marker_color=[THEME.navy if int(a) >= 2023 else THEME.slate for a in _df_y["anio"]],
        text=_df_y["tasa_protesta_pct"].map(lambda v: f"{v:.2f}%"),
        textposition="outside",
        name="Tasa anual PU (%)",
    )
    _fig_y.add_hline(y=3.904, line_dash="dash", line_color=THEME.crimson, annotation_text="Global 2010–2026: 3.90%")
    _fig_y.add_hline(y=6.626, line_dash="dot", line_color=THEME.teal, annotation_text="Ventana TFM 2023–2026: 6.63%")
    _fig_y.add_vrect(
        x0=2009.5,
        x1=2014.5,
        fillcolor=THEME.slate_soft,
        opacity=0.25,
        line_width=0,
        annotation_text="Subregistro 2010–2014 (≤0.14%)",
        annotation_position="top left",
    )
    _fig_y.update_xaxes(dtick=1, title_text="Año real de convocatoria (t0)")
    _fig_y.update_yaxes(range=[0, 10.8], title_text="% Procesos con protesta registrada")
    apply_plotly_theme(
        _fig_y,
        "Cobertura Anual de Etiquetas Positive-Unlabeled (2010–2026)",
        "La ausencia de protesta es observación no etiquetada (U), no garantía de regularidad administrativa",
        height=410,
    )

    mo.vstack(
        [
            mo.md("---\n## 4. Serie Mensual 2023–2026, Naturaleza Positive-Unlabeled (PU) y Maduración"),
            mo.ui.plotly(_fig_m),
            mo.ui.plotly(_fig_y),
        ]
    )
    return


@app.cell
def _(THEME, apply_plotly_theme, df_card, figs_dir, go, mo):
    scope_buyers_dropdown = mo.ui.dropdown(
        options={
            "Corpus completo (2010–2026)": "completo",
            "Ventana TFM (2023–2026)": "ventana_2023_2026",
            "Ley N.° 7021/2022 (Sep. 2023–2026)": "ley_7021",
            "Ley N.° 2051/2003 (Histórico)": "ley_2051",
        },
        value="Corpus completo (2010–2026)",
        label="Alcance para Top 15 Entidades Convocantes Públicas:",
    )

    _fig_card = go.Figure()
    _fig_card.add_bar(
        x=df_card["variable"],
        y=df_card["corpus_completo"],
        name="Corpus completo (2010–2026)",
        marker_color=THEME.slate,
        text=df_card["corpus_completo"].map(lambda v: f"{int(v):,}"),
        textposition="outside",
    )
    _fig_card.add_bar(
        x=df_card["variable"],
        y=df_card["ventana_2023_2026"],
        name="Ventana TFM (2023–2026)",
        marker_color=THEME.navy,
        text=df_card["ventana_2023_2026"].map(lambda v: f"{int(v):,}"),
        textposition="outside",
    )
    _fig_card.update_layout(barmode="group")
    _fig_card.update_yaxes(type="log", title_text="Valores únicos (escala log10)", range=[1.1, 4.7])
    apply_plotly_theme(
        _fig_card,
        "Alta Cardinalidad Nominal Comparada (Fundamento de MSU)",
        "19,054 proveedores y 376 convocantes harían inviable One-Hot Encoding (>20,000 columnas dispersas)",
        height=410,
    )

    _df_card_disp = df_card.copy()
    _df_card_disp.columns = [
        "Dimensión Nominal",
        "Atributo OCDS",
        "Corpus Completo",
        "Ley 2051/2003",
        "Ley 7021/2022",
        "Ventana 2023–2026",
    ]

    _fig10_path = figs_dir / "fig10_formula_msu.png"
    _fig10_view = mo.image(src=str(_fig10_path), width="68%") if _fig10_path.exists() else mo.md("")

    mo.vstack(
        [
            mo.md("---\n## 5. Alta Cardinalidad Nominal, Concentración Institucional y Fundamento de MSU"),
            mo.ui.plotly(_fig_card),
            mo.ui.table(_df_card_disp, selection=None, pagination=False),
            _fig10_view,
            mo.hstack([scope_buyers_dropdown], justify="start"),
        ]
    )
    return (scope_buyers_dropdown,)


@app.cell
def _(THEME, apply_plotly_theme, con, d, mo, px, scope_buyers_dropdown):
    _scope = scope_buyers_dropdown.value
    _df_buyers = d.top_buyers(con, top_n=15, scope=_scope)
    _df_plot = _df_buyers.iloc[::-1].copy()

    _fig_buyers = px.bar(
        _df_plot,
        x="procesos",
        y="etiqueta_corta",
        orientation="h",
        color="tasa_pu_pct",
        color_continuous_scale="Blues",
        text=_df_plot.apply(lambda r: f"{int(r['procesos']):,} ({r['pct_total']:.1f}% | PU: {r['tasa_pu_pct']:.1f}%)", axis=1),
        hover_data=["convocante", "con_protesta"],
        labels={
            "procesos": "Cantidad de procesos",
            "etiqueta_corta": "Entidad convocante pública",
            "tasa_pu_pct": "Tasa PU (%)",
        },
    )
    _fig_buyers.update_traces(textposition="outside", cliponaxis=False)
    _fig_buyers.update_xaxes(range=[0, max(10, float(_df_plot["procesos"].max()) * 1.38)])
    apply_plotly_theme(
        _fig_buyers,
        f"Top 15 Entidades Convocantes Públicas — {scope_buyers_dropdown.selected_key}",
        "Distribución institucional conforme al Art. 133 de la Ley N.° 7021/2022 (sin tablas nominativas de proveedores privados)",
        height=490,
    )
    mo.ui.plotly(_fig_buyers)
    return


@app.cell
def _(THEME, apply_plotly_theme, df_quantiles, df_tukey, go, mo, np):
    _df_q = df_quantiles.sort_values("anio").copy()
    _fig_box = go.Figure()
    for _row in _df_q.itertuples():
        _is_win = int(_row.anio) >= 2023
        _fig_box.add_trace(
            go.Box(
                x=[str(int(_row.anio))],
                q1=[float(_row.q25)],
                median=[float(_row.med)],
                q3=[float(_row.q75)],
                lowerfence=[float(_row.q05)],
                upperfence=[float(_row.q95)],
                name=str(int(_row.anio)),
                line=dict(color=THEME.navy if _is_win else THEME.slate, width=1.6),
                fillcolor="rgba(59, 89, 141, 0.24)" if _is_win else "rgba(100, 116, 139, 0.18)",
                showlegend=False,
                hoverinfo="y+name",
            )
        )

    _row_all = df_tukey[df_tukey["corte"] == "Corpus completo (2010–2026)"].iloc[0]
    _med_log = float(np.log10(float(_row_all["mediana"])))
    _mean_log = float(np.log10(float(_row_all["media"])))
    _ratio = float(_row_all["razon_media_mediana"])

    _fig_box.add_hline(
        y=_med_log,
        line_dash="dash",
        line_color=THEME.teal,
        annotation_text=f"Mediana global: {float(_row_all['mediana'])/1e6:.2f}M Gs.",
    )
    _fig_box.add_hline(
        y=_mean_log,
        line_dash="dot",
        line_color=THEME.amber,
        annotation_text=f"Media aritmética: {float(_row_all['media'])/1e6:.2f}M Gs. ({_ratio:.1f}× mediana)",
    )
    _fig_box.update_xaxes(title_text="Año real de convocatoria (t0)")
    _fig_box.update_yaxes(
        title_text="Monto adjudicado (Gs., escala log10)",
        tickvals=[5, 6, 7, 8, 9, 10],
        ticktext=["100K", "1M", "10M", "100M", "1,000M", "10,000M"],
        range=[5.0, 10.3],
    )
    apply_plotly_theme(
        _fig_box,
        "Asimetría Económica Extrema por Año de Convocatoria (Cuantiles Exactos P5–P95)",
        "Cálculo exacto en DuckDB sin muestreo: prohíbe usar media/DE como medida central o de imputación",
        height=440,
    )

    _df_tukey_disp = df_tukey.copy()
    for _c in ["minimo", "q1", "mediana", "q3", "iqr", "mad", "maximo", "media"]:
        _df_tukey_disp[_c] = _df_tukey_disp[_c].map(lambda v: f"{float(v):,.0f}")
    _df_tukey_disp["n"] = _df_tukey_disp["n"].map(lambda v: f"{int(v):,}")
    _df_tukey_disp["razon_media_mediana"] = _df_tukey_disp["razon_media_mediana"].map(lambda v: f"{float(v):.1f}×")
    _df_tukey_disp.columns = [
        "Corte (Adjudicaciones >0 Gs.)",
        "N",
        "Mínimo",
        "Q1 (P25)",
        "Mediana",
        "Q3 (P75)",
        "IQR",
        "MAD",
        "Máximo",
        "Media (Ref.)",
        "Distorsión Media/Mediana",
    ]

    mo.vstack(
        [
            mo.md("---\n## 6. Asimetría Económica Extrema y Estadísticos Robustos (Tukey)"),
            mo.ui.table(_df_tukey_disp, selection=None, pagination=False),
            mo.ui.plotly(_fig_box),
        ]
    )
    return


@app.cell
def _(df_manifest, mo):
    _fig_options = {
        f"{r['Figura']} — {r['Descripcion']}": r["Ruta"]
        for _, r in df_manifest.iterrows()
    }
    _first_key = next(iter(_fig_options)) if _fig_options else None
    figure_preview_selector = mo.ui.dropdown(
        options=_fig_options,
        value=_first_key,
        label="Previsualizar figura exportada (220 DPI):",
    )

    mo.vstack(
        [
            mo.md("---\n## 7. Centro de Reproducibilidad y Galería de Figuras del Informe (`fig01`–`fig11`)"),
            mo.ui.table(
                df_manifest[["Figura", "Archivo", "Descripcion", "Estado", "Tamaño (KB)"]],
                selection=None,
                pagination=False,
            ),
            mo.hstack([figure_preview_selector], justify="start"),
        ]
    )
    return (figure_preview_selector,)


@app.cell
def _(figure_preview_selector, mo):
    mo.stop(not figure_preview_selector.value, mo.md("No hay figuras disponibles."))
    mo.image(src=figure_preview_selector.value, width="92%")
    return


if __name__ == "__main__":
    app.run()
