import marimo

__generated_with = "0.26.0"
app = marimo.App(
    width="full",
    app_title="EDA Servicios Individuales OCDS (DNCP)",
)


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import plotly.express as px
    from tfm_dncp.config import config
    from tfm_dncp.eda.disponibilidad import BREAK_DATE, connect_readonly
    from tfm_dncp.eda.quality_profiler import QualityProfiler
    from tfm_dncp.eda.quality_profiler import _quote_ident as quote_ident
    from tfm_dncp.eda.visualizaciones import THEME, apply_plotly_theme

    con = connect_readonly(
        config.db_servicios_path,
        memory_limit=config.duckdb_memory_limit,
        threads=config.duckdb_threads,
        temp_dir=config.duckdb_tmp_dir,
    )
    profiler = QualityProfiler(con)
    return (
        BREAK_DATE,
        THEME,
        apply_plotly_theme,
        con,
        mo,
        profiler,
        px,
        quote_ident,
    )


@app.cell
def _(mo):
    mo.md(r"""
    # Análisis Exploratorio de Datos (EDA): 6 Servicios Individuales OCDS (DNCP)

    **Proyecto:** TFM — Evaluación de MSU para seleccionar características orientadas a priorizar señales de riesgo en contratación pública paraguaya (2023–2026)
    **Autor:** Richard D. Jiménez-R. (MIAyCD - FP-UNA) · **Orientador:** Prof. Dr. Gustavo Daniel Sosa Cabrera

    ---
    ### Alcance y Optimización Técnica
    Exploración diagnóstica sobre `dncp_ocds_servicios.duckdb` (`68` tablas base en `6` etapas OCDS y `4` vistas Silver tipificadas) mediante perfilado SQL en **una sola pasada por tabla** (`QualityProfiler`), clasificación de ausencia (`MCAR / MAR / MNAR`), detección de centinelas y contraste entre año de archivo (`anho_cohorte`) y fecha real del evento bajo **Ley N.° 2051/2003 vs. Ley N.° 7021/2022**.
    """)


@app.cell
def _(THEME, apply_plotly_theme, mo, profiler, px):
    df_overview = profiler.profile_database_overview(exclude_views=True)
    _total_tablas = int(df_overview["Tablas"].sum()) if not df_overview.empty else 0
    _total_vistas = int(df_overview["Vistas Silver"].sum()) if not df_overview.empty else 0
    _total_filas = int(df_overview["Total Filas"].sum()) if not df_overview.empty else 0

    _kpi1 = mo.stat(label="Etapas OCDS", value=f"{len(df_overview)}", caption="Esquemas relacionales independientes")
    _kpi2 = mo.stat(label="Tablas Base / Vistas", value=f"{_total_tablas} / {_total_vistas}", caption="Capa Bronce + Capa Plata tipificada")
    _kpi3 = mo.stat(label="Registros Consolidados", value=f"{_total_filas:,}", caption="915 archivos CSV ingestados")
    _kpi4 = mo.stat(label="Modo de Acceso", value="read_only", caption="DuckDB 2.0.1 columnar")

    _df_plot = df_overview.sort_values("Total Filas", ascending=True).copy()
    _df_plot["Millones"] = (_df_plot["Total Filas"] / 1e6).round(2)
    _fig_overview = px.bar(
        _df_plot,
        x="Millones",
        y="Esquema",
        orientation="h",
        text=_df_plot.apply(lambda r: f"{r['Total Filas']:,} ({int(r['Tablas'])} tablas)", axis=1),
        color_discrete_sequence=[THEME.navy],
        labels={"Millones": "Millones de registros", "Esquema": "Servicio / Etapa OCDS"},
    )
    _fig_overview.update_traces(textposition="outside", cliponaxis=False)
    _fig_overview.update_xaxes(range=[0, max(1.0, float(_df_plot["Millones"].max()) * 1.32)])
    apply_plotly_theme(
        _fig_overview,
        "Panorama por Etapa OCDS en dncp_ocds_servicios.duckdb",
        "Volumen total de registros y cantidad de tablas relacionales por servicio individual",
        height=340,
    )

    mo.vstack(
        [
            mo.md("## 1. Panorama Ejecutivo de los 6 Servicios OCDS"),
            mo.hstack([_kpi1, _kpi2, _kpi3, _kpi4], justify="space-around"),
            mo.ui.plotly(_fig_overview),
            mo.ui.table(df_overview, selection=None, pagination=False),
        ]
    )


@app.cell
def _(con, mo):
    schemas = [
        _r[0]
        for _r in con.execute(
            """
            SELECT DISTINCT table_schema
            FROM information_schema.tables
            WHERE table_schema NOT IN ('information_schema', 'pg_catalog', 'main')
              AND table_type = 'BASE TABLE'
            ORDER BY table_schema;
            """
        ).fetchall()
    ]

    schema_dropdown = mo.ui.dropdown(
        options=schemas,
        value="convocatorias" if "convocatorias" in schemas else schemas[0],
        label="Seleccionar Etapa / Servicio OCDS:",
    )
    return (schema_dropdown,)


@app.cell
def _(con, mo, schema_dropdown):
    mo.stop(schema_dropdown.value is None, mo.md("Seleccione un esquema."))

    tables = [
        _r[0]
        for _r in con.execute(
            """
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = ? AND table_type = 'BASE TABLE'
            ORDER BY table_name;
            """,
            [schema_dropdown.value],
        ).fetchall()
    ]

    _default_table = "records" if "records" in tables else ("ten_items" if "ten_items" in tables else tables[0])
    table_dropdown = mo.ui.dropdown(
        options=tables,
        value=_default_table,
        label="Seleccionar Tabla Relacional:",
    )

    mo.vstack(
        [
            mo.md("---\n## 2. Explorador Diagnóstico por Tabla (Una Sola Pasada SQL)"),
            mo.hstack([schema_dropdown, table_dropdown], justify="start", gap=2),
        ]
    )
    return (table_dropdown,)


@app.cell
def _(con, mo, profiler, quote_ident, schema_dropdown, table_dropdown):
    mo.stop(table_dropdown.value is None, mo.md("Seleccione una tabla."))

    _q_schema = quote_ident(schema_dropdown.value)
    _q_table = quote_ident(table_dropdown.value)
    row_count = int(con.execute(f"SELECT COUNT(*) FROM {_q_schema}.{_q_table};").fetchone()[0])
    df_perfil = profiler.profile_table_columns(schema_dropdown.value, table_dropdown.value)

    _col_count = len(df_perfil)
    _avg_comp = round(float(df_perfil["Completitud %"].mean()), 2) if not df_perfil.empty else 0.0
    _total_sent = int(df_perfil["Centinelas"].sum()) if not df_perfil.empty else 0
    _high_card = int((df_perfil["Nivel Cardinalidad"] == "Alta (>200)").sum()) if not df_perfil.empty else 0

    _st1 = mo.stat(label="Total Registros", value=f"{row_count:,}", caption=f"{schema_dropdown.value}.{table_dropdown.value}")
    _st2 = mo.stat(label="Completitud Media", value=f"{_avg_comp:.1f}%", caption=f"{_col_count} columnas evaluadas")
    _st3 = mo.stat(label="Centinelas Detectados", value=f"{_total_sent:,}", caption="Valores NA / -1 / vacíos")
    _st4 = mo.stat(label="Alta Cardinalidad (>200)", value=f"{_high_card}", caption="Candidatas a análisis MSU")

    mo.hstack([_st1, _st2, _st3, _st4], justify="space-around")
    return (df_perfil,)


@app.cell
def _(
    THEME,
    apply_plotly_theme,
    df_perfil,
    mo,
    px,
    schema_dropdown,
    table_dropdown,
):
    mo.stop(df_perfil.empty, mo.md("La tabla seleccionada no contiene registros."))

    _df_sorted = df_perfil.sort_values("Completitud %", ascending=True).tail(25)
    _color_map = {
        "Completo (0% Nulos)": THEME.teal,
        "MCAR Probable (<5%)": THEME.navy,
        "MAR / Dependiente (5-50%)": THEME.amber,
        "MNAR / Estructural (>50%)": THEME.crimson,
    }
    _fig_comp = px.bar(
        _df_sorted,
        x="Completitud %",
        y="Columna",
        orientation="h",
        color="Diagnóstico Ausencia",
        color_discrete_map=_color_map,
        hover_data=["Valores Únicos", "Centinelas", "Nivel Cardinalidad"],
        labels={"Completitud %": "Completitud (%)", "Columna": "Atributo OCDS"},
    )
    _fig_comp.update_xaxes(range=[0, 108])
    apply_plotly_theme(
        _fig_comp,
        f"Perfil de Completitud y Patrón de Ausencia — {schema_dropdown.value}.{table_dropdown.value}",
        "Clasificación heurística MCAR / MAR / MNAR en una sola pasada SQL (hasta 25 columnas)",
        height=max(340, min(680, 120 + len(_df_sorted) * 20)),
    )

    mo.vstack(
        [
            mo.ui.plotly(_fig_comp),
            mo.ui.table(df_perfil, selection=None, pagination=True, page_size=12),
        ]
    )


@app.cell
def _(
    BREAK_DATE,
    THEME,
    apply_plotly_theme,
    con,
    mo,
    px,
    quote_ident,
    schema_dropdown,
    table_dropdown,
):
    _q_schema = quote_ident(schema_dropdown.value)
    _q_table = quote_ident(table_dropdown.value)

    _df_cohortes = con.execute(
        f"""
        SELECT
            CAST(anho_cohorte AS INT) AS anho_cohorte,
            COUNT(*) AS registros
        FROM {_q_schema}.{_q_table}
        WHERE anho_cohorte IS NOT NULL
        GROUP BY 1
        ORDER BY 1;
        """
    ).df()

    _fig_cohorte = px.bar(
        _df_cohortes,
        x="anho_cohorte",
        y="registros",
        color_discrete_sequence=[THEME.slate],
        labels={"anho_cohorte": "Año de archivo CSV (anho_cohorte)", "registros": "Registros"},
        text_auto=",.0f",
    )
    _fig_cohorte.update_traces(textposition="outside", cliponaxis=False)
    apply_plotly_theme(
        _fig_cohorte,
        f"Distribución por Año de Archivo CSV — {schema_dropdown.value}.{table_dropdown.value}",
        "Nota metodológica: anho_cohorte refleja la fecha de compilación CSV, no la fecha real de convocatoria (t0)",
        height=390,
    )

    # Si la etapa tiene vista Silver tipificada con fecha real del evento, contrastar por régimen legal
    _silver_date_views = {
        "convocatorias": ("v_records_tipificados", "tender_start_date", "Fecha de inicio de convocatoria"),
        "adjudicaciones": ("v_awards_tipificados", "award_date", "Fecha de adjudicación"),
        "contratos": ("v_contracts_tipificados", "date_signed", "Fecha de firma de contrato"),
    }
    _extra_blocks = []
    if schema_dropdown.value in _silver_date_views:
        _view_name, _date_col, _date_label = _silver_date_views[schema_dropdown.value]
        _df_real = con.execute(
            f"""
            SELECT
                YEAR({_date_col}) AS anio_evento,
                CASE
                    WHEN {_date_col} < TIMESTAMP '{BREAK_DATE.isoformat()} 00:00:00'
                        THEN 'Ley 2051/2003 (Histórico)'
                    ELSE 'Ley 7021/2022 (Vigente desde sep. 2023)'
                END AS Regimen,
                COUNT(*) AS registros
            FROM {_q_schema}.{_view_name}
            WHERE {_date_col} IS NOT NULL
              AND YEAR({_date_col}) BETWEEN 2010 AND 2026
            GROUP BY 1, 2
            ORDER BY 1, 2;
            """
        ).df()

        if not _df_real.empty:
            _fig_real = px.bar(
                _df_real,
                x="anio_evento",
                y="registros",
                color="Regimen",
                color_discrete_map={
                    "Ley 2051/2003 (Histórico)": THEME.slate,
                    "Ley 7021/2022 (Vigente desde sep. 2023)": THEME.teal,
                },
                labels={"anio_evento": f"Año real ({_date_label})", "registros": "Registros"},
            )
            apply_plotly_theme(
                _fig_real,
                f"Contraste por Fecha Real de Evento ({_date_label}) — Vista Silver {schema_dropdown.value}.{_view_name}",
                "Separación efectiva de regímenes jurídicos desde septiembre de 2023 (Decreto N.° 9823/2023)",
                height=400,
            )
            _extra_blocks.append(mo.ui.plotly(_fig_real))

    _callout = mo.callout(
        mo.md(
            "**Advertencia anti-fuga:** En OCDS, `anho_cohorte` corresponde al año del volcado CSV (`compiledRelease/date`). "
            "Para cortes experimentales y comparación **Ley 2051/2003 vs. Ley 7021/2022** se utiliza la fecha real de convocatoria $t_0$ "
            "en el corpus consolidado (`02_eda_licitaciones_completo.py`)."
        ),
        kind="info",
    )

    mo.vstack(
        [
            mo.md("---\n## 3. Dinámica Temporal: Año de Archivo vs. Fecha Real del Evento"),
            _callout,
            mo.ui.plotly(_fig_cohorte),
            *_extra_blocks,
        ]
    )


@app.cell
def _(con, mo, quote_ident, schema_dropdown, table_dropdown):
    _q_schema = quote_ident(schema_dropdown.value)
    _q_table = quote_ident(table_dropdown.value)
    _df_muestra = con.execute(f"SELECT * FROM {_q_schema}.{_q_table} LIMIT 15;").df()

    mo.vstack(
        [
            mo.md("---\n## 4. Muestra de Inspección en Bruto (15 Filas)"),
            mo.ui.table(_df_muestra, selection=None, pagination=True, page_size=5),
        ]
    )


if __name__ == "__main__":
    app.run()
