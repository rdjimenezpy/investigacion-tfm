# Scripts de la Implementación EDA (DNCP/OCDS 2010–2026)

**Proyecto:** TFM — Evaluación de MSU para seleccionar características orientadas a priorizar señales de riesgo en datos abiertos de contratación pública paraguaya (2023–2026)  
**Autor:** Richard D. Jiménez-R.  
**Orientador:** Prof. Dr. Gustavo Daniel Sosa Cabrera  
**Marco Metodológico:** CRISP-DM / CRISP-ML(Q) — Fase 2: Comprensión de los Datos (EDA)

---

## Estructura de Subcarpetas

```text
scripts/python/eda/
├── ingesta/                                     # Carga masiva de CSVs a DuckDB y vistas Plata
│   ├── ingestar_servicios.py                    # 6 servicios individuales (68 tablas | 99.5M filas)
│   └── ingestar_licitaciones.py                 # Proceso consolidado de licitaciones (91 tablas | 110.8M filas)
└── metricas/                                    # Métricas empíricas, disponibilidad t0 y figuras
    ├── extraer_metricas_informe_eda.py          # Métricas del corpus completo hacia outputs/eda/metricas/
    └── generar_disponibilidad_2023_2026.py      # Disponibilidad ventana t0 y figuras PNG del informe EDA
```

> [!NOTE]
> Las utilidades previas de control de descargas CSV y conteo rápido de esquemas (`auditar_archivos_csv_ocds.py` y `check_schemas.py`) residen fuera de la implementación EDA en [`../auditoria/`](../auditoria/).

---

## Secuencia de Ejecución para Reproducir el EDA

### 1. Ingesta a DuckDB y Despliegue de Vistas Tipificadas
```powershell
python scripts/python/eda/ingesta/ingestar_servicios.py
python scripts/python/eda/ingesta/ingestar_licitaciones.py
python -m tfm_dncp.ingest.views_manager
```

### 2. Generación de Métricas, Disponibilidad ($t_0$) y Figuras
```powershell
# Métricas del corpus completo hacia outputs/eda/metricas/metricas_eda_informe.json
python scripts/python/eda/metricas/extraer_metricas_informe_eda.py

# Disponibilidad de datos 2023-2026 por t0 hacia outputs/eda/metricas/ y figuras en docs/eda/05_informe_de_hallazgos/figuras/
python scripts/python/eda/metricas/generar_disponibilidad_2023_2026.py
```
