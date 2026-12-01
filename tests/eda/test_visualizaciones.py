"""Pruebas unitarias para consultas legales en disponibilidad y fábrica de figuras PNG."""

from pathlib import Path
import tempfile
import unittest

import duckdb

from tfm_dncp.eda import disponibilidad as d
from tfm_dncp.eda.visualizaciones import generar_todas_las_figuras
from tfm_dncp.ingest.views_manager import SQL_LICITACIONES_VIEWS


class TestVisualizacionesYDisponibilidad(unittest.TestCase):
    """Verifica generación reproducible de las 11 figuras PNG y métricas de régimen."""

    def setUp(self) -> None:
        self.con = duckdb.connect(":memory:")
        self.con.execute("CREATE SCHEMA licitaciones;")
        self.con.execute(
            """
            CREATE TABLE licitaciones.records (
                "compiledRelease/id" VARCHAR,
                "compiledRelease/ocid" VARCHAR,
                "compiledRelease/tender/id" VARCHAR,
                "compiledRelease/tender/title" VARCHAR,
                "compiledRelease/buyer/name" VARCHAR,
                "compiledRelease/buyer/id" VARCHAR,
                "compiledRelease/tender/procurementMethod" VARCHAR,
                "compiledRelease/tender/procurementMethodDetails" VARCHAR,
                "compiledRelease/tender/mainProcurementCategoryDetails" VARCHAR,
                "compiledRelease/tender/status" VARCHAR,
                "compiledRelease/tender/tenderPeriod/startDate" VARCHAR,
                "compiledRelease/tender/tenderPeriod/endDate" VARCHAR,
                "compiledRelease/tender/datePublished" VARCHAR,
                "compiledRelease/planning/estimatedDate" VARCHAR,
                "compiledRelease/tender/value/amount" VARCHAR,
                "compiledRelease/tender/value/currency" VARCHAR,
                filename VARCHAR,
                anho_cohorte INT
            );
            CREATE TABLE licitaciones.awards (
                "compiledRelease/id" VARCHAR,
                "compiledRelease/awards/0/id" VARCHAR,
                "compiledRelease/awards/0/status" VARCHAR,
                "compiledRelease/awards/0/date" VARCHAR,
                "compiledRelease/awards/0/value/amount" VARCHAR,
                "compiledRelease/awards/0/value/currency" VARCHAR,
                filename VARCHAR,
                anho_cohorte INT
            );
            CREATE TABLE licitaciones.awa_suppliers (
                "compiledRelease/id" VARCHAR,
                "compiledRelease/awards/0/id" VARCHAR,
                "compiledRelease/awards/0/suppliers/0/id" VARCHAR,
                "compiledRelease/awards/0/suppliers/0/name" VARCHAR,
                filename VARCHAR,
                anho_cohorte INT
            );
            CREATE TABLE licitaciones.complaints (
                "compiledRelease/id" VARCHAR,
                "compiledRelease/complaints/0/id" VARCHAR,
                filename VARCHAR,
                anho_cohorte INT
            );
            CREATE TABLE licitaciones.ten_enquiries (
                "compiledRelease/id" VARCHAR,
                "compiledRelease/tender/enquiries/0/id" VARCHAR
            );
            """
        )

        self.con.execute(
            """
            INSERT INTO licitaciones.records VALUES
                ('id-1', 'ocds-03ad3f-101', 't1', 'Hist 2018', 'Ministerio de Economía y Finanzas', 'B1',
                 'open', 'Contratación Directa', 'Bienes', 'complete',
                 '2018-05-10T09:00:00', '2018-05-20T09:00:00', NULL, NULL,
                 '50,000,000', 'PYG', 'r2018.csv', 2018),
                ('id-2', 'ocds-03ad3f-102', 't2', 'Pre-quiebre 2023', 'Universidad Nacional de Asunción (UNA)', 'B2',
                 'open', 'Concurso de Ofertas', 'Servicios', 'complete',
                 '2023-03-01T09:00:00', '2023-03-12T09:00:00', NULL, NULL,
                 '120,000,000', 'PYG', 'r2023.csv', 2024),
                ('id-3', 'ocds-03ad3f-103', 't3', 'Transición 2023', 'Ministerio de Salud Pública y Bienestar Social (MSPBS)', 'B3',
                 'open', 'Contratación Directa', 'Insumos Médicos', 'complete',
                 '2023-10-15T09:00:00', '2023-10-27T09:00:00', NULL, NULL,
                 '200,000,000', 'PYG', 'r2023.csv', 2023),
                ('id-4', 'ocds-03ad3f-104', 't4', 'Pleno 2024', 'Ministerio de Salud Pública y Bienestar Social (MSPBS)', 'B3',
                 'open', 'Menor cuantía nacional', 'Equipamiento', 'complete',
                 '2024-06-10T09:00:00', '2024-06-25T09:00:00', NULL, NULL,
                 '350,000,000', 'PYG', 'r2024.csv', 2024),
                ('id-5', 'ocds-03ad3f-105', 't5', 'Pleno 2026 no maduro', 'Presidencia de la República', 'B4',
                 'open', 'Licitación Pública Nacional', 'Obras', 'active',
                 '2026-10-15T09:00:00', '2026-10-30T09:00:00', NULL, NULL,
                 '900,000,000', 'PYG', 'r2026.csv', 2026);

            INSERT INTO licitaciones.awards VALUES
                ('id-1', 'a1', 'active', '2018-06-01', '48,000,000', 'PYG', 'a2018.csv', 2018),
                ('id-2', 'a2', 'active', '2023-04-01', '115,000,000', 'PYG', 'a2023.csv', 2023),
                ('id-3', 'a3', 'active', '2023-11-05', '195,000,000', 'PYG', 'a2023.csv', 2023),
                ('id-4', 'a4', 'active', '2024-07-05', '340,000,000', 'PYG', 'a2024.csv', 2024),
                ('id-5', 'a5', 'active', '2026-11-05', '880,000,000', 'PYG', 'a2026.csv', 2026);

            INSERT INTO licitaciones.awa_suppliers VALUES
                ('id-1', 'a1', 'S1', 'Proveedor Uno', 's2018.csv', 2018),
                ('id-4', 'a4', 'S2', 'Proveedor Dos', 's2024.csv', 2024);

            INSERT INTO licitaciones.complaints VALUES
                ('id-1', 'c1', 'c2018.csv', 2018),
                ('id-4', 'c4', 'c2024.csv', 2024);

            INSERT INTO licitaciones.ten_enquiries VALUES
                ('id-1', 'e1'),
                ('id-4', 'e4');
            """
        )
        self.con.execute(SQL_LICITACIONES_VIEWS)
        d.prepare_views(self.con)

    def tearDown(self) -> None:
        self.con.close()

    def test_new_disponibilidad_queries(self) -> None:
        """Verifica consultas comparativas Ley 2051 vs. Ley 7021, MNAR y Tukey."""
        reg = d.regime_comparison(self.con)
        self.assertEqual(set(reg["regimen_legal"]), {"Ley 2051/2003 (Histórico)", "Ley 7021/2022 (Vigente)"})

        stages = d.four_stage_evolution(self.con)
        self.assertEqual(len(stages), 4)

        mnar = d.mnar_enquiries_signal(self.con)
        self.assertGreaterEqual(len(mnar), 2)

        card = d.cardinality_summary(self.con)
        self.assertEqual(len(card), 4)

        buyers = d.top_buyers(self.con, top_n=5, scope="completo")
        self.assertIn("Ministerio de Economía y Finanzas (MEF)", set(buyers["etiqueta_corta"]))

        q6 = d.quality_6d_summary(self.con)
        self.assertEqual(len(q6), 6)

    def test_generar_todas_las_figuras_png_validos(self) -> None:
        """Verifica que la fábrica genera los 11 archivos PNG válidos no vacíos."""
        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = Path(tmpdir)
            manifest = generar_todas_las_figuras(self.con, out_dir)
            self.assertEqual(len(manifest), 11)
            for row in manifest.itertuples():
                self.assertEqual(row.Estado, "OK")
                fpath = Path(row.Ruta)
                self.assertTrue(fpath.exists())
                raw = fpath.read_bytes()
                self.assertTrue(raw.startswith(b"\x89PNG\r\n\x1a\n"))
                self.assertGreater(len(raw), 5000)


if __name__ == "__main__":
    unittest.main()
