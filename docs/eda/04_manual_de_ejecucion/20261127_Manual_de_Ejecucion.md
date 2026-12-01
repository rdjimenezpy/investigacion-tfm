# Manual de Ejecución para Reproducir el Laboratorio

**Proyecto:** TFM — Evaluación de MSU para seleccionar características orientadas a priorizar señales de riesgo en datos abiertos de contratación pública paraguaya (2023–2026)  
**Programa:** Maestría en Inteligencia Artificial y Ciencia de Datos (MIAyCD)  
**Institución:** Universidad Nacional de Asunción — Facultad Politécnica (FP-UNA)  
**Autor:** Richard D. Jiménez-R.  
**Orientador:** Prof. Dr. Gustavo Daniel Sosa Cabrera  
**Fecha:** 27 de noviembre de 2026

---

## 1. Arquitectura de Datos del Laboratorio

```mermaid
flowchart TD
    subgraph Bronze["1. Capa Bronce (CSV en Bruto - Solo Lectura)"]
        CSV["2,114 Archivos CSV (48.47 GB)<br>D:\Storage\Opendata\DNCP\OCDS\ (2010–2026)"]
    end

    subgraph Silver["2. Capa Plata (DuckDB 2.0.1 - Columnar)"]
        D1["dncp_ocds_servicios.duckdb<br>(68 tablas | 99.5M filas | 4.10 GB)"]
        D2["dncp_ocds_licitaciones.duckdb<br>(91 tablas | 110.8M filas | 4.10 GB)"]
        V["Vistas Analíticas Tipificadas<br>(v_records_tipificados, v_resumen_proceso_analitico)"]
    end

    subgraph Gold["3. Exploración y Salidas (Marimo y JSON)"]
        M1["01_auditoria_ingesta_csv_duckdb.py"]
        M2["01_eda_servicios_ocds.py"]
        M3["02_eda_licitaciones_completo.py"]
    end

    CSV --> D1 & D2
    D1 & D2 --> V
    V --> M1 & M2 & M3
```

---

## 2. Estructura Organizada del Repositorio

El repositorio segrega código fuente, configuraciones, notebooks reactivos y documentación técnica:

```text
investigacion-tfm/
├── README.md
├── configs/
│   └── eda_config.yaml
├── docs/
│   └── eda/
│       ├── README.md
│       ├── 01_planificacion/
│       ├── 02_arquitectura_y_modelo/
│       ├── 03_diccionario_de_datos/
│       ├── 04_manual_de_ejecucion/
│       └── 05_informe_de_hallazgos/
├── notebooks/
│   ├── 01_ingesta/
│   └── 02_eda/
├── outputs/
│   └── eda/
│       ├── ingesta/
│       ├── metadatos/
│       └── metricas/
├── sql/
│   └── eda/
│       └── vistas_analiticas_tipificadas.sql
├── src/tfm_dncp/
│   ├── config.py
│   ├── ingest/
│   └── eda/
└── tests/
    └── eda/
        ├── config/
        └── ingesta/
```

---

## 3. Guía Paso a Paso para Reproducir el Laboratorio

### Requisitos de Hardware y Entorno
- **SO:** Windows 11 / Linux (WSL2) / macOS.
- **Python:** `3.14.x` con entorno virtual activo en `.venv/`.
- **DuckDB:** `2.0.1` o superior.
- **Memoria RAM recomendada:** 16 GB o superior (DuckDB configurado a `16GB` y `12` hilos).

### Paso 1: Activación y Configuración del Entorno
```powershell
# En Windows PowerShell 5.1:
Copy-Item .env.example .env
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1

# Instalar paquete local en modo editable
pip install -e .
```

### Paso 2: Ingesta Masiva, Vistas Tipificadas y Métricas de Disponibilidad
```powershell
# 1. Ingestar los 6 servicios individuales (68 tablas | 99.5M filas):
python scripts/python/eda/ingesta/ingestar_servicios.py

# 2. Ingestar el proceso completo de licitaciones (91 tablas | 110.8M filas):
python scripts/python/eda/ingesta/ingestar_licitaciones.py

# 3. Desplegar vistas analíticas tipificadas (con fecha t0 y corte normativo):
python -m tfm_dncp.ingest.views_manager

# 4. Extraer métricas del informe y generar disponibilidad/figuras (ventana 2023-2026 por t0):
python scripts/python/eda/metricas/extraer_metricas_informe_eda.py
python scripts/python/eda/metricas/generar_disponibilidad_2023_2026.py
```

### Paso 3: Exploración Interactiva en Notebooks Marimo
```powershell
# 1. Auditoría y conciliación CSV -> DuckDB:
marimo edit notebooks/01_ingesta/01_auditoria_ingesta_csv_duckdb.py

# 2. EDA de servicios individuales:
marimo edit notebooks/02_eda/01_eda_servicios_ocds.py

# 3. EDA de licitaciones, quiebre t0 y esquema PU:
marimo edit notebooks/02_eda/02_eda_licitaciones_completo.py
```

### Paso 4: Ejecución de las Pruebas Unitarias
```powershell
python -m unittest discover tests -v
```

---

## 4. Consulta de la Documentación Técnica del EDA (2010–2026)

Orden de lectura recomendado:
1. **Planificación:** [20261127_Plan_de_Trabajo_EDA_DNCP_OCDS.md](../01_planificacion/20261127_Plan_de_Trabajo_EDA_DNCP_OCDS.md)
2. **Especificación OCDS:** [20261127_Especificacion_Version_OCDS_DNCP.md](../02_arquitectura_y_modelo/20261127_Especificacion_Version_OCDS_DNCP.md)
3. **Modelo de Datos y Arquitectura:** [20261127_Modelo_de_Datos_y_Arquitectura_OCDS_DNCP.md](../02_arquitectura_y_modelo/20261127_Modelo_de_Datos_y_Arquitectura_OCDS_DNCP.md)
4. **Diccionario de Datos:** [20261127_Diccionario_Datos_OCDS_DuckDB.md](../03_diccionario_de_datos/20261127_Diccionario_Datos_OCDS_DuckDB.md)
5. **Informe de Hallazgos EDA:** [20261127_Informe_Tecnico_Hallazgos_EDA_TFM.md](../05_informe_de_hallazgos/20261127_Informe_Tecnico_Hallazgos_EDA_TFM.md)
