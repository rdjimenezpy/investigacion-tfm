"""Pruebas unitarias para QualityProfiler (escaneo SQL único, centinelas y escape)."""

import unittest
import duckdb

from tfm_dncp.eda.quality_profiler import QualityProfiler, _quote_ident


class TestQualityProfiler(unittest.TestCase):
    """Casos de prueba para el perfilador diagnóstico de calidad."""

    def setUp(self) -> None:
        self.con = duckdb.connect(":memory:")
        self.con.execute("CREATE SCHEMA demo;")
        self.con.execute(
            """
            CREATE TABLE demo."raw/records" (
                id VARCHAR,
                monto VARCHAR,
                nota VARCHAR,
                constante INT
            );
            INSERT INTO demo."raw/records" VALUES
                ('ocds-1', '1000', 'N/A', 1),
                ('ocds-2', '-1', NULL, 1),
                ('ocds-3', '2500', NULL, 1),
                ('ocds-4', NULL, NULL, 1);
            """
        )

    def tearDown(self) -> None:
        self.con.close()

    def test_quote_ident_rejects_injection(self) -> None:
        """Verifica validación y escape seguro de identificadores."""
        self.assertEqual(_quote_ident("raw/records"), '"raw/records"')
        with self.assertRaises(ValueError):
            _quote_ident('records"; DROP TABLE demo.raw; --')

    def test_profile_table_columns_single_scan(self) -> None:
        """Verifica completitud, cardinalidad, centinelas y clasificación de ausencia."""
        profiler = QualityProfiler(self.con)
        df = profiler.profile_table_columns("demo", "raw/records", exact_distinct=True)

        self.assertEqual(len(df), 4)
        by_col = df.set_index("Columna")

        self.assertEqual(int(by_col.loc["id", "Nulos"]), 0)
        self.assertEqual(float(by_col.loc["id", "Completitud %"]), 100.0)
        self.assertEqual(by_col.loc["id", "Diagnóstico Ausencia"], "Completo (0% Nulos)")

        self.assertEqual(int(by_col.loc["monto", "Nulos"]), 1)
        self.assertEqual(int(by_col.loc["monto", "Centinelas"]), 1)  # '-1'
        self.assertEqual(by_col.loc["monto", "Diagnóstico Ausencia"], "MAR / Dependiente (5-50%)")

        self.assertEqual(int(by_col.loc["nota", "Nulos"]), 3)
        self.assertEqual(int(by_col.loc["nota", "Centinelas"]), 1)  # 'N/A'
        self.assertEqual(by_col.loc["nota", "Diagnóstico Ausencia"], "MNAR / Estructural (>50%)")

        self.assertEqual(by_col.loc["constante", "Nivel Cardinalidad"], "Constante (<=1)")

    def test_profile_database_overview(self) -> None:
        """Verifica resumen de esquemas y conteo de filas."""
        self.con.execute("CREATE VIEW demo.v_demo AS SELECT * FROM demo.\"raw/records\";")
        profiler = QualityProfiler(self.con)
        overview = profiler.profile_database_overview(exclude_views=True)

        self.assertEqual(len(overview), 1)
        self.assertEqual(overview.loc[0, "Esquema"], "demo")
        self.assertEqual(int(overview.loc[0, "Tablas"]), 1)
        self.assertEqual(int(overview.loc[0, "Vistas Silver"]), 1)
        self.assertEqual(int(overview.loc[0, "Total Filas"]), 4)


if __name__ == "__main__":
    unittest.main()
