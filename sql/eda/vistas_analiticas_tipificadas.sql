-- ==============================================================================
-- VISTAS ANALÍTICAS TIPIFICADAS (CAPA PLATA / SILVER) - DUCKDB
-- Proyecto: TFM - Evaluación de MSU para seleccionar características orientadas
--           a priorizar señales de riesgo en contratación pública paraguaya
-- Autor: Richard D. Jiménez-R. (MIAyCD - FP-UNA)
-- Propósito: Exponer tablas OCDS con tipos nativos (DOUBLE, TIMESTAMP, INT),
--            fecha de convocatoria t0 y régimen normativo según t0 (Decreto 9823/2023).
-- ==============================================================================

-- 1. Vista Tipificada de Convocatorias / Procesos Principales
CREATE OR REPLACE VIEW licitaciones.v_records_tipificados AS
SELECT
    "compiledRelease/id" AS ocid,
    "compiledRelease/tender/id" AS tender_id,
    "compiledRelease/tender/title" AS tender_title,
    "compiledRelease/buyer/name" AS buyer_name,
    "compiledRelease/buyer/id" AS buyer_id,
    "compiledRelease/tender/procurementMethod" AS procurement_method,
    "compiledRelease/tender/procurementMethodDetails" AS procurement_method_details,
    "compiledRelease/tender/mainProcurementCategoryDetails" AS procurement_category,
    "compiledRelease/tender/status" AS tender_status,
    TRY_CAST(SUBSTRING("compiledRelease/tender/tenderPeriod/startDate", 1, 19) AS TIMESTAMP) AS tender_start_date,
    TRY_CAST(SUBSTRING("compiledRelease/tender/tenderPeriod/endDate", 1, 19) AS TIMESTAMP) AS tender_end_date,
    COALESCE(
        TRY_CAST("compiledRelease/tender/tenderPeriod/startDate" AS TIMESTAMP),
        TRY_CAST("compiledRelease/tender/datePublished" AS TIMESTAMP),
        TRY_CAST("compiledRelease/planning/estimatedDate" AS TIMESTAMP)
    ) AS t0,
    date_diff(
        'day',
        TRY_CAST(SUBSTRING("compiledRelease/tender/tenderPeriod/startDate", 1, 19) AS TIMESTAMP),
        TRY_CAST(SUBSTRING("compiledRelease/tender/tenderPeriod/endDate", 1, 19) AS TIMESTAMP)
    ) AS tender_duration_days,
    TRY_CAST(REPLACE("compiledRelease/tender/value/amount", ',', '') AS DOUBLE) AS tender_amount,
    "compiledRelease/tender/value/currency" AS tender_currency,
    CASE WHEN "compiledRelease/tender/value/amount" IS NULL THEN 1 ELSE 0 END AS tender_amount_is_null,
    CASE
        WHEN TRY_CAST(REPLACE("compiledRelease/tender/value/amount", ',', '') AS DOUBLE) <= 0 THEN 1
        ELSE 0
    END AS tender_amount_is_sentinel,
    CAST(anho_cohorte AS INT) AS anho_cohorte,
    CASE
        WHEN COALESCE(
            TRY_CAST("compiledRelease/tender/tenderPeriod/startDate" AS TIMESTAMP),
            TRY_CAST("compiledRelease/tender/datePublished" AS TIMESTAMP),
            TRY_CAST("compiledRelease/planning/estimatedDate" AS TIMESTAMP)
        ) IS NULL THEN 'Sin fecha t0'
        WHEN COALESCE(
            TRY_CAST("compiledRelease/tender/tenderPeriod/startDate" AS TIMESTAMP),
            TRY_CAST("compiledRelease/tender/datePublished" AS TIMESTAMP),
            TRY_CAST("compiledRelease/planning/estimatedDate" AS TIMESTAMP)
        ) < TIMESTAMP '2023-09-01 00:00:00' THEN 'Ley 2051/2003 (Histórico)'
        ELSE 'Ley 7021/2022 (Vigente)'
    END AS regimen_legal
FROM licitaciones.records;

-- 2. Vista Tipificada de Adjudicaciones
CREATE OR REPLACE VIEW licitaciones.v_awards_tipificados AS
SELECT
    "compiledRelease/id" AS ocid,
    "compiledRelease/awards/0/id" AS award_id,
    "compiledRelease/awards/0/status" AS award_status,
    TRY_CAST(SUBSTRING("compiledRelease/awards/0/date", 1, 19) AS TIMESTAMP) AS award_date,
    TRY_CAST(REPLACE("compiledRelease/awards/0/value/amount", ',', '') AS DOUBLE) AS award_amount,
    "compiledRelease/awards/0/value/currency" AS award_currency,
    CASE WHEN "compiledRelease/awards/0/value/amount" IS NULL THEN 1 ELSE 0 END AS award_amount_is_null,
    CASE
        WHEN TRY_CAST(REPLACE("compiledRelease/awards/0/value/amount", ',', '') AS DOUBLE) <= 0 THEN 1
        ELSE 0
    END AS award_amount_is_sentinel,
    CAST(anho_cohorte AS INT) AS anho_cohorte
FROM licitaciones.awards;

-- 3. Vista Tipificada de Proveedores Adjudicados
CREATE OR REPLACE VIEW licitaciones.v_awa_suppliers_tipificados AS
SELECT
    "compiledRelease/id" AS ocid,
    "compiledRelease/awards/0/id" AS award_id,
    "compiledRelease/awards/0/suppliers/0/id" AS supplier_id,
    "compiledRelease/awards/0/suppliers/0/name" AS supplier_name,
    CAST(anho_cohorte AS INT) AS anho_cohorte
FROM licitaciones.awa_suppliers;

-- 4. Vista Tipificada de Protestas y Denuncias (Etiqueta PU)
CREATE OR REPLACE VIEW licitaciones.v_complaints_tipificados AS
SELECT
    "compiledRelease/id" AS ocid,
    "compiledRelease/complaints/0/id" AS complaint_id,
    CAST(anho_cohorte AS INT) AS anho_cohorte
FROM licitaciones.complaints;

-- 5. Vista de Agregación Analítica Completa por Convocatoria
CREATE OR REPLACE VIEW licitaciones.v_resumen_proceso_analitico AS
WITH agg_awards AS (
    SELECT
        ocid,
        COUNT(DISTINCT award_id) AS total_adjudicaciones,
        SUM(award_amount) AS total_monto_adjudicado,
        MIN(award_amount) AS min_monto_adjudicado,
        MAX(award_amount) AS max_monto_adjudicado
    FROM licitaciones.v_awards_tipificados
    WHERE award_amount > 0
    GROUP BY ocid
),
agg_suppliers AS (
    SELECT
        ocid,
        COUNT(DISTINCT supplier_id) AS total_proveedores_unicos
    FROM licitaciones.v_awa_suppliers_tipificados
    GROUP BY ocid
),
agg_complaints AS (
    SELECT
        ocid,
        COUNT(DISTINCT complaint_id) AS total_protestas,
        1 AS has_complaint
    FROM licitaciones.v_complaints_tipificados
    GROUP BY ocid
)
SELECT
    r.ocid,
    r.tender_id,
    r.tender_title,
    r.buyer_name,
    r.buyer_id,
    r.procurement_method,
    r.procurement_method_details,
    r.procurement_category,
    r.tender_status,
    r.tender_start_date,
    r.tender_end_date,
    r.t0,
    r.tender_duration_days,
    r.tender_amount,
    COALESCE(a.total_adjudicaciones, 0) AS total_adjudicaciones,
    COALESCE(a.total_monto_adjudicado, 0.0) AS total_monto_adjudicado,
    COALESCE(s.total_proveedores_unicos, 0) AS total_proveedores_unicos,
    COALESCE(c.total_protestas, 0) AS total_protestas,
    COALESCE(c.has_complaint, 0) AS has_complaint,
    CASE
        WHEN r.tender_amount > 0 AND a.total_monto_adjudicado > 0
        THEN ROUND((r.tender_amount - a.total_monto_adjudicado) / r.tender_amount, 4)
        ELSE NULL
    END AS discount_ratio,
    r.anho_cohorte,
    r.regimen_legal
FROM licitaciones.v_records_tipificados r
LEFT JOIN agg_awards a ON r.ocid = a.ocid
LEFT JOIN agg_suppliers s ON r.ocid = s.ocid
LEFT JOIN agg_complaints c ON r.ocid = c.ocid;
