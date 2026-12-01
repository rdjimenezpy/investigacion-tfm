# Índice y Guía de Navegación: Documentación del EDA (DNCP/OCDS 2010–2026)

**Proyecto:** TFM — Evaluación de MSU para seleccionar características orientadas a priorizar señales de riesgo en datos abiertos de contratación pública paraguaya (2023–2026)  
**Programa:** Maestría en Inteligencia Artificial y Ciencia de Datos (MIAyCD)  
**Institución:** Universidad Nacional de Asunción — Facultad Politécnica (FP-UNA)  
**Autor:** Richard D. Jiménez-R.  
**Orientador:** Prof. Dr. Gustavo Daniel Sosa Cabrera  
**Marco Metodológico:** CRISP-DM / CRISP-ML(Q) — Fase 2: Comprensión de los Datos (EDA)

---

## Estructura Secuencial de Lectura

Esta carpeta reúne la documentación técnica y empírica del Análisis Exploratorio de Datos (EDA 2010–2026) en **5 subcarpetas ordenadas numéricamente**:

```text
docs/eda/
├── 01_planificacion/
│   └── 20261127_Plan_de_Trabajo_EDA_DNCP_OCDS.md
├── 02_arquitectura_y_modelo/
│   ├── 20261127_Modelo_de_Datos_y_Arquitectura_OCDS_DNCP.md
│   └── 20261127_Especificacion_Version_OCDS_DNCP.md
├── 03_diccionario_de_datos/
│   └── 20261127_Diccionario_Datos_OCDS_DuckDB.md
├── 04_manual_de_ejecucion/
│   └── 20261127_Manual_de_Ejecucion.md
└── 05_informe_de_hallazgos/
    ├── figuras/
    └── 20261127_Informe_Tecnico_Hallazgos_EDA_TFM.md
```

---

## Descripción y Enlaces Directos a los Documentos

### [01_planificacion/](01_planificacion/)
- **[20261127_Plan_de_Trabajo_EDA_DNCP_OCDS.md](01_planificacion/20261127_Plan_de_Trabajo_EDA_DNCP_OCDS.md):** Hoja de ruta técnica del ciclo de ingesta, auditoría y EDA (DNCP/OCDS 2010–2026), catálogo de 2,114 archivos CSV, resolución de desafíos técnicos y cronograma de trabajo.

### [02_arquitectura_y_modelo/](02_arquitectura_y_modelo/)
- **[20261127_Modelo_de_Datos_y_Arquitectura_OCDS_DNCP.md](02_arquitectura_y_modelo/20261127_Modelo_de_Datos_y_Arquitectura_OCDS_DNCP.md):** Ciclo de vida de las contrataciones, diagrama Entidad-Relación del aplanamiento OCDS, quiebre normativo Ley 2051/2003 vs. Ley 7021/2022 y arquitectura por capas en DuckDB.
- **[20261127_Especificacion_Version_OCDS_DNCP.md](02_arquitectura_y_modelo/20261127_Especificacion_Version_OCDS_DNCP.md):** Especificación de la implementación OCDS en la DNCP: versión base 1.0.0 / 1.1, prefijo OCID `ocds-03ad3f`, publicación dual (API v3 y volcados históricos) y extensiones nacionales (`lots`, `dncpContractCode`, convocatorias múltiples).

### [03_diccionario_de_datos/](03_diccionario_de_datos/)
- **[20261127_Diccionario_Datos_OCDS_DuckDB.md](03_diccionario_de_datos/20261127_Diccionario_Datos_OCDS_DuckDB.md):** Catálogo de las 159 tablas relacionales en DuckDB (210,393,237 filas), llaves primarias/foráneas, vistas tipificadas y variables candidatas para la selección de características con MSU.

### [04_manual_de_ejecucion/](04_manual_de_ejecucion/)
- **[20261127_Manual_de_Ejecucion.md](04_manual_de_ejecucion/20261127_Manual_de_Ejecucion.md):** Guía práctica para activar el entorno virtual, reproducir la ingesta y abrir los notebooks reactivos Marimo.

### [05_informe_de_hallazgos/](05_informe_de_hallazgos/)
- **[20261127_Informe_Tecnico_Hallazgos_EDA_TFM.md](05_informe_de_hallazgos/20261127_Informe_Tecnico_Hallazgos_EDA_TFM.md):** Síntesis empírica del EDA orientada a la preparación y el diseño experimental: diagnóstico de calidad, cardinalidad nominal, asimetría monetaria, esquema Positive-Unlabeled (PU) y análisis de disponibilidad en la ventana principal `2023–2026` por fecha real de convocatoria $t_0$.
