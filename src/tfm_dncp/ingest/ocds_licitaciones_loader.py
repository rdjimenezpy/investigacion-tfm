"""Cargador modular para el proceso unificado de Licitaciones OCDS a DuckDB.

Ingesta los 1,199 archivos CSV del proceso completo de licitaciones (2010–2026)
preservando tipos originales en formato VARCHAR, linaje completo (archivo_origen)
y cohorte temporal (anho_cohorte) en el esquema `licitaciones` dentro de
`D:/Storage/Opendata/DNCP/DuckDB/dncp_ocds_licitaciones.duckdb`.
"""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from tfm_dncp.config import AppConfig, config
from tfm_dncp.ingest.duckdb_manager import DuckDBManager

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("tfm_dncp.ocds_licitaciones_loader")


class OCDSLicitacionesLoader:
    """Cargador masivo del paquete unificado de Licitaciones OCDS a DuckDB."""

    def __init__(self, cfg: Optional[AppConfig] = None) -> None:
        self.config = cfg or config
        self.manager = DuckDBManager(db_path=self.config.db_licitaciones_path, cfg=self.config)

    def load_licitaciones(self, schema_name: str = "licitaciones") -> Dict[str, Any]:
        """Carga todos los archivos CSV de Licitaciones en el esquema especificado."""
        folder_path = self.config.data_root / "Licitaciones"
        if not folder_path.exists():
            raise FileNotFoundError(f"No existe el directorio de licitaciones: {folder_path}")

        csv_files = list(folder_path.rglob("*.csv"))
        if not csv_files:
            logger.warning("No se encontraron archivos CSV en %s", folder_path)
            return {"schema": schema_name, "files_found": 0, "tables": {}}

        logger.info(
            "Iniciando ingesta de Licitaciones (%d archivos CSV) en esquema '%s'...",
            len(csv_files),
            schema_name,
        )
        self.manager.create_schema(schema_name)

        # Agrupar archivos por nombre base de tabla
        grouped_files: Dict[str, List[str]] = {}
        for f in csv_files:
            tbl_key = f.stem
            grouped_files.setdefault(tbl_key, []).append(str(f).replace("\\", "/"))

        tables_summary: Dict[str, Any] = {}
        t0 = time.time()

        with self.manager.session() as con:
            total_tables = len(grouped_files)
            for idx, (table_name, paths) in enumerate(sorted(grouped_files.items()), start=1):
                tbl_t0 = time.time()
                formatted_paths = json.dumps(paths)
                logger.info(
                    "  [%d/%d] Cargando tabla %s.%s (%d archivos)...",
                    idx,
                    total_tables,
                    schema_name,
                    table_name,
                    len(paths),
                )

                query_parallel = f"""
                    CREATE OR REPLACE TABLE {schema_name}.{table_name} AS 
                    SELECT 
                        *, 
                        regexp_extract(filename, '([0-9]{{4}})', 1)::INT AS anho_cohorte 
                    FROM read_csv(
                        {formatted_paths}, 
                        union_by_name = true, 
                        all_varchar = true, 
                        filename = true,
                        quote = '"',
                        escape = '"',
                        strict_mode = false
                    );
                """

                try:
                    con.execute(query_parallel)
                except Exception as err:
                    logger.warning(
                        "  [Aviso] Fallo en lector paralelo para %s.%s (%s). Reintentando con parallel=false...",
                        schema_name,
                        table_name,
                        type(err).__name__,
                    )
                    query_single = f"""
                        CREATE OR REPLACE TABLE {schema_name}.{table_name} AS 
                        SELECT 
                            *, 
                            regexp_extract(filename, '([0-9]{{4}})', 1)::INT AS anho_cohorte 
                        FROM read_csv(
                            {formatted_paths}, 
                            union_by_name = true, 
                            all_varchar = true, 
                            filename = true,
                            quote = '"',
                            escape = '"',
                            strict_mode = false,
                            parallel = false
                        );
                    """
                    con.execute(query_single)

                count = con.execute(f"SELECT COUNT(*) FROM {schema_name}.{table_name};").fetchone()[0]
                cols = len(con.execute(f"DESCRIBE {schema_name}.{table_name};").fetchall())
                elapsed = time.time() - tbl_t0

                logger.info(
                    "  [OK] %s.%s -> %s filas, %d columnas en %.2f s",
                    schema_name,
                    table_name,
                    f"{count:,}",
                    cols,
                    elapsed,
                )
                tables_summary[table_name] = {
                    "files_count": len(paths),
                    "rows_count": count,
                    "columns_count": cols,
                    "duration_sec": round(elapsed, 2),
                }

        total_elapsed = time.time() - t0
        logger.info("Licitaciones completado con éxito en %.2f s.", total_elapsed)

        total_rows = sum(tbl["rows_count"] for tbl in tables_summary.values())
        summary = {
            "database_path": str(self.config.db_licitaciones_path),
            "schema": schema_name,
            "total_files_ingested": len(csv_files),
            "total_tables_created": len(tables_summary),
            "total_rows_ingested": total_rows,
            "total_duration_sec": round(total_elapsed, 2),
            "tables": tables_summary,
        }

        output_file = self.config.outputs_eda_ingesta_dir / "ingesta_licitaciones_summary.json"
        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        logger.info("Resumen de licitaciones exportado a: %s", output_file)

        return summary
