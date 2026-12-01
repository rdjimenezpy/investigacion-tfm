# Laboratorio Reproducible de Investigación — TFM (MIAyCD - FP-UNA)

**Evaluación de MSU para seleccionar características orientadas a priorizar señales de riesgo en datos abiertos de contratación pública paraguaya (2023–2026)**

- **Autor:** Richard D. Jiménez-R. ([rjimenez@pol.una.py](mailto:rjimenez@pol.una.py) · ORCID: [0009-0001-9452-5320](https://orcid.org/0009-0001-9452-5320))
- **Orientador:** Prof. Dr. Gustavo Daniel Sosa Cabrera ([gdsosa@pol.una.py](mailto:gdsosa@pol.una.py) · ORCID: [0000-0002-9637-4319](https://orcid.org/0000-0002-9637-4319))
- **Institución:** Facultad Politécnica, Universidad Nacional de Asunción (FP-UNA)
- **Programa:** Maestría Profesional en Inteligencia Artificial y Ciencia de Datos (MIAyCD)
- **Marco Metodológico:** CRISP-DM / CRISP-ML(Q) — Etapa 1 (`TFM-01` Rev00) · Fase 2 (EDA) completada
- **Licencia:** Código bajo [LICENSE](LICENSE) · Datos abiertos DNCP/OCDS bajo CC BY 4.0

**Navegación rápida:** [Contexto e Hipótesis](#1-contexto-científico-y-alcance) · [Organización del Repositorio](#2-organización-del-repositorio) · [Código vs. Datos](#3-frontera-código-vs-datos) · [Inicio Rápido](#4-inicio-rápido) · [Estado del Proyecto](#5-estado-del-proyecto)

---

## 1. Contexto Científico y Alcance

Este repositorio reúne el código, los notebooks interactivos y la documentación técnica del Trabajo Final de Maestría orientado a evaluar si la selección de características mediante **Incertidumbre Simétrica Multivariante (MSU)** aporta valor en la priorización de señales de riesgo sobre datos abiertos de la Dirección Nacional de Contrataciones Públicas (**DNCP**) de Paraguay, publicados bajo el estándar **OCDS 1.0.0 / 1.1** (prefijo global `ocds-03ad3f`).

A partir del análisis exploratorio completo del corpus histórico (`2010–2026`, `251,234` registros de procesos / `242,230` llamados únicos), se documentaron cuatro características clave del problema:

1. **Alta cardinalidad nominal:** `19,054` proveedores únicos (`awa_suppliers/name`), `376` entidades convocantes (`buyer/name`) y `212` rubros. Las representaciones dispersas clásicas sobre estos atributos generan miles de columnas con escasa densidad informativa.
2. **Asimetría económica marcada:** en las adjudicaciones positivas (`304,743` registros), la media aritmética (`981.35 M Gs.`) es **20.3×** mayor que la mediana (`48.23 M Gs.`), por lo que el análisis y el preprocesamiento se apoyan en estadísticos robustos (mediana, IQR, MAD y transformaciones logarítmicas).
3. **Etiquetado parcial Positive-Unlabeled (PU):** los registros de protestas y denuncias constituyen la señal proxy positiva observada. En la ventana principal **2023–2026** (delimitada por fecha real de convocatoria $t_0$ y cubierta al `26/11/2026`), se registran **36,178 procesos** (`46,473` adjudicaciones y `4,662` proveedores distintos), de los cuales **2,397** presentan protesta o denuncia (**6.63%**, razón `1:14.1`; frente a `3.904%` en el histórico `2010–2026`). La ausencia de denuncia se trata como observación no etiquetada, nunca como prueba de regularidad.
4. **Quiebre normativo y deriva de concepto:** la transición desde la **Ley N.° 2051/2003** (`7,876` procesos en ene.–ago. 2023) hacia la **Ley N.° 7021/2022** —formalizada por el **Decreto N.° 9823/2023** con aplicación efectiva desde **septiembre de 2023** (`28,302` procesos en sep. 2023–2026, y quiebre operativo observable el `07/02/2024` con *Menor cuantía nacional* = `70.82%`)— exige partición temporal estricta por $t_0$ y una ventana de maduración $\Delta_{\text{mad}} = 60$ días ($t_0 \le 27/09/2026$ para métricas PU en prueba fuera de tiempo).

El estudio compara de forma controlada modelos sin selección de características, filtros convencionales (`SU`/`MI`) y dos modalidades de **MSU** (estructural no supervisada y guiada por etiquetas PU *in-fold*), manteniendo iguales la representación, el algoritmo, las particiones temporales y la cuota de revisión $k$. La réplica de **Niessen et al. (2020)** se incluye como referencia histórica complementaria y `RFMSU` como análisis exploratorio, reportando los resultados con neutralidad respecto a la hipótesis nula y bajo las pautas de los Arts. 126 y 133 de la Ley N.° 7021/2022 (apoyo a revisión humana, sin atribución automática de fraude ni integración al SICP).

---

## 2. Organización del Repositorio

La estructura separa el código fuente modular, los notebooks exploratorios, las consultas SQL y la documentación técnica del EDA:

| Ruta | Propósito | Enlaces clave |
| :--- | :--- | :--- |
| [`src/tfm_dncp/`](src/tfm_dncp/) | Paquete Python instalable (`tfm-dncp`) | [`config.py`](src/tfm_dncp/config.py) · [`ingest/`](src/tfm_dncp/ingest/) · [`eda/`](src/tfm_dncp/eda/) · [`features/`](src/tfm_dncp/features/) · [`models/`](src/tfm_dncp/models/) |
| [`notebooks/`](notebooks/) | Notebooks reactivos **Marimo** (`.py`) por fase | [`01_ingesta/`](notebooks/01_ingesta/) · [`02_eda/`](notebooks/02_eda/) · [`03_preparacion/`](notebooks/03_preparacion/) · [`04_modelado/`](notebooks/04_modelado/) |
| [`docs/eda/`](docs/eda/) | Documentación técnica y hallazgos del EDA | [Índice EDA](docs/eda/README.md) · [Plan](docs/eda/01_planificacion/20261127_Plan_de_Trabajo_EDA_DNCP_OCDS.md) · [Arquitectura](docs/eda/02_arquitectura_y_modelo/20261127_Modelo_de_Datos_y_Arquitectura_OCDS_DNCP.md) · [Diccionario](docs/eda/03_diccionario_de_datos/20261127_Diccionario_Datos_OCDS_DuckDB.md) · [Hallazgos](docs/eda/05_informe_de_hallazgos/20261127_Informe_Tecnico_Hallazgos_EDA_TFM.md) |
| [`sql/`](sql/) | Consultas analíticas y vistas tipificadas DuckDB | [`eda/vistas_analiticas_tipificadas.sql`](sql/eda/vistas_analiticas_tipificadas.sql) |
| [`scripts/`](scripts/) | Scripts operativos segregados por entorno | [`powershell/`](scripts/powershell/) · [`python/eda/`](scripts/python/eda/) · [`python/auditoria/`](scripts/python/auditoria/) · [`bash/`](scripts/bash/) |
| [`configs/`](configs/) | Parámetros declarativos del pipeline | [`eda_config.yaml`](configs/eda_config.yaml) |
| [`tests/`](tests/) | Pruebas unitarias organizadas por etapa (EDA) | [`eda/config/test_config.py`](tests/eda/config/test_config.py) · [`eda/ingesta/test_duckdb_manager.py`](tests/eda/ingesta/test_duckdb_manager.py) · [`eda/ingesta/test_views_manager.py`](tests/eda/ingesta/test_views_manager.py) |
| Raíz | Empaquetado, variables de ejemplo y directrices | [`pyproject.toml`](pyproject.toml) · [`requirements.txt`](requirements.txt) · [`.env.example`](.env.example) · [`AGENTS.md`](AGENTS.md) · [`Makefile`](Makefile) |

### Documentación del EDA (`docs/eda/`)

1. [**01_planificacion/**](docs/eda/01_planificacion): Plan de trabajo de ingesta, auditoría y catálogo de 2,114 archivos CSV.
2. [**02_arquitectura_y_modelo/**](docs/eda/02_arquitectura_y_modelo): Ciclo de vida OCDS, modelo Entidad-Relación, especificación DNCP (`ocds-03ad3f`, `lots`, `dncpContractCode`) y arquitectura por capas.
3. [**03_diccionario_de_datos/**](docs/eda/03_diccionario_de_datos): Catálogo de las `159` tablas DuckDB (`210,393,237` filas), vistas tipificadas y variables candidatas para MSU.
4. [**04_manual_de_ejecucion/**](docs/eda/04_manual_de_ejecucion): Pasos para reproducir el entorno, la ingesta y los notebooks Marimo.
5. [**05_informe_de_hallazgos/**](docs/eda/05_informe_de_hallazgos): Síntesis empírica del EDA, figuras en [`figuras/`](docs/eda/05_informe_de_hallazgos/figuras/) y análisis de disponibilidad en la ventana `2023–2026` por $t_0$.

---

## 3. Frontera Código vs. Datos

Por higiene de control de versiones (ver [`.gitignore`](.gitignore)), los datos abiertos descargados y las bases analíticas residen en almacenamiento local desacoplado fuera de Git:

- **Datos brutos y bases DuckDB:** `2,114` CSVs (`48.47 GB`) y dos bases DuckDB (`8.20 GB`, `159` tablas, `210,393,237` filas entre servicios individuales y licitaciones), referenciados mediante variables en `.env`.
- **Artefactos locales excluidos:** `.venv/`, `.env`, `outputs/` (subcarpetas `eda/{ingesta,metadatos,metricas}/`), `baseline/` (referencias previas de terceros) y `.agents/skills/`.

---

## 4. Inicio Rápido

Requisitos principales: **Python 3.14+**, **DuckDB 2.0.1**, **Marimo 0.25.2**, **Polars 2.1.0** y **scikit-learn 1.9.1** (ver [`pyproject.toml`](pyproject.toml)).

```powershell
# 1. Crear archivo de entorno local a partir de la plantilla
Copy-Item .env.example .env

# 2. Activar entorno virtual e instalar el paquete en modo editable
.\.venv\Scripts\Activate.ps1
pip install -e .

# 3. Ejecutar la suite de pruebas unitarias
python -m unittest discover tests -v

# 4. Abrir un notebook reactivo Marimo (ejemplo: EDA de licitaciones)
marimo edit notebooks/02_eda/02_eda_licitaciones_completo.py
```

Para el procedimiento completo de descarga, ingesta y generación de métricas de disponibilidad, consultar el [Manual de Ejecución](docs/eda/04_manual_de_ejecucion/20261127_Manual_de_Ejecucion.md).

---

## 5. Estado del Proyecto

| Fase CRISP-DM / CRISP-ML(Q) | Estado | Hitos principales |
| :--- | :--- | :--- |
| **1. Comprensión del Negocio** | En revisión (`TFM-01`) | Propuesta `TFM-01` (Rev00) preparada para revisión del orientador; marco legal Ley 2051/2003 vs. Ley 7021/2022 delimitado. |
| **2. Comprensión de los Datos (EDA)** | **Completada** | `2,114` CSVs ingeridos en DuckDB; auditoría de calidad, cardinalidad, asimetría y disponibilidad `2023–2026` por $t_0$ documentadas. |
| **3. Preparación de los Datos** | Próximo paso | Construcción de variables *point-in-time* por $t_0$, discretización *in-fold* sin fuga y cálculo de MSU ($k \in \{2, 3, 4\}$). |
| **4–6. Modelado, Evaluación y Prototipo** | Pendiente | Comparación controlada (sin selección, SU/MI, MSU), referencia histórica Niessen et al. (2020), análisis exploratorio RFMSU y prototipo explicable (`ocid` + SHAP). |
