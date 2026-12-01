"""Auditoría de Archivos CSV OCDS - DNCP (Implementación EDA 2010–2026).

Script para auditar y cuantificar la cantidad y el tamaño en disco (MB)
de los 2,114 archivos CSV generados por año (2010–2026) en las carpetas base OCDS,
actualizando la planilla de control de ejecución y trazabilidad:
`D:\\Storage\\Opendata\\DNCP\\OCDS\\20261127_Resumen_de_Ejecucion.xlsx`.
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import openpyxl

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("auditoria_csv")

DEFAULT_EXCEL_PATH = Path(r"D:\Storage\Opendata\DNCP\OCDS\20261127_Resumen_de_Ejecucion.xlsx")
DEFAULT_BASE_DIR = Path(r"D:\Storage\Opendata\DNCP\OCDS")


def auditar_carpeta_anho(directorio: Path) -> Tuple[int, float]:
    """Cuenta los archivos .csv en el directorio y calcula su tamaño total en MB.

    Args:
        directorio: Ruta al directorio anual específico.

    Returns:
        Tuple (conteo_csv, tamano_total_mb redondeado a 2 decimales).
    """
    if not directorio.exists() or not directorio.is_dir():
        return 0, 0.0

    archivos_csv = list(directorio.glob("*.csv"))
    conteo = len(archivos_csv)
    total_bytes = sum(f.stat().st_size for f in archivos_csv)
    tamano_mb = round(total_bytes / (1024 * 1024), 2)
    return conteo, tamano_mb


def auditar_todos_los_anhos(directorio_base: Path) -> Dict[str, Tuple[int, float]]:
    """Audita todos los subdirectorios anuales de un directorio base.

    Args:
        directorio_base: Carpeta que contiene las subcarpetas de años (ej: Planificaciones).

    Returns:
        Diccionario { '2010': (conteo, tamano_mb), ... }
    """
    resultados: Dict[str, Tuple[int, float]] = {}
    if not directorio_base.exists():
        logger.warning("Directorio base no encontrado: %s", directorio_base)
        return resultados

    for item in directorio_base.iterdir():
        if item.is_dir():
            anho_str = item.name.strip()
            conteo, tamano_mb = auditar_carpeta_anho(item)
            resultados[anho_str] = (conteo, tamano_mb)

    return resultados


def actualizar_hoja_estandar(
    ws: openpyxl.worksheet.worksheet.Worksheet,
    datos_anho: Dict[str, Tuple[int, float]],
    col_anho_idx: int = 1,
    col_csv_idx: int = 7,
    col_tam_idx: int = 8,
) -> int:
    """Actualiza una hoja estándar donde cada fila representa un año.

    Args:
        ws: Hoja de trabajo openpyxl.
        datos_anho: Diccionario { '2010': (conteo, tamano_mb), ... }
        col_anho_idx: Índice de columna para el año (1-based).
        col_csv_idx: Índice de columna para ArchivosCSV (1-based).
        col_tam_idx: Índice de columna para TamanoCSV (MB) (1-based).

    Returns:
        Cantidad de filas actualizadas.
    """
    filas_modificadas = 0
    for r in range(2, ws.max_row + 1):
        val_anho = ws.cell(r, col_anho_idx).value
        if val_anho is None:
            continue
        anho_str = str(val_anho).strip()
        if anho_str in datos_anho:
            conteo, tamano_mb = datos_anho[anho_str]
            ws.cell(r, col_csv_idx).value = conteo
            ws.cell(r, col_tam_idx).value = tamano_mb
            filas_modificadas += 1
    return filas_modificadas


def actualizar_hoja_catalogo(
    ws: openpyxl.worksheet.worksheet.Worksheet,
    datos_nivel_4: Dict[str, Tuple[int, float]],
    datos_nivel_5: Dict[str, Tuple[int, float]],
    col_nivel_idx: int = 1,
    col_anho_idx: int = 2,
    col_csv_idx: int = 8,
    col_tam_idx: int = 9,
) -> int:
    """Actualiza la hoja CATALOGO discriminando por la columna Nivel.

    Args:
        ws: Hoja de trabajo CATALOGO.
        datos_nivel_4: Datos de auditoría para Nivel_4.
        datos_nivel_5: Datos de auditoría para Nivel_5.

    Returns:
        Cantidad de filas actualizadas.
    """
    filas_modificadas = 0
    for r in range(2, ws.max_row + 1):
        val_nivel = ws.cell(r, col_nivel_idx).value
        val_anho = ws.cell(r, col_anho_idx).value
        if val_nivel is None or val_anho is None:
            continue

        nivel_str = str(val_nivel).strip()
        anho_str = str(val_anho).strip()

        datos_fuente = None
        if "4" in nivel_str:
            datos_fuente = datos_nivel_4
        elif "5" in nivel_str:
            datos_fuente = datos_nivel_5

        if datos_fuente and anho_str in datos_fuente:
            conteo, tamano_mb = datos_fuente[anho_str]
            ws.cell(r, col_csv_idx).value = conteo
            ws.cell(r, col_tam_idx).value = tamano_mb
            filas_modificadas += 1

    return filas_modificadas


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Audita archivos CSV OCDS y actualiza el libro Excel de control."
    )
    parser.add_argument(
        "--excel-path",
        type=Path,
        default=DEFAULT_EXCEL_PATH,
        help="Ruta al archivo Excel Resumen de Ejecucion",
    )
    parser.add_argument(
        "--base-dir",
        type=Path,
        default=DEFAULT_BASE_DIR,
        help="Directorio raíz que contiene las carpetas OCDS",
    )
    args = parser.parse_args()

    excel_path: Path = args.excel_path
    base_dir: Path = args.base_dir

    logger.info("=== INICIANDO AUDITORÍA DE ARCHIVOS CSV OCDS ===")
    logger.info("Directorio base OCDS: %s", base_dir)
    logger.info("Archivo Excel objetivo: %s", excel_path)

    if not excel_path.exists():
        logger.error("No se encontró el archivo Excel en: %s", excel_path)
        sys.exit(1)

    # 1. Definir mapeo de directorios
    mapeo_directorios = {
        "PLANIFICACIONES": base_dir / "Planificaciones",
        "CONVOCATORIAS": base_dir / "Convocatorias",
        "ADJUDICACIONES": base_dir / "Adjudicaciones",
        "CONTRATOS": base_dir / "Contratos",
        "CATALOGO_NIVEL_4": base_dir / "Catalogo" / "Nivel_4",
        "CATALOGO_NIVEL_5": base_dir / "Catalogo" / "Nivel_5",
        "PROTESTAS_DENUNCIAS": base_dir / "Protestas_denuncias",
        "LICITACIONES": base_dir / "Licitaciones",
    }

    # 2. Auditar cada sección en disco
    auditorias: Dict[str, Dict[str, Tuple[int, float]]] = {}
    for seccion, ruta in mapeo_directorios.items():
        logger.info("Auditando directorio: %s (%s)", seccion, ruta)
        res = auditar_todos_los_anhos(ruta)
        total_archivos = sum(c for c, _ in res.values())
        total_mb = sum(m for _, m in res.values())
        logger.info(
            "  -> %d años encontrados. Total CSV: %d, Tamaño total: %.2f MB",
            len(res),
            total_archivos,
            total_mb,
        )
        auditorias[seccion] = res

    # 3. Cargar libro Excel y actualizar
    logger.info("Cargando libro Excel: %s", excel_path)
    wb = openpyxl.load_workbook(excel_path)

    # Validar y actualizar PLANIFICACIONES
    if "PLANIFICACIONES" in wb.sheetnames:
        logger.info("Actualizando hoja PLANIFICACIONES...")
        f = actualizar_hoja_estandar(
            wb["PLANIFICACIONES"],
            auditorias["PLANIFICACIONES"],
            col_anho_idx=1,
            col_csv_idx=7,
            col_tam_idx=8,
        )
        logger.info("  -> Filas actualizadas: %d", f)

    # Validar y actualizar CONVOCATORIAS
    if "CONVOCATORIAS" in wb.sheetnames:
        logger.info("Actualizando hoja CONVOCATORIAS...")
        f = actualizar_hoja_estandar(
            wb["CONVOCATORIAS"],
            auditorias["CONVOCATORIAS"],
            col_anho_idx=1,
            col_csv_idx=7,
            col_tam_idx=8,
        )
        logger.info("  -> Filas actualizadas: %d", f)

    # Validar y actualizar ADJUDICACIONES
    if "ADJUDICACIONES" in wb.sheetnames:
        logger.info("Actualizando hoja ADJUDICACIONES...")
        f = actualizar_hoja_estandar(
            wb["ADJUDICACIONES"],
            auditorias["ADJUDICACIONES"],
            col_anho_idx=1,
            col_csv_idx=7,
            col_tam_idx=8,
        )
        logger.info("  -> Filas actualizadas: %d", f)

    # Validar y actualizar CONTRATOS
    if "CONTRATOS" in wb.sheetnames:
        logger.info("Actualizando hoja CONTRATOS...")
        f = actualizar_hoja_estandar(
            wb["CONTRATOS"],
            auditorias["CONTRATOS"],
            col_anho_idx=1,
            col_csv_idx=7,
            col_tam_idx=8,
        )
        logger.info("  -> Filas actualizadas: %d", f)

    # Validar y actualizar CATALOGO
    if "CATALOGO" in wb.sheetnames:
        logger.info("Actualizando hoja CATALOGO...")
        f = actualizar_hoja_catalogo(
            wb["CATALOGO"],
            auditorias["CATALOGO_NIVEL_4"],
            auditorias["CATALOGO_NIVEL_5"],
            col_nivel_idx=1,
            col_anho_idx=2,
            col_csv_idx=8,
            col_tam_idx=9,
        )
        logger.info("  -> Filas actualizadas: %d", f)

    # PROVEEDORES: No aplica (se informa por registro)
    logger.info("Hoja PROVEEDORES: Omitida según requerimiento (NO APLICA).")

    # Validar y actualizar PROTESTAS_DENUNCIAS
    if "PROTESTAS_DENUNCIAS" in wb.sheetnames:
        logger.info("Actualizando hoja PROTESTAS_DENUNCIAS...")
        f = actualizar_hoja_estandar(
            wb["PROTESTAS_DENUNCIAS"],
            auditorias["PROTESTAS_DENUNCIAS"],
            col_anho_idx=1,
            col_csv_idx=7,
            col_tam_idx=8,
        )
        logger.info("  -> Filas actualizadas: %d", f)

    # Validar y actualizar LICITACIONES
    if "LICITACIONES" in wb.sheetnames:
        logger.info("Actualizando hoja LICITACIONES...")
        f = actualizar_hoja_estandar(
            wb["LICITACIONES"],
            auditorias["LICITACIONES"],
            col_anho_idx=1,
            col_csv_idx=7,
            col_tam_idx=8,
        )
        logger.info("  -> Filas actualizadas: %d", f)

    # Guardar cambios
    wb.save(excel_path)
    logger.info("Cambios guardados con éxito en: %s", excel_path)
    logger.info("=== AUDITORÍA FINALIZADA EXITOSAMENTE ===")


if __name__ == "__main__":
    main()
