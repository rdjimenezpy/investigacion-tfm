"""Pruebas unitarias para el gestor de conexiones DuckDB."""

import unittest
from tfm_dncp.ingest.duckdb_manager import DuckDBManager


class TestDuckDBManager(unittest.TestCase):
    """Casos de prueba para verificar DuckDBManager y pragmas de hardware."""

    def test_duckdb_manager_in_memory(self) -> None:
        """Verifica conexión, pragmas y esquemas en base de datos en memoria."""
        mgr = DuckDBManager(db_path=":memory:")
        with mgr.session() as con:
            # Verificar pragmas aplicados
            mem_limit = con.execute("SELECT current_setting('memory_limit');").fetchone()[0]
            threads = con.execute("SELECT current_setting('threads');").fetchone()[0]
            temp_dir = con.execute("SELECT current_setting('temp_directory');").fetchone()[0]

            self.assertTrue("GB" in mem_limit or "GiB" in mem_limit)
            self.assertGreaterEqual(int(threads), 1)
            self.assertIn("duckdb_tmp", temp_dir.replace("\\", "/"))

            # Crear y verificar esquema
            con.execute("CREATE SCHEMA IF NOT EXISTS test_schema;")
            con.execute("CREATE TABLE test_schema.test_table (id INT, valor VARCHAR);")
            con.execute("INSERT INTO test_schema.test_table VALUES (1, 'demo');")

            tables = mgr.list_tables(schema_name="test_schema")
            self.assertIn(("test_schema", "test_table"), tables)

            count = mgr.get_table_row_count("test_schema", "test_table")
            self.assertEqual(count, 1)


if __name__ == "__main__":
    unittest.main()
