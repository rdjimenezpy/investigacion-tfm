"""Cargador modular para los 6 servicios individuales de DNCP / OCDS a DuckDB.

Ingesta en lotes anuales (2010–2026) preservando tipos originales en formato
VARCHAR, linaje completo (archivo_origen) y cohorte temporal (anho_cohorte)
dentro de esquemas dedicados en `dncp_ocds_servicios.duckdb`.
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
logger = logging.getLogger("tfm_dncp.ocds_services_loader")


class OCDSServicesLoader:
    """Cargador de servicios OCDS independientes a DuckDB con control de esquemas."""

    def __init__(self, cfg: Optional[AppConfig] = None) -> None:
        self.config = cfg or config
        self.manager = DuckDBManager(db_path=self.config.db_servicios_path, cfg=self.config)

    def _get_table_key(self, service_folder: str, file_path: Path) -> str:
        """Determina el nombre de la tabla en DuckDB a partir de la ruta del archivo."""
        base_name = file_path.stem
        if service_folder == "Catalogo":
            if base_name == "attributes":
                return "n4_attributes"
            if base_name == "categories":
                return "n5_categories"
            return base_name
        return base_name

    def load_service(self, service_folder: str, schema_name: str) -> Dict[str, Any]:
        """Carga todos los archivos CSV de un servicio OCDS en su esquema correspondiente."""
        folder_path = self.config.data_root / service_folder
        if not folder_path.exists():
            raise FileNotFoundError(f"No existe el directorio de datos: {folder_path}")

        csv_files = list(folder_path.rglob("*.csv"))
        if not csv_files:
            logger.warning("No se encontraron archivos CSV en %s", folder_path)
            return {"service": service_folder, "schema": schema_name, "files_found": 0, "tables": {}}

        logger.info(
            "Iniciando ingesta de %s (%d archivos CSV) en esquema '%s'...",
            service_folder,
            len(csv_files),
            schema_name,
        )
        self.manager.create_schema(schema_name)

        # Agrupar archivos por nombre de tabla destino
        grouped_files: Dict[str, List[str]] = {}
        for f in csv_files:
            tbl_key = self._get_table_key(service_folder, f)
            grouped_files.setdefault(tbl_key, []).append(str(f).replace("\\", "/"))

        tables_summary: Dict[str, Any] = {}
        t0 = time.time()

        with self.manager.session() as con:
            for table_name, paths in sorted(grouped_files.items()):
                tbl_t0 = time.time()
                formatted_paths = json.dumps(paths)
                logger.info("  Cargando tabla %s.%s (%d archivos)...", schema_name, table_name, len(paths))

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
        logger.info("Servicio %s completado con éxito en %.2f s.", service_folder, total_elapsed)

        return {
            "service": service_folder,
            "schema": schema_name,
            "total_files": len(csv_files),
            "tables_count": len(tables_summary),
            "total_duration_sec": round(total_elapsed, 2),
            "tables": tables_summary,
        }

    def load_all_services(self) -> Dict[str, Any]:
        """Ejecuta la ingesta completa y ordenada de los 6 servicios individuales."""
        services_map = [
            ("Planificaciones", "planificaciones"),
            ("Convocatorias", "convocatorias"),
            ("Adjudicaciones", "adjudicaciones"),
            ("Contratos", "contratos"),
            ("Catalogo", "catalogo"),
            ("Protestas_denuncias", "protestas"),
        ]

        overall_t0 = time.time()
        results: Dict[str, Any] = {}

        for folder, schema in services_map:
            res = self.load_service(folder, schema)
            results[folder] = res

        total_files = sum(r["total_files"] for r in results.values())
        total_rows = sum(
            sum(tbl["rows_count"] for tbl in r["tables"].values()) for r in results.values()
        )
        total_time = round(time.time() - overall_t0, 2)

        summary = {
            "database_path": str(self.config.db_servicios_path),
            "services_loaded": len(results),
            "total_files_ingested": total_files,
            "total_rows_ingested": total_rows,
            "total_duration_sec": total_time,
            "details": results,
        }

        output_file = self.config.outputs_eda_ingesta_dir / "ingesta_servicios_summary.json"
        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        logger.info("Resumen de ingesta exportado a: %s", output_file)

        return summary
