"""Genera métricas JSON y figuras PNG del informe de disponibilidad (ventana 2023-2026).

Uso (dentro del .venv):
    python scripts/python/eda/metricas/generar_disponibilidad_2023_2026.py

Solo lectura sobre DuckDB. Salidas ligeras:
    - outputs/eda/metricas/disponibilidad_datos_2023_2026.json
    - docs/eda/05_informe_de_hallazgos/figuras/fig01..fig11.png
"""

from __future__ import annotations

import json

from tfm_dncp.config import AppConfig
from tfm_dncp.eda import disponibilidad as d
from tfm_dncp.eda.visualizaciones import generar_todas_las_figuras


def main() -> None:
    """Calcula métricas descriptivas de disponibilidad y genera las 11 figuras."""
    cfg = AppConfig()
    figs_dir = cfg.docs_eda_dir / "05_informe_de_hallazgos" / "figuras"
    figs_dir.mkdir(parents=True, exist_ok=True)

    con = d.connect_readonly(
        cfg.db_licitaciones_path,
        cfg.duckdb_memory_limit,
        cfg.duckdb_threads,
        cfg.duckdb_tmp_dir,
    )
    try:
        d.prepare_views(con)

        slices = d.slice_metrics(con, d.default_slices())
        monthly = d.monthly_series(con)
        labels = d.yearly_label_coverage(con)
        cohort = d.cohort_vs_date(con)
        methods = d.method_mix(con)
        children = d.window_children(con)
        uniq = d.llamados_unicos(con)
        regime = d.regime_comparison(con)
        stages = d.four_stage_evolution(con)
        mnar = d.mnar_enquiries_signal(con)
        card = d.cardinality_summary(con)

        result = {
            "ventana": {
                "inicio": d.WINDOW_START.isoformat(),
                "fin_exclusivo": d.WINDOW_END_EXCLUSIVE.isoformat(),
                "quiebre": d.BREAK_DATE.isoformat(),
                "quiebre_operativo": d.DATA_BREAK_DATE.isoformat(),
                "corte_maduracion_60d": d.MATURATION_CUTOFF.isoformat(),
                "meses_nominales": 48,
            },
            "definicion_t0": d.T0_SQL,
            "cortes": slices.to_dict(orient="records"),
            "mensual": monthly.assign(mes=monthly["mes"].astype(str)).to_dict(orient="records"),
            "cobertura_etiquetas_por_anio": labels.to_dict(orient="records"),
            "archivo_vs_convocatoria": cohort.to_dict(orient="records"),
            "mezcla_modalidades": methods.to_dict(orient="records"),
            "entidades_hijas_ventana": children,
            "llamados": uniq,
            "comparativa_regimen_legal": regime.to_dict(orient="records"),
            "evolucion_cuatro_etapas": stages.to_dict(orient="records"),
            "senal_mnar_consultas": mnar.to_dict(orient="records"),
            "cardinalidad_comparada": card.to_dict(orient="records"),
        }

        out_json = cfg.outputs_eda_metricas_dir / "disponibilidad_datos_2023_2026.json"
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(
            json.dumps(result, ensure_ascii=False, indent=2, default=float),
            encoding="utf-8",
        )

        manifest = generar_todas_las_figuras(con, figs_dir)
    finally:
        con.close()

    print(f"OK -> {out_json}")
    print(slices.to_string(index=False))
    print(children, uniq)
    print("\nFiguras generadas:")
    print(manifest[["Figura", "Archivo", "Estado", "Tamaño (KB)"]].to_string(index=False))


if __name__ == "__main__":
    main()
