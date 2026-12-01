r"""Script ejecutor para la ingesta del proceso completo de Licitaciones OCDS en DuckDB (EDA 2010–2026).

Crea la base de datos `D:\Storage\Opendata\DNCP\DuckDB\dncp_ocds_licitaciones.duckdb`
e ingesta los 1,199 archivos CSV consolidados del proceso de contrataciones públicas
para el periodo histórico completo 2010–2026 y despliega las vistas analíticas tipificadas.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Localización robusta de la raíz del repositorio
REPO_ROOT = next((p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists()), Path(__file__).resolve().parents[4])
sys.path.insert(0, str(REPO_ROOT / "src"))

from tfm_dncp.ingest.ocds_licitaciones_loader import OCDSLicitacionesLoader
from tfm_dncp.ingest.views_manager import ViewsManager

if __name__ == "__main__":
    print("Iniciando ingesta masiva del proceso de Licitaciones a DuckDB (2010–2026)...")
    loader = OCDSLicitacionesLoader()
    summary = loader.load_licitaciones()
    
    print("\nDesplegando Vistas Analíticas Tipificadas (Silver Layer)...")
    vm = ViewsManager()
    vm.deploy_licitaciones_views()
    
    print("\n" + "=" * 60)
    print("INGESTA DE LICITACIONES Y VISTAS COMPLETADA CON ÉXITO")
    print(f"Base de datos: {summary['database_path']}")
    print(f"Total archivos CSV procesados: {summary['total_files_ingested']}")
    print(f"Total tablas creadas: {summary['total_tables_created']}")
    print(f"Total registros ingestados: {summary['total_rows_ingested']:,}")
    print(f"Tiempo total: {summary['total_duration_sec']} segundos")
    print("=" * 60)
