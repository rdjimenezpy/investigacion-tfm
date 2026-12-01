"""Gestor de conexiones y operaciones en DuckDB para el proyecto TFM.

Aplica pragmas obligatorios de hardware (threads=12, memory_limit='16GB',
temp_directory='D:/Temp/duckdb_tmp') y proporciona administración de sesiones
y esquemas para las bases de datos de servicios y licitaciones.
"""

from __future__ import annotations

import logging
from contextlib import contextmanager
from pathlib import Path
from typing import Generator, List, Optional, Tuple, Union

import duckdb
from tfm_dncp.config import AppConfig, config

logger = logging.getLogger("tfm_dncp.duckdb_manager")


class DuckDBManager:
    """Administrador centralizado de conexiones DuckDB con pragmas de hardware."""

    def __init__(
        self,
        db_path: Optional[Union[str, Path]] = None,
        cfg: Optional[AppConfig] = None,
    ) -> None:
        self.config = cfg or config
        if db_path is None:
            self.db_path = self.config.db_servicios_path
        elif str(db_path) == ":memory:":
            self.db_path = Path(":memory:")
        else:
            self.db_path = Path(db_path)
        self._is_in_memory = str(self.db_path) == ":memory:"
        self._shared_memory_con: Optional[duckdb.DuckDBPyConnection] = None

    def get_connection(self, read_only: bool = False) -> duckdb.DuckDBPyConnection:
        """Crea y retorna una conexión a DuckDB configurada con los parámetros de hardware."""
        if self._is_in_memory:
            if self._shared_memory_con is None:
                self._shared_memory_con = duckdb.connect(database=":memory:", read_only=False)
                self._apply_pragmas(self._shared_memory_con)
            return self._shared_memory_con.cursor()

        db_str = str(self.db_path).replace("\\", "/")
        con = duckdb.connect(database=db_str, read_only=read_only)
        self._apply_pragmas(con)
        return con

    def _apply_pragmas(self, con: duckdb.DuckDBPyConnection) -> None:
        """Aplica los pragmas de hardware certificados sobre la conexión."""
        tmp_dir = str(self.config.duckdb_tmp_dir).replace("\\", "/")
        con.execute(f"SET memory_limit = '{self.config.duckdb_memory_limit}';")
        con.execute(f"SET threads = {self.config.duckdb_threads};")
        con.execute(f"SET temp_directory = '{tmp_dir}';")
        con.execute("SET preserve_insertion_order = false;")

    @contextmanager
    def session(self, read_only: bool = False) -> Generator[duckdb.DuckDBPyConnection, None, None]:
        """Context manager para manejar el ciclo de vida de la conexión."""
        con = self.get_connection(read_only=read_only)
        try:
            yield con
        finally:
            if not self._is_in_memory:
                con.close()

    def create_schema(self, schema_name: str) -> None:
        """Crea un esquema si no existe en la base de datos."""
        with self.session() as con:
            con.execute(f"CREATE SCHEMA IF NOT EXISTS {schema_name};")
            logger.info("Esquema asegurado: %s en %s", schema_name, self.db_path.name)

    def list_schemas(self) -> List[str]:
        """Lista todos los esquemas de usuario en la base de datos."""
        with self.session(read_only=True) as con:
            res = con.execute(
                "SELECT schema_name FROM information_schema.schemata "
                "WHERE schema_name NOT IN ('information_schema', 'pg_catalog') "
                "ORDER BY schema_name;"
            ).fetchall()
            return [r[0] for r in res]

    def list_tables(self, schema_name: Optional[str] = None) -> List[Tuple[str, str]]:
        """Lista las tablas (esquema, nombre_tabla) existentes."""
        with self.session(read_only=True) as con:
            query = (
                "SELECT table_schema, table_name FROM information_schema.tables "
                "WHERE table_schema NOT IN ('information_schema', 'pg_catalog')"
            )
            if schema_name:
                query += f" AND table_schema = '{schema_name}'"
            query += " ORDER BY table_schema, table_name;"
            return con.execute(query).fetchall()

    def get_table_row_count(self, schema_name: str, table_name: str) -> int:
        """Obtiene el conteo exacto de filas de una tabla."""
        with self.session(read_only=True) as con:
            res = con.execute(f"SELECT COUNT(*) FROM {schema_name}.{table_name};").fetchone()
            return res[0] if res else 0
