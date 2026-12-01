"""Inspección de Esquemas y Tablas en Bases de Datos DuckDB (EDA 2010–2026).

Verifica la cantidad de esquemas y tablas en las dos bases analíticas:
- `dncp_ocds_servicios.duckdb` (68 tablas)
- `dncp_ocds_licitaciones.duckdb` (91 tablas)
"""

from __future__ import annotations

from pathlib import Path
import duckdb

SERVICIOS_PATH = Path(r"D:\Storage\Opendata\DNCP\DuckDB\dncp_ocds_servicios.duckdb")
LICITACIONES_PATH = Path(r"D:\Storage\Opendata\DNCP\DuckDB\dncp_ocds_licitaciones.duckdb")


def inspect_schemas() -> None:
    for db_name, db_path in [
        ("servicios", SERVICIOS_PATH),
        ("licitaciones", LICITACIONES_PATH),
    ]:
        if not db_path.exists():
            print(f"Advertencia: No existe la base de datos en {db_path}")
            continue

        con = duckdb.connect(str(db_path), read_only=True)
        schemas = con.execute(
            "SELECT schema_name FROM information_schema.schemata "
            "WHERE schema_name NOT IN ('information_schema', 'pg_catalog') "
            "ORDER BY schema_name"
        ).fetchall()
        print(f"\n=== Base de Datos: {db_name} ({db_path.name}) ===")
        total_tables = 0
        for s in schemas:
            tables = con.execute(
                f"SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='{s[0]}'"
            ).fetchone()[0]
            total_tables += tables
            print(f"  Esquema: {s[0]:<25} -> {tables:>3} tablas")
        print(f"  Total tablas en {db_name}: {total_tables}")
        con.close()


if __name__ == "__main__":
    inspect_schemas()
