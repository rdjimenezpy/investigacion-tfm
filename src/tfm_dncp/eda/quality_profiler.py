"""Módulo de perfilado estadístico y calidad diagnóstica de datos para el TFM.

Implementa:
- Evaluación de 6 dimensiones de calidad de datos (CRISP-DM Fase 2).
- Detección de marcadores centinela y clasificación de valores faltantes (MCAR, MAR, MNAR).
- Estadística descriptiva robusta (Tukey: Mediana, Q1, Q3, IQR, MAD).
- Análisis de alta cardinalidad nominal para selección de características MSU.
"""

from __future__ import annotations

import logging
import re
from typing import Any, Dict, List, Optional

import duckdb
import numpy as np
import pandas as pd

logger = logging.getLogger("tfm_dncp.quality_profiler")

CENTINELAS_CONOCIDOS = {
    "-1",
    "-999",
    "999",
    "N/A",
    "NA",
    "null",
    "NULL",
    "None",
    "NONE",
    "SIN DATO",
    "",
}
_APPROX_DISTINCT_THRESHOLD = 2_000_000
_SAFE_IDENT_RE = re.compile(r"^[\w/.\-\s]+$")


def _quote_ident(name: str) -> str:
    """Valida y entrecomilla un identificador SQL de forma segura para DuckDB."""
    if not name or "\x00" in name or not _SAFE_IDENT_RE.match(name):
        raise ValueError(f"Identificador SQL no permitido: {name!r}")
    escaped = name.replace('"', '""')
    return f'"{escaped}"'


def _classify_cardinality(distinct_count: int) -> str:
    """Clasifica el nivel de cardinalidad nominal."""
    if distinct_count <= 1:
        return "Constante (<=1)"
    if distinct_count <= 20:
        return "Baja (2-20)"
    if distinct_count <= 200:
        return "Media (21-200)"
    return "Alta (>200)"


def _classify_missingness(pct_null: float) -> str:
    """Clasifica el patrón heurístico de ausencia (MCAR / MAR / MNAR)."""
    if pct_null == 0.0:
        return "Completo (0% Nulos)"
    if pct_null < 5.0:
        return "MCAR Probable (<5%)"
    if pct_null < 50.0:
        return "MAR / Dependiente (5-50%)"
    return "MNAR / Estructural (>50%)"


class QualityProfiler:
    """Perfilador diagnóstico de calidad para tablas DuckDB en memoria o archivo."""

    def __init__(self, con: duckdb.DuckDBPyConnection) -> None:
        self.con = con

    def profile_database_overview(self, exclude_views: bool = True) -> pd.DataFrame:
        """Resume esquemas, cantidad de tablas/vistas y filas totales en la base."""
        tables = self.con.execute(
            """
            SELECT table_schema, table_name, table_type
            FROM information_schema.tables
            WHERE table_schema NOT IN ('information_schema', 'pg_catalog', 'main')
            ORDER BY table_schema, table_name;
            """
        ).fetchall()

        summary: Dict[str, Dict[str, int]] = {}
        for schema_name, table_name, table_type in tables:
            entry = summary.setdefault(
                schema_name, {"tablas": 0, "vistas": 0, "filas": 0}
            )
            if table_type == "VIEW":
                entry["vistas"] += 1
                if exclude_views:
                    continue
            else:
                entry["tablas"] += 1
            q_schema = _quote_ident(schema_name)
            q_table = _quote_ident(table_name)
            cnt = self.con.execute(f"SELECT COUNT(*) FROM {q_schema}.{q_table};").fetchone()[0]
            entry["filas"] += int(cnt)

        rows = [
            {
                "Esquema": schema,
                "Tablas": vals["tablas"],
                "Vistas Silver": vals["vistas"],
                "Total Filas": vals["filas"],
            }
            for schema, vals in summary.items()
        ]
        return pd.DataFrame(rows)

    def profile_table_columns(
        self,
        schema_name: str,
        table_name: str,
        sample_limit: Optional[int] = None,
        exact_distinct: Optional[bool] = None,
        detect_sentinels: bool = True,
    ) -> pd.DataFrame:
        """Calcula completitud, unicidad, centinelas y diagnóstico de ausencia en un solo escaneo SQL."""
        q_schema = _quote_ident(schema_name)
        q_table = _quote_ident(table_name)

        total_rows = int(
            self.con.execute(f"SELECT COUNT(*) FROM {q_schema}.{q_table};").fetchone()[0]
        )
        if total_rows == 0:
            return pd.DataFrame()

        columns_meta = self.con.execute(
            """
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = ? AND table_name = ?
            ORDER BY ordinal_position;
            """,
            [schema_name, table_name],
        ).fetchall()
        if not columns_meta:
            return pd.DataFrame()

        use_exact = (
            exact_distinct
            if exact_distinct is not None
            else (total_rows <= _APPROX_DISTINCT_THRESHOLD)
        )
        distinct_fn = "COUNT(DISTINCT {col})" if use_exact else "APPROX_COUNT_DISTINCT({col})"
        sentinel_sql_list = ", ".join(
            "'" + s.replace("'", "''") + "'" for s in sorted(CENTINELAS_CONOCIDOS)
        )

        select_parts: List[str] = []
        for idx, (col_name, _data_type) in enumerate(columns_meta):
            q_col = _quote_ident(col_name)
            select_parts.append(f"SUM(CASE WHEN {q_col} IS NULL THEN 1 ELSE 0 END) AS n_{idx}")
            select_parts.append(f"{distinct_fn.format(col=q_col)} AS d_{idx}")
            if detect_sentinels:
                select_parts.append(
                    f"SUM(CASE WHEN {q_col} IS NOT NULL "
                    f"AND TRIM(CAST({q_col} AS VARCHAR)) IN ({sentinel_sql_list}) "
                    f"THEN 1 ELSE 0 END) AS s_{idx}"
                )

        source_sql = f"{q_schema}.{q_table}"
        if sample_limit is not None and sample_limit > 0:
            source_sql = f"(SELECT * FROM {q_schema}.{q_table} LIMIT {int(sample_limit)}) AS _sub"

        agg_row = self.con.execute(
            f"SELECT COUNT(*) AS _n, {', '.join(select_parts)} FROM {source_sql};"
        ).fetchone()
        scanned_rows = int(agg_row[0]) if agg_row and agg_row[0] else total_rows

        step = 3 if detect_sentinels else 2
        stats: List[Dict[str, Any]] = []
        for idx, (col_name, data_type) in enumerate(columns_meta):
            base = 1 + idx * step
            null_count = int(agg_row[base] or 0)
            distinct_count = int(agg_row[base + 1] or 0)
            sentinel_count = int(agg_row[base + 2] or 0) if detect_sentinels else 0

            pct_null = round((null_count / scanned_rows) * 100.0, 2)
            completitud_pct = round(100.0 - pct_null, 2)
            unicidad_ratio = round(distinct_count / scanned_rows, 4)

            stats.append(
                {
                    "Columna": col_name,
                    "Tipo": data_type,
                    "Total Filas": scanned_rows,
                    "Nulos": null_count,
                    "Completitud %": completitud_pct,
                    "Valores Únicos": distinct_count,
                    "Centinelas": sentinel_count,
                    "Ratio Unicidad": unicidad_ratio,
                    "Nivel Cardinalidad": _classify_cardinality(distinct_count),
                    "Diagnóstico Ausencia": _classify_missingness(pct_null),
                }
            )

        return pd.DataFrame(stats)

    def robust_numerical_summary(
        self, schema_name: str, table_name: str, numerical_col: str
    ) -> Dict[str, float]:
        """Calcula estadísticas robustas de Tukey (Mediana, IQR, MAD) sobre columnas numéricas."""
        q_schema = _quote_ident(schema_name)
        q_table = _quote_ident(table_name)
        q_col = _quote_ident(numerical_col)
        query = f"""
            SELECT
                TRY_CAST({q_col} AS DOUBLE) AS val
            FROM {q_schema}.{q_table}
            WHERE {q_col} IS NOT NULL
              AND TRY_CAST({q_col} AS DOUBLE) IS NOT NULL;
        """
        df = self.con.execute(query).df()
        if df.empty:
            return {}

        vals = df["val"].dropna().values
        q1 = float(np.percentile(vals, 25))
        median = float(np.median(vals))
        q3 = float(np.percentile(vals, 75))
        iqr = float(q3 - q1)
        mad = float(np.median(np.abs(vals - median)))

        return {
            "Conteo Válido": len(vals),
            "Mínimo": float(np.min(vals)),
            "Q1 (P25)": q1,
            "Mediana": median,
            "Q3 (P75)": q3,
            "Máximo": float(np.max(vals)),
            "IQR": iqr,
            "MAD": mad,
            "Media": float(np.mean(vals)),
            "Desv. Estándar": float(np.std(vals)),
        }
