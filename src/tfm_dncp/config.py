"""Configuración central del proyecto tfm-dncp.

Manejo de rutas, parámetros de DuckDB y credenciales mediante variables
de entorno cargadas desde `.env` con soporte para `pathlib.Path`.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

# Localizar la raíz del repositorio de forma determinista
REPO_ROOT = Path(__file__).resolve().parent.parent.parent

# Cargar variables desde .env si existe en la raíz
ENV_FILE = REPO_ROOT / ".env"
if ENV_FILE.exists():
    load_dotenv(ENV_FILE)
else:
    load_dotenv()


@dataclass(frozen=True)
class AppConfig:
    """Configuración tipificada para el pipeline de datos TFM."""

    # Rutas del sistema de archivos
    repo_root: Path = REPO_ROOT
    data_root: Path = Path(os.getenv("DATA_ROOT", r"D:\Storage\Opendata\DNCP\OCDS"))
    duckdb_dir: Path = Path(os.getenv("DUCKDB_DIR", r"D:\Storage\Opendata\DNCP\DuckDB"))
    duckdb_tmp_dir: Path = Path(os.getenv("DUCKDB_TMP_DIR", r"D:\Temp\duckdb_tmp"))
    outputs_dir: Path = REPO_ROOT / "outputs"
    outputs_eda_dir: Path = REPO_ROOT / "outputs" / "eda"
    outputs_eda_ingesta_dir: Path = REPO_ROOT / "outputs" / "eda" / "ingesta"
    outputs_eda_metadatos_dir: Path = REPO_ROOT / "outputs" / "eda" / "metadatos"
    outputs_eda_metricas_dir: Path = REPO_ROOT / "outputs" / "eda" / "metricas"
    configs_dir: Path = REPO_ROOT / "configs"
    docs_dir: Path = REPO_ROOT / "docs"
    docs_eda_dir: Path = REPO_ROOT / "docs" / "eda"

    # Bases de datos DuckDB modularizadas
    db_servicios_path: Path = Path(
        os.getenv(
            "DB_SERVICIOS_PATH",
            str(Path(os.getenv("DUCKDB_DIR", r"D:\Storage\Opendata\DNCP\DuckDB")) / "dncp_ocds_servicios.duckdb"),
        )
    )
    db_licitaciones_path: Path = Path(
        os.getenv(
            "DB_LICITACIONES_PATH",
            str(Path(os.getenv("DUCKDB_DIR", r"D:\Storage\Opendata\DNCP\DuckDB")) / "dncp_ocds_licitaciones.duckdb"),
        )
    )

    # Parámetros certificados de cómputo DuckDB
    duckdb_memory_limit: str = os.getenv("DUCKDB_MEMORY_LIMIT", "16GB")
    duckdb_threads: int = int(os.getenv("DUCKDB_THREADS", "12"))

    # API DNCP
    dncp_api_base_url: str = os.getenv("DNCP_API_BASE_URL", "https://contrataciones.gov.py/datos/api/v3/doc/")
    dncp_api_key: Optional[str] = os.getenv("DNCP_API_KEY", None)

    def __post_init__(self) -> None:
        """Garantizar la existencia de directorios de trabajo críticos."""
        self.duckdb_dir.mkdir(parents=True, exist_ok=True)
        self.duckdb_tmp_dir.mkdir(parents=True, exist_ok=True)
        self.outputs_dir.mkdir(parents=True, exist_ok=True)
        self.outputs_eda_ingesta_dir.mkdir(parents=True, exist_ok=True)
        self.outputs_eda_metadatos_dir.mkdir(parents=True, exist_ok=True)
        self.outputs_eda_metricas_dir.mkdir(parents=True, exist_ok=True)

    def validate_environment(self) -> dict[str, bool]:
        """Verifica la existencia y accesibilidad de las rutas configuradas."""
        return {
            "repo_root": self.repo_root.is_dir(),
            "data_root": self.data_root.is_dir(),
            "duckdb_dir": self.duckdb_dir.is_dir(),
            "duckdb_tmp_dir": self.duckdb_tmp_dir.is_dir(),
            "outputs_dir": self.outputs_dir.is_dir(),
            "outputs_eda_dir": self.outputs_eda_dir.is_dir(),
            "docs_eda_dir": self.docs_eda_dir.is_dir(),
        }


# Instancia singleton predeterminada
config = AppConfig()
