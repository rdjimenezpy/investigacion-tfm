"""Script para extraer métricas empíricas exactas de las bases DuckDB (EDA 2010–2026).

Extrae métricas consolidadas sobre el periodo 2010–2026 para el Informe Técnico
en `docs/eda/05_informe_de_hallazgos/20261127_Informe_Tecnico_Hallazgos_EDA_TFM.md`.
"""

import json
import duckdb
from tfm_dncp.config import config
from tfm_dncp.eda.disponibilidad import BREAK_DATE, T0_SQL

OUTPUT_PATH = config.outputs_eda_metricas_dir / "metricas_eda_informe.json"

def main():
    con_lic = duckdb.connect(str(config.db_licitaciones_path), read_only=True)
    con_ser = duckdb.connect(str(config.db_servicios_path), read_only=True)

    metrics = {}

    # Inspeccionar columnas en licitaciones.records
    cols_records = [c[0] for c in con_lic.execute("DESCRIBE licitaciones.records").fetchall()]
    print(f"licitaciones.records tiene {len(cols_records)} columnas.")
    date_col = next((c for c in cols_records if "tenderPeriod/startDate" in c), None)
    buyer_col = next((c for c in cols_records if "buyer/name" in c), None)
    method_col = next((c for c in cols_records if "procurementMethodDetails" in c or "procurementMethod" in c), None)
    category_col = next((c for c in cols_records if "mainProcurementCategory" in c), None)
    amount_col = next((c for c in cols_records if "tender/value/amount" in c), None)

    print(f"Columnas detectadas en records:")
    print(f"  Fecha: {date_col}")
    print(f"  Comprador: {buyer_col}")
    print(f"  Modalidad: {method_col}")
    print(f"  Categoria: {category_col}")
    print(f"  Monto tender: {amount_col}")

    # 1. Total licitaciones
    total_records = con_lic.execute("SELECT COUNT(*) FROM licitaciones.records").fetchone()[0]
    metrics["total_records_licitaciones"] = total_records
    print(f"Total licitaciones records: {total_records:,}")

    # 2. Distribución anual por anho_cohorte
    rows_cohort = con_lic.execute("""
        SELECT anho_cohorte, COUNT(*) 
        FROM licitaciones.records 
        GROUP BY anho_cohorte 
        ORDER BY anho_cohorte
    """).fetchall()
    metrics["procesos_por_anho_cohorte"] = [{"anio": int(r[0]), "total": r[1]} for r in rows_cohort if r[0] is not None]

    # 3. Cardinalidad en records
    card_query = f"""
        SELECT 
            COUNT(DISTINCT "{buyer_col}") as compradores_unicos,
            COUNT(DISTINCT "{method_col}") as modalidades_unicas,
            COUNT(DISTINCT "{category_col}") as categorias_unicas
        FROM licitaciones.records
    """
    row_card = con_lic.execute(card_query).fetchone()
    metrics["cardinalidad_compradores"] = row_card[0]
    metrics["cardinalidad_modalidades"] = row_card[1]
    metrics["cardinalidad_categorias"] = row_card[2]

    # 4. Top 10 Compradores
    top_buyers = con_lic.execute(f"""
        SELECT "{buyer_col}" as comprador, COUNT(*) as total
        FROM licitaciones.records
        WHERE "{buyer_col}" IS NOT NULL
        GROUP BY comprador
        ORDER BY total DESC
        LIMIT 10
    """).fetchall()
    metrics["top_compradores"] = [{"comprador": r[0], "total": r[1]} for r in top_buyers]

    # 5. Top 10 Modalidades
    top_methods = con_lic.execute(f"""
        SELECT "{method_col}" as modalidad, COUNT(*) as total
        FROM licitaciones.records
        WHERE "{method_col}" IS NOT NULL
        GROUP BY modalidad
        ORDER BY total DESC
        LIMIT 10
    """).fetchall()
    metrics["top_modalidades"] = [{"modalidad": r[0], "total": r[1]} for r in top_methods]

    # 6. Proveedores únicos en awa_suppliers
    row_prov = con_lic.execute("""
        SELECT 
            COUNT(DISTINCT "compiledRelease/awards/0/suppliers/0/name") as proveedores_nombre,
            COUNT(DISTINCT "compiledRelease/awards/0/suppliers/0/id") as proveedores_id,
            COUNT(*) as total_adjudicaciones_filas
        FROM licitaciones.awa_suppliers
    """).fetchone()
    metrics["proveedores_unicos_nombre"] = row_prov[0]
    metrics["proveedores_unicos_id"] = row_prov[1]
    metrics["total_awa_suppliers_filas"] = row_prov[2]

    # 7. Estadísticas de montos en awards
    cols_awards = [c[0] for c in con_lic.execute("DESCRIBE licitaciones.awards").fetchall()]
    awa_amt_col = next((c for c in cols_awards if "value/amount" in c), None)
    if awa_amt_col:
        row_amounts = con_lic.execute(f"""
            WITH valid_amounts AS (
                SELECT TRY_CAST(REPLACE("{awa_amt_col}", ',', '') AS DOUBLE) as monto
                FROM licitaciones.awards
            )
            SELECT 
                COUNT(monto) as con_monto,
                COUNT(*) - COUNT(monto) as nulos_monto,
                MIN(monto) as monto_min,
                APPROX_QUANTILE(monto, 0.5) as monto_mediana,
                APPROX_QUANTILE(monto, 0.25) as monto_q1,
                APPROX_QUANTILE(monto, 0.75) as monto_q3,
                MAX(monto) as monto_max,
                AVG(monto) as monto_promedio
            FROM valid_amounts
            WHERE monto > 0
        """).fetchone()
        metrics["estadisticas_montos_adjudicados"] = {
            "con_monto": row_amounts[0],
            "nulos_monto": row_amounts[1],
            "min": float(row_amounts[2]) if row_amounts[2] is not None else 0.0,
            "mediana": float(row_amounts[3]) if row_amounts[3] is not None else 0.0,
            "q1": float(row_amounts[4]) if row_amounts[4] is not None else 0.0,
            "q3": float(row_amounts[5]) if row_amounts[5] is not None else 0.0,
            "max": float(row_amounts[6]) if row_amounts[6] is not None else 0.0,
            "promedio": float(row_amounts[7]) if row_amounts[7] is not None else 0.0,
        }

    # 8. Protestas y Denuncias (Relación con licitaciones)
    total_complaints = con_lic.execute("SELECT COUNT(*) FROM licitaciones.complaints").fetchone()[0]
    complaints_dist = con_lic.execute("""
        SELECT anho_cohorte, COUNT(*) 
        FROM licitaciones.complaints 
        GROUP BY anho_cohorte 
        ORDER BY anho_cohorte
    """).fetchall()
    metrics["total_complaints_licitaciones"] = total_complaints
    metrics["complaints_por_anho"] = [{"anio": int(r[0]), "total": r[1]} for r in complaints_dist if r[0] is not None]

    # Procesos con al menos una protesta vinculada
    procesos_con_protesta = con_lic.execute("""
        SELECT COUNT(DISTINCT "compiledRelease/id")
        FROM licitaciones.complaints
    """).fetchone()[0]
    metrics["licitaciones_con_al_menos_una_protesta"] = procesos_con_protesta
    metrics["tasa_incidencia_protestas_pct"] = round((procesos_con_protesta / total_records) * 100, 3)

    # 9. Quiebre normativo en licitaciones por fecha real de convocatoria t0
    # Decreto N.° 9823/2023 fija aplicación efectiva de la Ley 7021/2022 desde sep. 2023
    corte_normativo = con_lic.execute(f"""
        WITH base_t0 AS (
            SELECT {T0_SQL} AS t0
            FROM licitaciones.records
        )
        SELECT 
            CASE 
                WHEN t0 IS NULL THEN 'Sin fecha t0'
                WHEN t0 < DATE '{BREAK_DATE.isoformat()}' THEN 'Ley 2051/2003 (Histórico)'
                ELSE 'Ley 7021/2022 (Vigente desde sep. 2023)'
            END as regimen,
            COUNT(*) as total_procesos,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) as porcentaje
        FROM base_t0
        GROUP BY regimen
        ORDER BY total_procesos DESC
    """).fetchall()
    metrics["corte_normativo"] = [{"regimen": r[0], "total": r[1], "pct": r[2]} for r in corte_normativo]

    con_lic.close()
    con_ser.close()

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)
    
    print(f"Métricas exportadas exitosamente a: {OUTPUT_PATH}")

if __name__ == "__main__":
    main()
