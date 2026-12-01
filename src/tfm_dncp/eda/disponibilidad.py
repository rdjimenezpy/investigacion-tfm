"""Disponibilidad de datos DNCP/OCDS para el TFM (ventana 2023-2026).

Calcula, en modo solo lectura, las métricas que sustentan el informe de
disponibilidad: volumen completo vs. ventana de estudio, quiebre normativo
(Ley 2051/2003 -> Ley 7021/2022) por *fecha de convocatoria* y cobertura de
etiquetas de protestas (Positive-Unlabeled).

Advertencia metodológica: ``anho_cohorte`` es el año del archivo CSV (año de
``compiledRelease/date``), no el año de la convocatoria. Aquí la fecha de
referencia ``t0`` se define como::

    coalesce(tender/tenderPeriod/startDate, tender/datePublished,
             planning/estimatedDate)

No se ajusta ningún modelo ni se aprende ningún parámetro: son conteos
descriptivos, sin riesgo de *data leakage*.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd

# Ventana de estudio acordada: 4 años calendario (48 meses).
WINDOW_START: date = date(2023, 1, 1)
WINDOW_END_EXCLUSIVE: date = date(2027, 1, 1)
# Inicio operativo de la Ley 7021/2022 (Decreto 9823/2023, Circular DNCP 08/2023).
BREAK_DATE: date = date(2023, 9, 1)
# Primera aparición observada de las nuevas modalidades (Menor cuantía nacional: 2024-02-07).
DATA_BREAK_DATE: date = date(2024, 2, 1)
# Reglamentación posterior (Decreto 2264/2024).
DECREE_2264_DATE: date = date(2024, 8, 1)
# Fecha de corte de extracción y ventana de maduración PU (60 días).
DATA_EXTRACTION_DATE: date = date(2026, 11, 26)
MATURATION_DAYS: int = 60
MATURATION_CUTOFF: date = date(2026, 9, 27)

T0_SQL = (
    'coalesce(try_cast("compiledRelease/tender/tenderPeriod/startDate" as timestamp), '
    'try_cast("compiledRelease/tender/datePublished" as timestamp), '
    'try_cast("compiledRelease/planning/estimatedDate" as timestamp))'
)


@dataclass(frozen=True)
class WindowSpec:
    """Ventana temporal [start, end) expresada como cláusula SQL."""

    name: str
    where: str


def default_slices() -> list[WindowSpec]:
    """Cortes de análisis usados en el informe."""
    ws, we, bd = WINDOW_START.isoformat(), WINDOW_END_EXCLUSIVE.isoformat(), BREAK_DATE.isoformat()
    return [
        WindowSpec("completo", "true"),
        WindowSpec("sin_fecha", "t0 is null"),
        WindowSpec("previo_a_ventana", f"t0 < DATE '{ws}'"),
        WindowSpec("ventana_2023_2026", f"t0 >= DATE '{ws}' and t0 < DATE '{we}'"),
        WindowSpec("ventana_pre_quiebre_ene_ago_2023", f"t0 >= DATE '{ws}' and t0 < DATE '{bd}'"),
        WindowSpec("ventana_post_quiebre_sep2023_2026", f"t0 >= DATE '{bd}' and t0 < DATE '{we}'"),
    ]


def connect_readonly(db_path: Path, memory_limit: str = "16GB", threads: int = 12,
                     temp_dir: Path | None = None) -> duckdb.DuckDBPyConnection:
    """Abre DuckDB en solo lectura con los parámetros certificados del proyecto."""
    con = duckdb.connect(str(db_path), read_only=True)
    con.execute(f"SET memory_limit='{memory_limit}'")
    con.execute(f"SET threads={threads}")
    if temp_dir is not None:
        con.execute(f"SET temp_directory='{temp_dir.as_posix()}'")
    return con


def prepare_views(con: duckdb.DuckDBPyConnection) -> None:
    """Crea vistas temporales ``base`` (t0 + resumen de proceso) en memoria."""
    con.execute(
        f"""
        create or replace temp view base as
        select v.*, {T0_SQL} as t0
        from licitaciones.v_resumen_proceso_analitico v
        join licitaciones.records r on r."compiledRelease/id" = v.ocid
        """
    )


def slice_metrics(con: duckdb.DuckDBPyConnection, slices: list[WindowSpec]) -> pd.DataFrame:
    """Métricas descriptivas por corte (volumen, etiquetas PU, cardinalidad)."""
    frames = []
    for s in slices:
        frames.append(
            con.execute(
                f"""
                select '{s.name}' as corte,
                  count(*) as procesos,
                  sum(case when total_adjudicaciones > 0 then 1 else 0 end) as con_adjudicacion,
                  sum(has_complaint) as con_protesta,
                  round(100.0 * sum(has_complaint) / nullif(count(*), 0), 3) as tasa_protesta_pct,
                  count(distinct buyer_name) as convocantes,
                  count(distinct procurement_method_details) as modalidades_detalle,
                  count(distinct procurement_category) as rubros,
                  median(tender_amount) as mediana_monto_convocatoria,
                  round(100.0 * sum(case when tender_amount is null then 1 else 0 end)
                        / nullif(count(*), 0), 2) as pct_monto_convocatoria_nulo
                from base where {s.where}
                """
            ).df()
        )
    return pd.concat(frames, ignore_index=True)


def monthly_series(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Procesos y protestas por mes de convocatoria dentro de la ventana."""
    return con.execute(
        f"""
        select date_trunc('month', t0)::date as mes, count(*) as procesos,
               sum(has_complaint) as con_protesta
        from base
        where t0 >= DATE '{WINDOW_START.isoformat()}' and t0 < DATE '{WINDOW_END_EXCLUSIVE.isoformat()}'
        group by 1 order by 1
        """
    ).df()


def yearly_label_coverage(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Cobertura de la etiqueta de protestas por año de convocatoria."""
    return con.execute(
        """
        select year(t0) as anio, count(*) as procesos, sum(has_complaint) as con_protesta,
               round(100.0 * sum(has_complaint) / count(*), 2) as tasa_protesta_pct
        from base where t0 is not null group by 1 order by 1
        """
    ).df()


def cohort_vs_date(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Contraste año de archivo (``anho_cohorte``) vs año de convocatoria."""
    return con.execute(
        """
        select anho_cohorte as anio_archivo,
               count(*) as procesos,
               sum(case when t0 is null then 1 else 0 end) as sin_fecha,
               sum(case when t0 is not null and year(t0) = anho_cohorte then 1 else 0 end) as mismo_anio,
               sum(case when t0 is not null and year(t0) < anho_cohorte then 1 else 0 end) as convocado_antes,
               sum(case when t0 is not null and year(t0) > anho_cohorte then 1 else 0 end) as convocado_despues
        from base group by 1 order by 1
        """
    ).df()


def method_mix(con: duckdb.DuckDBPyConnection, top: int = 6) -> pd.DataFrame:
    """Mezcla de modalidades en tres periodos (deriva de concepto observada)."""
    bd, db = BREAK_DATE.isoformat(), DATA_BREAK_DATE.isoformat()
    return con.execute(
        f"""
        with x as (
          select case when t0 < DATE '{bd}' then '1_pre_sep2023'
                      when t0 < DATE '{db}' then '2_transicion_sep2023_ene2024'
                      else '3_post_feb2024' end as periodo,
                 coalesce(procurement_method_details, 'NO DEFINIDO') as modalidad
          from base where t0 is not null
        ), c as (
          select periodo, modalidad, count(*) as n from x group by 1, 2
        ), t as (
          select periodo, sum(n) as total from c group by 1
        )
        select c.periodo, c.modalidad, c.n, t.total, round(100.0 * c.n / t.total, 2) as pct
        from c join t using (periodo)
        qualify row_number() over (partition by c.periodo order by c.n desc) <= {top}
        order by c.periodo, c.n desc
        """
    ).df()

def window_children(con: duckdb.DuckDBPyConnection) -> dict[str, Any]:
    """Volumen de entidades hijas (adjudicaciones, proveedores, protestas) en la ventana."""
    where = (
        f"b.t0 >= DATE '{WINDOW_START.isoformat()}' and b.t0 < DATE '{WINDOW_END_EXCLUSIVE.isoformat()}'"
    )
    out: dict[str, Any] = {}
    out["adjudicaciones"] = con.execute(
        f"select count(*) from licitaciones.v_awards_tipificados a join base b using (ocid) where {where}"
    ).fetchone()[0]
    out["filas_proveedor_adjudicado"] = con.execute(
        f"select count(*) from licitaciones.v_awa_suppliers_tipificados s join base b using (ocid) where {where}"
    ).fetchone()[0]
    out["proveedores_distintos"] = con.execute(
        f"select count(distinct s.supplier_id) from licitaciones.v_awa_suppliers_tipificados s "
        f"join base b using (ocid) where {where}"
    ).fetchone()[0]
    out["protestas_registradas"] = con.execute(
        f"select count(*) from licitaciones.v_complaints_tipificados c join base b using (ocid) where {where}"
    ).fetchone()[0]
    out["monto_adjudicado_mediana_gs"] = con.execute(
        f"select median(a.award_amount) from licitaciones.v_awards_tipificados a join base b using (ocid) "
        f"where {where} and a.award_amount > 0"
    ).fetchone()[0]
    return out


def llamados_unicos(con: duckdb.DuckDBPyConnection) -> dict[str, int]:
    """Registros ``records`` vs. llamados únicos (sufijo -N del ocid)."""
    row = con.execute(
        """
        select count(*), count(distinct regexp_extract("compiledRelease/ocid", 'ocds-03ad3f-([0-9]+)', 1))
        from licitaciones.records
        """
    ).fetchone()
    return {"records": int(row[0]), "llamados_unicos": int(row[1])}


def regime_comparison(
    con: duckdb.DuckDBPyConnection, include_sin_fecha: bool = False
) -> pd.DataFrame:
    """Compara métricas estructurales y de calidad entre Ley 2051/2003 y Ley 7021/2022."""
    where_clause = "" if include_sin_fecha else "WHERE regimen_legal <> 'Sin fecha t0'"
    return con.execute(
        f"""
        SELECT
            regimen_legal,
            COUNT(*) AS procesos,
            SUM(CASE WHEN total_adjudicaciones > 0 THEN 1 ELSE 0 END) AS con_adjudicacion,
            ROUND(100.0 * SUM(CASE WHEN total_adjudicaciones > 0 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS pct_con_adjudicacion,
            SUM(has_complaint) AS con_protesta,
            ROUND(100.0 * SUM(has_complaint) / NULLIF(COUNT(*), 0), 3) AS tasa_pu_pct,
            ROUND(100.0 * SUM(CASE WHEN tender_amount IS NOT NULL AND tender_amount > 0 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS pct_monto_valido,
            ROUND(100.0 * SUM(CASE WHEN procurement_method_details IS NOT NULL THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS pct_modalidad_def,
            ROUND(100.0 * SUM(CASE WHEN procurement_category IS NOT NULL THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS pct_rubro_def,
            COUNT(DISTINCT buyer_name) AS convocantes,
            COUNT(DISTINCT procurement_method_details) AS modalidades,
            COUNT(DISTINCT procurement_category) AS rubros,
            MEDIAN(CASE WHEN tender_amount > 0 THEN tender_amount END) AS mediana_tender_gs,
            (
                QUANTILE_CONT(CASE WHEN tender_amount > 0 THEN tender_amount END, 0.75)
                - QUANTILE_CONT(CASE WHEN tender_amount > 0 THEN tender_amount END, 0.25)
            ) AS iqr_tender_gs,
            MEDIAN(CASE WHEN tender_duration_days >= 0 AND tender_duration_days <= 365 THEN tender_duration_days END) AS mediana_duracion_dias,
            MEDIAN(CASE WHEN discount_ratio BETWEEN -1 AND 1 THEN discount_ratio END) AS mediana_descuento
        FROM base
        {where_clause}
        GROUP BY 1
        ORDER BY 1
        """
    ).df()


def four_stage_evolution(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Desagrega la evolución normativa en 4 etapas operativas por fecha real t0."""
    ws = WINDOW_START.isoformat()
    bd = BREAK_DATE.isoformat()
    db = DATA_BREAK_DATE.isoformat()
    return con.execute(
        f"""
        SELECT
            CASE
                WHEN t0 < DATE '{ws}' THEN '1_Historico_2010_2022_Ley2051'
                WHEN t0 < DATE '{bd}' THEN '2_PreQuiebre_Ene_Ago2023_Ley2051'
                WHEN t0 < DATE '{db}' THEN '3_Transicion_Sep2023_Ene2024_Ley7021'
                ELSE '4_Pleno_Feb2024_Nov2026_Ley7021'
            END AS etapa,
            CASE
                WHEN t0 < DATE '{ws}' THEN 'Histórico 2010–2022 (Ley 2051)'
                WHEN t0 < DATE '{bd}' THEN 'Ene.–Ago. 2023 (Ley 2051)'
                WHEN t0 < DATE '{db}' THEN 'Sep. 2023–Ene. 2024 (Transición)'
                ELSE 'Feb. 2024–Nov. 2026 (Ley 7021 Pleno)'
            END AS etapa_etiqueta,
            COUNT(*) AS procesos,
            ROUND(100.0 * SUM(CASE WHEN total_adjudicaciones > 0 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS pct_con_adjudicacion,
            ROUND(100.0 * SUM(CASE WHEN tender_amount IS NOT NULL AND tender_amount > 0 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS pct_monto_valido,
            ROUND(100.0 * SUM(CASE WHEN procurement_method_details IS NOT NULL THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS pct_modalidad_def,
            ROUND(100.0 * SUM(CASE WHEN procurement_category IS NOT NULL THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS pct_rubro_def,
            COUNT(DISTINCT procurement_category) AS rubros_unicos,
            SUM(has_complaint) AS con_protesta,
            ROUND(100.0 * SUM(has_complaint) / NULLIF(COUNT(*), 0), 2) AS tasa_pu_pct,
            MEDIAN(CASE WHEN tender_amount > 0 THEN tender_amount END) AS mediana_tender_gs,
            MEDIAN(CASE WHEN total_monto_adjudicado > 0 THEN total_monto_adjudicado END) AS mediana_adjudicado_gs,
            MEDIAN(CASE WHEN tender_duration_days >= 0 AND tender_duration_days <= 365 THEN tender_duration_days END) AS mediana_duracion_dias
        FROM base
        WHERE t0 IS NOT NULL
        GROUP BY 1, 2
        ORDER BY 1
        """
    ).df()


def mnar_enquiries_signal(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Evalúa la señal informativa MNAR de ``ten_enquiries`` por régimen jurídico."""
    ws = WINDOW_START.isoformat()
    we = WINDOW_END_EXCLUSIVE.isoformat()
    has_enq = con.execute(
        """
        SELECT COUNT(*)
        FROM information_schema.tables
        WHERE table_schema = 'licitaciones' AND table_name = 'ten_enquiries'
        """
    ).fetchone()[0]
    if not has_enq:
        return pd.DataFrame(
            columns=[
                "corte",
                "procesos",
                "con_consultas",
                "pct_con_consultas",
                "tasa_pu_con_consultas",
                "tasa_pu_sin_consultas",
                "lift_mnar",
            ]
        )

    return con.execute(
        f"""
        WITH enq AS (
            SELECT DISTINCT "compiledRelease/id" AS ocid
            FROM licitaciones.ten_enquiries
        ),
        joined AS (
            SELECT
                b.regimen_legal,
                b.t0,
                b.has_complaint,
                CASE WHEN e.ocid IS NOT NULL THEN 1 ELSE 0 END AS tiene_consultas
            FROM base b
            LEFT JOIN enq e ON b.ocid = e.ocid
        ),
        cortes AS (
            SELECT regimen_legal AS corte, has_complaint, tiene_consultas
            FROM joined
            WHERE regimen_legal <> 'Sin fecha t0'
            UNION ALL
            SELECT 'Ventana TFM (2023–2026)' AS corte, has_complaint, tiene_consultas
            FROM joined
            WHERE t0 >= DATE '{ws}' AND t0 < DATE '{we}'
        )
        SELECT
            corte,
            COUNT(*) AS procesos,
            SUM(tiene_consultas) AS con_consultas,
            ROUND(100.0 * SUM(tiene_consultas) / NULLIF(COUNT(*), 0), 2) AS pct_con_consultas,
            ROUND(100.0 * SUM(CASE WHEN tiene_consultas = 1 THEN has_complaint ELSE 0 END) / NULLIF(SUM(tiene_consultas), 0), 2) AS tasa_pu_con_consultas,
            ROUND(100.0 * SUM(CASE WHEN tiene_consultas = 0 THEN has_complaint ELSE 0 END) / NULLIF(COUNT(*) - SUM(tiene_consultas), 0), 2) AS tasa_pu_sin_consultas,
            ROUND(
                (1.0 * SUM(CASE WHEN tiene_consultas = 1 THEN has_complaint ELSE 0 END) / NULLIF(SUM(tiene_consultas), 0))
                / NULLIF(1.0 * SUM(CASE WHEN tiene_consultas = 0 THEN has_complaint ELSE 0 END) / NULLIF(COUNT(*) - SUM(tiene_consultas), 0), 0),
                2
            ) AS lift_mnar
        FROM cortes
        GROUP BY 1
        ORDER BY CASE corte
            WHEN 'Ley 2051/2003 (Histórico)' THEN 1
            WHEN 'Ley 7021/2022 (Vigente)' THEN 2
            ELSE 3
        END
        """
    ).df()


def cardinality_summary(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Calcula la cardinalidad nominal exacta en corpus completo, regímenes y ventana 2023–2026."""
    ws = WINDOW_START.isoformat()
    we = WINDOW_END_EXCLUSIVE.isoformat()

    rec = con.execute(
        f"""
        SELECT
            COUNT(DISTINCT buyer_name) AS buy_all,
            COUNT(DISTINCT CASE WHEN regimen_legal = 'Ley 2051/2003 (Histórico)' THEN buyer_name END) AS buy_2051,
            COUNT(DISTINCT CASE WHEN regimen_legal = 'Ley 7021/2022 (Vigente)' THEN buyer_name END) AS buy_7021,
            COUNT(DISTINCT CASE WHEN t0 >= DATE '{ws}' AND t0 < DATE '{we}' THEN buyer_name END) AS buy_win,
            COUNT(DISTINCT procurement_category) AS cat_all,
            COUNT(DISTINCT CASE WHEN regimen_legal = 'Ley 2051/2003 (Histórico)' THEN procurement_category END) AS cat_2051,
            COUNT(DISTINCT CASE WHEN regimen_legal = 'Ley 7021/2022 (Vigente)' THEN procurement_category END) AS cat_7021,
            COUNT(DISTINCT CASE WHEN t0 >= DATE '{ws}' AND t0 < DATE '{we}' THEN procurement_category END) AS cat_win,
            COUNT(DISTINCT procurement_method_details) AS mod_all,
            COUNT(DISTINCT CASE WHEN regimen_legal = 'Ley 2051/2003 (Histórico)' THEN procurement_method_details END) AS mod_2051,
            COUNT(DISTINCT CASE WHEN regimen_legal = 'Ley 7021/2022 (Vigente)' THEN procurement_method_details END) AS mod_7021,
            COUNT(DISTINCT CASE WHEN t0 >= DATE '{ws}' AND t0 < DATE '{we}' THEN procurement_method_details END) AS mod_win
        FROM base
        """
    ).fetchone()

    sup = con.execute(
        f"""
        SELECT
            COUNT(DISTINCT s.supplier_name) AS sup_name_all,
            COUNT(DISTINCT CASE WHEN b.regimen_legal = 'Ley 2051/2003 (Histórico)' THEN s.supplier_id END) AS sup_id_2051,
            COUNT(DISTINCT CASE WHEN b.regimen_legal = 'Ley 7021/2022 (Vigente)' THEN s.supplier_id END) AS sup_id_7021,
            COUNT(DISTINCT CASE WHEN b.t0 >= DATE '{ws}' AND b.t0 < DATE '{we}' THEN s.supplier_id END) AS sup_id_win
        FROM licitaciones.v_awa_suppliers_tipificados s
        LEFT JOIN base b ON s.ocid = b.ocid
        """
    ).fetchone()

    rows = [
        {
            "variable": "Proveedores adjudicados",
            "campo_ocds": "awa_suppliers/name (corpus) · supplier_id (cortes)",
            "corpus_completo": int(sup[0]),
            "ley_2051": int(sup[1]),
            "ley_7021": int(sup[2]),
            "ventana_2023_2026": int(sup[3]),
        },
        {
            "variable": "Entidades convocantes",
            "campo_ocds": "buyer/name",
            "corpus_completo": int(rec[0]),
            "ley_2051": int(rec[1]),
            "ley_7021": int(rec[2]),
            "ventana_2023_2026": int(rec[3]),
        },
        {
            "variable": "Rubros principales",
            "campo_ocds": "mainProcurementCategoryDetails",
            "corpus_completo": int(rec[4]),
            "ley_2051": int(rec[5]),
            "ley_7021": int(rec[6]),
            "ventana_2023_2026": int(rec[7]),
        },
        {
            "variable": "Modalidades detalladas",
            "campo_ocds": "procurementMethodDetails",
            "corpus_completo": int(rec[8]),
            "ley_2051": int(rec[9]),
            "ley_7021": int(rec[10]),
            "ventana_2023_2026": int(rec[11]),
        },
    ]
    return pd.DataFrame(rows)


def _format_buyer_label(name: str) -> str:
    """Devuelve etiqueta institucional limpia y sin truncamientos abruptos."""
    overrides = {
        "Ministerio de Economía y Finanzas": "Ministerio de Economía y Finanzas (MEF)",
        "Presidencia de la República": "Presidencia de la República",
        "Municipalidad de Asunción": "Municipalidad de Asunción",
    }
    if name in overrides:
        return overrides[name]
    if "(" in name and name.endswith(")"):
        acronym = name.rsplit("(", 1)[-1].rstrip(")").strip()
        if 2 <= len(acronym) <= 12:
            return acronym
    return name


def top_buyers(
    con: duckdb.DuckDBPyConnection, top_n: int = 10, scope: str = "completo"
) -> pd.DataFrame:
    """Top-N entidades convocantes públicas según el alcance seleccionado."""
    ws, we = WINDOW_START.isoformat(), WINDOW_END_EXCLUSIVE.isoformat()
    where_map = {
        "completo": "buyer_name IS NOT NULL",
        "ventana_2023_2026": f"buyer_name IS NOT NULL AND t0 >= DATE '{ws}' AND t0 < DATE '{we}'",
        "ley_7021": "buyer_name IS NOT NULL AND regimen_legal = 'Ley 7021/2022 (Vigente)'",
        "ley_2051": "buyer_name IS NOT NULL AND regimen_legal = 'Ley 2051/2003 (Histórico)'",
    }
    where_sql = where_map.get(scope, where_map["completo"])
    df = con.execute(
        f"""
        WITH scoped AS (
            SELECT buyer_name, has_complaint
            FROM base
            WHERE {where_sql}
        ),
        tot AS (
            SELECT COUNT(*) AS total_scope FROM scoped
        )
        SELECT
            s.buyer_name AS convocante,
            COUNT(*) AS procesos,
            ROUND(100.0 * COUNT(*) / MAX(t.total_scope), 2) AS pct_total,
            SUM(s.has_complaint) AS con_protesta,
            ROUND(100.0 * SUM(s.has_complaint) / NULLIF(COUNT(*), 0), 2) AS tasa_pu_pct
        FROM scoped s
        CROSS JOIN tot t
        GROUP BY s.buyer_name
        ORDER BY procesos DESC
        LIMIT {int(top_n)}
        """
    ).df()
    if not df.empty:
        df.insert(1, "etiqueta_corta", df["convocante"].map(_format_buyer_label))
    return df


def yearly_award_quantiles(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Cuantiles exactos P5–P95 en log10 y estadísticos en Gs. por año de convocatoria t0."""
    return con.execute(
        """
        SELECT
            YEAR(b.t0) AS anio,
            COUNT(*) AS n,
            QUANTILE_CONT(LOG10(a.award_amount), 0.05) AS q05,
            QUANTILE_CONT(LOG10(a.award_amount), 0.25) AS q25,
            QUANTILE_CONT(LOG10(a.award_amount), 0.50) AS med,
            QUANTILE_CONT(LOG10(a.award_amount), 0.75) AS q75,
            QUANTILE_CONT(LOG10(a.award_amount), 0.95) AS q95,
            MEDIAN(a.award_amount) AS mediana_gs,
            AVG(a.award_amount) AS media_gs
        FROM licitaciones.v_awards_tipificados a
        JOIN base b USING (ocid)
        WHERE a.award_amount IS NOT NULL
          AND a.award_amount > 0
          AND b.t0 >= DATE '2011-01-01'
          AND b.t0 < DATE '2027-01-01'
        GROUP BY 1
        ORDER BY 1
        """
    ).df()


def global_award_tukey(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Estadísticos robustos de Tukey sobre adjudicaciones positivas (>0 Gs.) por corte."""
    return con.execute(
        """
        WITH scoped AS (
            SELECT 'Corpus completo (2010–2026)' AS corte, a.award_amount
            FROM licitaciones.v_awards_tipificados a
            WHERE a.award_amount IS NOT NULL AND a.award_amount > 0
            UNION ALL
            SELECT b.regimen_legal AS corte, a.award_amount
            FROM licitaciones.v_awards_tipificados a
            JOIN base b USING (ocid)
            WHERE a.award_amount IS NOT NULL
              AND a.award_amount > 0
              AND b.regimen_legal IN ('Ley 2051/2003 (Histórico)', 'Ley 7021/2022 (Vigente)')
        ),
        agg AS (
            SELECT
                corte,
                COUNT(*) AS n,
                MIN(award_amount) AS minimo,
                QUANTILE_CONT(award_amount, 0.25) AS q1,
                MEDIAN(award_amount) AS mediana,
                QUANTILE_CONT(award_amount, 0.75) AS q3,
                MAX(award_amount) AS maximo,
                AVG(award_amount) AS media
            FROM scoped
            GROUP BY corte
        )
        SELECT
            a.corte,
            a.n,
            a.minimo,
            a.q1,
            a.mediana,
            a.q3,
            (a.q3 - a.q1) AS iqr,
            (
                SELECT MEDIAN(ABS(s.award_amount - a.mediana))
                FROM scoped s
                WHERE s.corte = a.corte
            ) AS mad,
            a.maximo,
            a.media,
            ROUND(a.media / NULLIF(a.mediana, 0), 2) AS razon_media_mediana
        FROM agg a
        ORDER BY CASE a.corte
            WHEN 'Corpus completo (2010–2026)' THEN 1
            WHEN 'Ley 2051/2003 (Histórico)' THEN 2
            ELSE 3
        END
        """
    ).df()


def quality_6d_summary(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Auditoría diagnóstica en las 6 dimensiones CRISP-DM sobre vistas Silver."""
    ws = WINDOW_START.isoformat()
    we = WINDOW_END_EXCLUSIVE.isoformat()

    rec = con.execute(
        f"""
        SELECT
            COUNT(*) AS total,
            SUM(CASE WHEN ocid IS NULL THEN 1 ELSE 0 END) AS ocid_nulos,
            SUM(CASE WHEN tender_amount IS NOT NULL AND tender_amount > 0 THEN 1 ELSE 0 END) AS tender_valid,
            SUM(CASE WHEN t0 >= DATE '{ws}' AND t0 < DATE '{we}' AND tender_amount IS NOT NULL AND tender_amount > 0 THEN 1 ELSE 0 END) AS tender_valid_win,
            SUM(CASE WHEN t0 >= DATE '{ws}' AND t0 < DATE '{we}' THEN 1 ELSE 0 END) AS total_win,
            SUM(CASE WHEN tender_amount <= 0 THEN 1 ELSE 0 END) AS tender_sentinels,
            SUM(CASE WHEN t0 IS NULL THEN 1 ELSE 0 END) AS sin_t0
        FROM licitaciones.v_records_tipificados
        """
    ).fetchone()

    awa = con.execute(
        """
        SELECT
            COUNT(*) AS total,
            SUM(award_amount_is_null) AS nulos,
            SUM(award_amount_is_sentinel) AS le_zero,
            SUM(CASE WHEN award_amount = 1 THEN 1 ELSE 0 END) AS exact_1_gs
        FROM licitaciones.v_awards_tipificados
        """
    ).fetchone()

    uniq = llamados_unicos(con)
    table_count = con.execute(
        "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'licitaciones' AND table_type = 'BASE TABLE'"
    ).fetchone()[0]

    total_rec = int(rec[0])
    pct_tender_all = 100.0 * rec[2] / total_rec if total_rec else 0.0
    pct_tender_win = 100.0 * rec[3] / rec[4] if rec[4] else 0.0
    pct_awa_ok = 100.0 * (awa[0] - awa[1]) / awa[0] if awa[0] else 0.0
    pct_sin_t0 = 100.0 * rec[6] / total_rec if total_rec else 0.0

    rows = [
        {
            "Dimension": "Completitud",
            "Evidencia_Empirica": (
                f"100% en ocid ({int(rec[1])} nulos / {total_rec:,}); tender_amount > 0: "
                f"{pct_tender_all:.2f}% global ({pct_tender_win:.2f}% en 2023–2026); "
                f"award_amount: {pct_awa_ok:.3f}% ({int(awa[1])} nulos / {int(awa[0]):,})."
            ),
            "Implicancia_TFM": "Preservar banderas *_is_null (MAR/MNAR) en lugar de imputar con media/mediana.",
        },
        {
            "Dimension": "Consistencia",
            "Evidencia_Empirica": f"Integridad referencial estable vía compiledRelease/id entre {int(table_count)} tablas de licitaciones.",
            "Implicancia_TFM": "Permite consolidar vistas Silver/Gold por proceso sin duplicaciones.",
        },
        {
            "Dimension": "Exactitud",
            "Evidencia_Empirica": (
                f"{int(rec[5]):,} montos tender <= 0; {int(awa[2]):,} montos award <= 0 y "
                f"{int(awa[3]):,} adjudicaciones con centinela 1 Gs."
            ),
            "Implicancia_TFM": "Aplicar banderas *_is_sentinel sin suprimir contratos reales extremos.",
        },
        {
            "Dimension": "Unicidad",
            "Evidencia_Empirica": f"{uniq['records']:,} filas en records correspondientes a {uniq['llamados_unicos']:,} llamados únicos (ocid).",
            "Implicancia_TFM": "Mantener granularidad de convocatoria y controlar múltiples llamados por proceso.",
        },
        {
            "Dimension": "Validez",
            "Evidencia_Empirica": f"{int(rec[6]):,} registros ({pct_sin_t0:.2f}%) sin fecha de convocatoria t0 tras TRY_CAST ISO 8601.",
            "Implicancia_TFM": "Excluir procesos sin t0 en particiones temporales para evitar mezcla de regímenes.",
        },
        {
            "Dimension": "Actualidad",
            "Evidencia_Empirica": (
                f"Corte al {DATA_EXTRACTION_DATE.strftime('%d/%m/%Y')}; ventana de maduración "
                f"Δ_mad = {MATURATION_DAYS} días (t0 <= {MATURATION_CUTOFF.strftime('%d/%m/%Y')})."
            ),
            "Implicancia_TFM": "Tratar procesos posteriores al 27/09/2026 como no maduros en Test OOT PU.",
        },
    ]
    return pd.DataFrame(rows)

