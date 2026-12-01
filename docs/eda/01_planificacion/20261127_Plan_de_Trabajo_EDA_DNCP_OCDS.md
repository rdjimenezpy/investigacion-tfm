# Plan de Trabajo: Ciclo Completo de Ingesta, Auditoría y EDA (DNCP/OCDS 2010–2026)

**Proyecto:** TFM — Evaluación de MSU para seleccionar características orientadas a priorizar señales de riesgo en datos abiertos de contratación pública paraguaya (2023–2026)  
**Programa:** Maestría en Inteligencia Artificial y Ciencia de Datos (MIAyCD)  
**Institución:** Universidad Nacional de Asunción — Facultad Politécnica (FP-UNA)  
**Autor:** Richard D. Jiménez-R.  
**Orientador:** Prof. Dr. Gustavo Daniel Sosa Cabrera  
**Fecha:** 27 de noviembre de 2026

---

## 1. Contexto y Objetivos

Este documento ordena el trabajo de ingesta, verificación y análisis exploratorio de datos (EDA) sobre el corpus abierto de contrataciones públicas de Paraguay publicado por la DNCP bajo el estándar OCDS para el periodo **2010–2026**.

A partir de la corrida completa sobre **2,114 archivos CSV** (`48.47 GB` sin comprimir), consolidados en DuckDB con **159 tablas** y **210,393,237 filas** (`8.20 GB`), se incorporaron la especificación oficial OCDS de la DNCP, las vistas analíticas tipificadas y la organización modular del repositorio.

### Objetivos clave
- **Ingesta íntegra en bruto (capa Bronce):** Cargar los 2,114 CSV generados con *OCDS Flatten Tool* sin truncamientos ni pérdida de filas.
- **Tipificación y vistas analíticas (capa Plata):** Resolver la lectura inicial como `VARCHAR` mediante vistas SQL con `TRY_CAST`, derivación de la fecha real de convocatoria ($t_0$), banderas `*_is_null` y detección de valores centinela.
- **Evaluación diagnóstica de calidad (6 dimensiones):** Medir completitud, consistencia, exactitud, unicidad, validez y actualidad, clasificando los faltantes en MCAR, MAR y MNAR.
- **Documentación del estándar OCDS local:** Registrar las extensiones propias de la DNCP (OCDS 1.0.0 / 1.1, prefijo `ocds-03ad3f`, `lots`, `dncpContractCode` y múltiples llamados).
- **Sustento empírico para la propuesta `TFM-01`:** Cuantificar la cardinalidad nominal, la asimetría económica, el quiebre normativo entre la Ley N.° 2051/2003 y la Ley N.° 7021/2022 y la cobertura de etiquetas de protestas y denuncias bajo un esquema Positive-Unlabeled (PU) en la ventana de estudio `2023–2026`.

---

## 2. Infraestructura y Parámetros de Cómputo

- **Equipo local:** Lenovo Slim 7 ProX (AMD Ryzen 9 6900HS 8C/16T, 32 GB RAM LPDDR5, SSD NVMe 1 TB).
- **Configuración DuckDB:** `memory_limit='16GB'`, `threads=12`, `temp_directory='D:/Temp/duckdb_tmp'`.
- **Entorno Python:** `3.14.10` en `.venv/` con el paquete `tfm-dncp` instalado en modo editable (`pip install -e .`).
- **Bases de datos DuckDB (almacenamiento desacoplado):**
  - `D:\Storage\Opendata\DNCP\DuckDB\dncp_ocds_servicios.duckdb` (`68` tablas | `99,543,137` filas | `4.10 GB`).
  - `D:\Storage\Opendata\DNCP\DuckDB\dncp_ocds_licitaciones.duckdb` (`91` tablas | `110,850,100` filas | `4.10 GB`).

---

## 3. Desafíos Técnicos Resueltos

| Desafío técnico | Observación inicial | Solución implementada |
| :--- | :--- | :--- |
| **D1: Tipificación de montos y fechas** | Montos con separadores y fechas mixtas absorbidos como `VARCHAR`. | Vistas analíticas tipificadas (`TRY_CAST`, `REPLACE` de comas, cálculo de $t_0$ y banderas de calidad). |
| **D2: Textos libres multilínea** | Tablas como `ten_enquiries` fallaron en el lector paralelo de DuckDB. | Reintento automático con `parallel=false` en los cargadores de `src/tfm_dncp/ingest/`. |
| **D3: Especificación OCDS DNCP** | Dudas sobre la versión y extensiones locales del esquema. | Verificación frente a `contrataciones.gov.py`: OCDS 1.0.0 / 1.1, prefijo `ocds-03ad3f`, `lots` y llamados múltiples. |

---

## 4. Estructura Real del Repositorio para el EDA

```text
investigacion-tfm/
├── README.md
├── configs/
│   └── eda_config.yaml
├── docs/
│   └── eda/
│       ├── README.md
│       ├── 01_planificacion/
│       │   └── 20261127_Plan_de_Trabajo_EDA_DNCP_OCDS.md
│       ├── 02_arquitectura_y_modelo/
│       │   ├── 20261127_Modelo_de_Datos_y_Arquitectura_OCDS_DNCP.md
│       │   └── 20261127_Especificacion_Version_OCDS_DNCP.md
│       ├── 03_diccionario_de_datos/
│       │   └── 20261127_Diccionario_Datos_OCDS_DuckDB.md
│       ├── 04_manual_de_ejecucion/
│       │   └── 20261127_Manual_de_Ejecucion.md
│       └── 05_informe_de_hallazgos/
│           ├── figuras/
│           └── 20261127_Informe_Tecnico_Hallazgos_EDA_TFM.md
├── notebooks/
│   ├── 01_ingesta/
│   │   └── 01_auditoria_ingesta_csv_duckdb.py
│   └── 02_eda/
│       ├── 01_eda_servicios_ocds.py
│       └── 02_eda_licitaciones_completo.py
├── sql/
│   └── eda/
│       └── vistas_analiticas_tipificadas.sql
├── src/tfm_dncp/
│   ├── config.py
│   ├── ingest/
│   │   ├── duckdb_manager.py
│   │   ├── ocds_services_loader.py
│   │   ├── ocds_licitaciones_loader.py
│   │   └── views_manager.py
│   └── eda/
│       ├── disponibilidad.py
│       ├── quality_profiler.py
│       └── schema_inspector.py
└── tests/
    └── eda/
        ├── config/
        │   └── test_config.py
        └── ingesta/
            ├── test_duckdb_manager.py
            └── test_views_manager.py
```

---

## 5. Secuencia de Trabajo Ejecutada

| Etapa | Alcance | Entregable verificable |
| :--- | :--- | :--- |
| **Paso 0** | Revisión y especificación OCDS (DNCP) | `20261127_Especificacion_Version_OCDS_DNCP.md` |
| **Paso 1** | Organización de `docs/eda/` | Estructura numerada + `docs/eda/README.md` |
| **Paso 2** | Definición de vistas tipificadas (capa Plata) | `src/tfm_dncp/ingest/views_manager.py` + `sql/` |
| **Paso 3** | Ingesta y despliegue en DuckDB | 159 tablas y vistas creadas en ambas bases |
| **Paso 4** | Modelo de datos y diccionario OCDS | Documentación de tablas y extensiones DNCP |
| **Paso 5** | Notebooks reactivos Marimo | 3 notebooks en `notebooks/01_ingesta/` y `02_eda/` |
| **Paso 6** | Disponibilidad `2023–2026` por $t_0$ e informe EDA | `disponibilidad.py` + `20261127_Informe_Tecnico_Hallazgos_EDA_TFM.md` |
| **Paso 7** | Portada del repositorio y guía de ejecución | `README.md` + `20261127_Manual_de_Ejecucion.md` |
