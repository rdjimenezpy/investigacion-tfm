r"""Script ejecutor para la ingesta de los 6 servicios individuales de DNCP/OCDS en DuckDB (EDA 2010–2026).

Crea la base de datos `D:\Storage\Opendata\DNCP\DuckDB\dncp_ocds_servicios.duckdb`
e ingesta Planificaciones, Convocatorias, Adjudicaciones, Contratos, Catálogo y
Protestas/Denuncias para el periodo histórico completo 2010–2026.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Localización robusta de la raíz del repositorio
REPO_ROOT = next((p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists()), Path(__file__).resolve().parents[4])
sys.path.insert(0, str(REPO_ROOT / "src"))

from tfm_dncp.ingest.ocds_services_loader import OCDSServicesLoader

if __name__ == "__main__":
    print("Iniciando ingesta masiva de los 6 servicios individuales a DuckDB (2010–2026)...")
    loader = OCDSServicesLoader()
    summary = loader.load_all_services()
    print("\n" + "=" * 60)
    print("INGESTA DE SERVICIOS COMPLETADA CON ÉXITO")
    print(f"Base de datos: {summary['database_path']}")
    print(f"Servicios cargados: {summary['services_loaded']}")
    print(f"Total archivos CSV procesados: {summary['total_files_ingested']}")
    print(f"Total registros ingestados: {summary['total_rows_ingested']:,}")
    print(f"Tiempo total: {summary['total_duration_sec']} segundos")
    print("=" * 60)
