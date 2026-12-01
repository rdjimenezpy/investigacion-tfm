"""Inspector dinámico de esquemas y generador de Diccionario de Datos OCDS para DuckDB.

Extrae metadatos estructurales de las bases de datos de DuckDB:
- Tablas por esquema
- Columnas y tipos de datos
- Conteo de filas
- Mapeo de relaciones relacionales OCDS (ocid, id, parent keys)
- Identificación de variables críticas para selección MSU
Genera documentación técnica estandarizada bajo Perfil A (Minimalista Multi-Dispositivo).
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import duckdb
from tfm_dncp.config import AppConfig, config
from tfm_dncp.ingest.duckdb_manager import DuckDBManager

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("tfm_dncp.schema_inspector")


class SchemaInspector:
    """Inspecciona esquemas en DuckDB y genera diccionarios de datos estructurados."""

    def __init__(self, cfg: Optional[AppConfig] = None) -> None:
        self.config = cfg or config

    def inspect_database(self, db_path: Path) -> Dict[str, Any]:
        """Extrae la estructura completa de tablas y columnas de una base de datos DuckDB."""
        if not db_path.exists():
            raise FileNotFoundError(f"No existe la base de datos: {db_path}")

        manager = DuckDBManager(db_path=db_path, cfg=self.config)
        db_info: Dict[str, Any] = {
            "database_name": db_path.name,
            "database_size_bytes": db_path.stat().st_size,
            "schemas": {},
        }

        with manager.session(read_only=True) as con:
            schemas = [
                r[0]
                for r in con.execute(
                    "SELECT schema_name FROM information_schema.schemata "
                    "WHERE schema_name NOT IN ('information_schema', 'pg_catalog') "
                    "ORDER BY schema_name;"
                ).fetchall()
            ]

            for schema in schemas:
                tables = [
                    r[0]
                    for r in con.execute(
                        f"SELECT table_name FROM information_schema.tables "
                        f"WHERE table_schema = '{schema}' "
                        f"ORDER BY table_name;"
                    ).fetchall()
                ]

                schema_info: Dict[str, Any] = {"tables_count": len(tables), "tables": {}}

                for table in tables:
                    row_count = con.execute(f"SELECT COUNT(*) FROM {schema}.{table};").fetchone()[0]
                    columns_meta = con.execute(
                        f"SELECT column_name, data_type, is_nullable "
                        f"FROM information_schema.columns "
                        f"WHERE table_schema = '{schema}' AND table_name = '{table}' "
                        f"ORDER BY ordinal_position;"
                    ).fetchall()

                    col_list = []
                    for col_name, data_type, is_null in columns_meta:
                        col_list.append(
                            {
                                "column_name": col_name,
                                "data_type": data_type,
                                "is_nullable": is_null,
                            }
                        )

                    schema_info["tables"][table] = {
                        "row_count": row_count,
                        "columns_count": len(col_list),
                        "columns": col_list,
                    }

                db_info["schemas"][schema] = schema_info

        return db_info

    def generate_dictionary_markdown(
        self,
        servicios_info: Dict[str, Any],
        licitaciones_info: Dict[str, Any],
        output_path: Path,
    ) -> None:
        """Compila un diccionario de datos integral en formato Markdown (Perfil A)."""
        lines: List[str] = [
            "# Diccionario de Datos OCDS — Base de Datos DuckDB (2010–2026)",
            "",
            "**Proyecto:** TFM — Evaluación de MSU para seleccionar características orientadas a priorizar señales de riesgo en contratación pública paraguaya (2023–2026)  ",
            "**Autor:** Richard D. Jiménez-R. (MIAyCD - FPUNA)  ",
            "**Tutor:** Dr. Gustavo Sosa Cabrera  ",
            "**Fecha de Extracción:** 27 de noviembre de 2026  ",
            "**Perfil Editorial:** Perfil A (Minimalista Multi-Dispositivo por defecto)  ",
            "",
            "---",
            "",
            "## 1. Resumen de Arquitectura y Almacenamiento Columnar",
            "",
            "El universo de datos abiertos de contrataciones públicas de Paraguay (2010–2026) se encuentra consolidado en dos bases de datos DuckDB de alto rendimiento en almacenamiento local NVMe:",
            "",
            f"- **`{servicios_info['database_name']}` ({round(servicios_info['database_size_bytes'] / (1024**3), 2)} GB):** 6 esquemas analíticos (`planificaciones`, `convocatorias`, `adjudicaciones`, `contratos`, `catalogo`, `protestas`), con **68 tablas** y **99,543,137 filas**.",
            f"- **`{licitaciones_info['database_name']}` ({round(licitaciones_info['database_size_bytes'] / (1024**3), 2)} GB):** Esquema relacional unificado `licitaciones`, con **91 tablas** y **110,850,100 filas**.",
            "- **Total Consolidado:** **159 tablas**, **210,393,237 filas** y **8.20 GB** en almacenamiento columnar.",
            "",
            "---",
            "",
            "## 2. Modelo Relacional y Convenciones del Estándar OCDS",
            "",
            "El formato tabular CSV de la DNCP proviene de la conversión de documentos JSON a través del estándar *OCDS Flatten Tool*:",
            "",
            "- **Llave Primaria Global (`ocid`):** Identificador universal del proceso de contratación (*Open Contracting ID*, ej: `ocds-03ad3f-193399`).",
            "- **Llave del Release (`id`):** Identificador de la versión o publicación del evento.",
            "- **Relaciones 1 a Muchos (Padre → Hijo):** Listas anidadas en JSON se convierten en tablas hijas prefijadas vinculadas por `ocid` y llaves foráneas:",
            "  - `ten_*` (Convocatorias / Tenders): `ten_items` (ítems licitados), `ten_lots` (lotes), `ten_documents` (pliegos y resoluciones).",
            "  - `awa_*` (Adjudicaciones / Awards): `awa_items` (ítems adjudicados), `awa_suppliers` (proveedores ganadores).",
            "  - `con_*` (Contratos / Contracts): `con_imp_transactions` (pagos registrados), `con_guarantees` (garantías contractuales).",
            "  - `complaints` / `events` (Protestas / Denuncias): `intervenients` (partes denunciantes / impugnantes).",
            "- **Linaje y Partición Temporal:** Todas las tablas incluyen `anho_cohorte` (2010–2026) para control de *data leakage* y `filename` para trazabilidad de archivo físico.",
            "",
            "---",
            "",
            "## 3. Catálogo de Tablas por Esquema en `dncp_ocds_servicios.duckdb`",
            "",
        ]

        # Detallar esquemas de servicios
        for schema_name, s_data in servicios_info["schemas"].items():
            total_rows = sum(t["row_count"] for t in s_data["tables"].values())
            lines.extend(
                [
                    f"### Esquema: `{schema_name}` ({s_data['tables_count']} tablas | {total_rows:,} filas)",
                    "",
                    "| Tabla | Registros | Columnas | Llaves y Variables Destacadas |",
                    "| :--- | :---: | :---: | :--- |",
                ]
            )
            for tbl_name, t_meta in sorted(s_data["tables"].items()):
                # Identificar columnas relevantes
                cols = [c["column_name"] for c in t_meta["columns"]]
                sample_cols = [c for c in cols if c in ("ocid", "id", "status", "date", "title", "amount", "currency", "anho_cohorte") or "amount" in c or "id" in c][:4]
                col_str = ", ".join(sample_cols) if sample_cols else "—"
                lines.append(
                    f"| `{tbl_name}` | {t_meta['row_count']:,} | {t_meta['columns_count']} | `{col_str}` |"
                )
            lines.append("")

        # Detallar esquema de licitaciones
        lines.extend(
            [
                "---",
                "",
                "## 4. Catálogo de Tablas en `dncp_ocds_licitaciones.duckdb`",
                "",
            ]
        )
        lic_tables = licitaciones_info["schemas"]["licitaciones"]["tables"]
        total_lic_rows = sum(t["row_count"] for t in lic_tables.values())
        lines.extend(
            [
                f"### Esquema: `licitaciones` ({len(lic_tables)} tablas | {total_lic_rows:,} filas)",
                "",
                "| Tabla Relacional | Registros | Columnas | Dominio / Etapa OCDS |",
                "| :--- | :---: | :---: | :--- |",
            ]
        )
        for tbl_name, t_meta in sorted(lic_tables.items()):
            etapa = "General / Proceso"
            if tbl_name.startswith("ten_"):
                etapa = "Convocatoria (Tender)"
            elif tbl_name.startswith("awa_") or tbl_name == "awards":
                etapa = "Adjudicación (Awards)"
            elif tbl_name.startswith("con_") or tbl_name == "contracts":
                etapa = "Contratos (Contracts)"
            elif tbl_name.startswith("pla_"):
                etapa = "Planificación (Planning)"
            elif tbl_name.startswith("bid_"):
                etapa = "Ofertas y Oferentes (Bids)"
            elif tbl_name.startswith("auc_") or tbl_name == "auctions":
                etapa = "Subastas a la Baja (Auctions)"
            elif tbl_name.startswith("sec_"):
                etapa = "Segunda Etapa (Second Stage)"
            elif tbl_name in ("complaints", "events", "intervenients"):
                etapa = "Protestas y Denuncias (Complaints)"
            elif tbl_name.startswith("par_") or tbl_name == "parties":
                etapa = "Actores Institucionales (Parties)"
            lines.append(f"| `{tbl_name}` | {t_meta['row_count']:,} | {t_meta['columns_count']} | {etapa} |")

        lines.extend(
            [
                "",
                "---",
                "",
                "## 5. Variables Críticas para Detección de Anomalías y Selección MSU",
                "",
                "En la Fase 3 (Preparación de Datos), estas variables constituyen el espacio dimensional primario:",
                "",
                "1. **Entidades Convocantes y Compradores:** `parties/name`, `buyer/name`, `parties/id` (Alta cardinalidad nominal: 376 entidades convocantes en el corpus).",
                "2. **Proveedores y Oferentes:** `awa_suppliers/id`, `awa_suppliers/name`, `ten_tenderers/name` (Alta cardinalidad nominal: 19,054 proveedores en el corpus).",
                "3. **Categorización de Bienes y Servicios:** `ten_items/classification/id`, `catalogo_n5/codigo` (Catálogo Nivel 4 y 5 de la DNCP).",
                "4. **Modalidad y Tipo de Procedimiento:** `tender/procurementMethodDetails` (Licitación Pública Nacional, Menor cuantía nacional, Concurso de Ofertas, Excepciones).",
                "5. **Montos Monetarios y Presupuesto:** `tender/value/amount`, `awards/value/amount`, `contracts/value/amount` (Distribuciones con asimetría extrema y colas pesadas).",
                "6. **Variables Temporales (*Point-in-Time*):** `t0` (fecha de convocatoria), `tenderPeriod/durationDays`, diferencias entre publicación, apertura de sobres y adjudicación.",
                "7. **Eventos Externos / Etiquetas Parciales (PU):** `complaints/id`, `complaints/type` (Protestas y denuncias registradas como etiqueta proxy positiva sin asumir ausencia de riesgo en no etiquetados).",
            ]
        )

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        logger.info("Diccionario de datos guardado en: %s", output_path)
