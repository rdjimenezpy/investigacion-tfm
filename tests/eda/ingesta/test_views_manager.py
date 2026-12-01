"""Pruebas unitarias para el gestor de vistas analíticas tipificadas."""

import unittest
import duckdb
from tfm_dncp.ingest.views_manager import SQL_LICITACIONES_VIEWS


class TestViewsManager(unittest.TestCase):
    """Casos de prueba para verificar la creación sintáctica y lógica de vistas analíticas."""

    def test_views_creation_syntax(self) -> None:
        """Verifica compilación, cálculo de t0 y corte normativo por t0 sobre tablas sintéticas."""
        con = duckdb.connect(":memory:")
        con.execute("CREATE SCHEMA licitaciones;")

        con.execute("""
            CREATE TABLE licitaciones.records (
                "compiledRelease/id" VARCHAR,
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
        """)

        con.execute("""
            INSERT INTO licitaciones.records VALUES (
                'ocds-03ad3f-100', 'ten-100', 'Licitacion Pre-Quiebre', 'Ministerio Demo', 'BUYER-01',
                'open', 'LPN', 'Bienes', 'complete',
                '2023-01-15T09:00:00-03:00', '2023-02-15T09:00:00-03:00', NULL, NULL,
                '1,500,000.00', 'PYG', 'rec_2023.csv', 2024
            ), (
                'ocds-03ad3f-200', 'ten-200', 'Licitacion Post-Quiebre', 'Ministerio Demo', 'BUYER-01',
                'open', 'Menor cuantia nacional', 'Servicios', 'active',
                NULL, NULL, '2023-09-15T10:00:00-03:00', NULL,
                '2,000,000.00', 'PYG', 'rec_2023.csv', 2023
            );
            INSERT INTO licitaciones.awards VALUES (
                'ocds-03ad3f-100', 'awa-100', 'active',
                '2023-03-01T10:00:00-03:00', '1,400,000.00', 'PYG', 'awa_2023.csv', 2023
            );
            INSERT INTO licitaciones.awa_suppliers VALUES (
                'ocds-03ad3f-100', 'awa-100', 'RUC-80001', 'Empresa Proveedora SA', 'sup_2023.csv', 2023
            );
            INSERT INTO licitaciones.complaints VALUES (
                'ocds-03ad3f-100', 'comp-01', 'comp_2023.csv', 2023
            );
        """)

        con.execute(SQL_LICITACIONES_VIEWS)

        rows = con.execute("""
            SELECT ocid, buyer_name, tender_amount, total_monto_adjudicado, has_complaint, discount_ratio, regimen_legal
            FROM licitaciones.v_resumen_proceso_analitico
            ORDER BY ocid
        """).fetchall()

        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0][0], "ocds-03ad3f-100")
        self.assertEqual(rows[0][1], "Ministerio Demo")
        self.assertEqual(rows[0][2], 1500000.0)
        self.assertEqual(rows[0][3], 1400000.0)
        self.assertEqual(rows[0][4], 1)
        self.assertAlmostEqual(rows[0][5], 0.0667, places=4)
        self.assertEqual(rows[0][6], "Ley 2051/2003 (Histórico)")

        # Aunque anho_cohorte sea 2023, t0 >= 2023-09-01 clasifica bajo Ley 7021/2022
        self.assertEqual(rows[1][0], "ocds-03ad3f-200")
        self.assertEqual(rows[1][6], "Ley 7021/2022 (Vigente)")

        con.close()


if __name__ == "__main__":
    unittest.main()
