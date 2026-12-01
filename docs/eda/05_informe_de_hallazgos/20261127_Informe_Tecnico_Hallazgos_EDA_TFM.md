# Informe Técnico: Evidencia Empírica y Hallazgos del EDA (DNCP/OCDS 2010–2026)

**Proyecto:** TFM — Evaluación de MSU para seleccionar características orientadas a priorizar señales de riesgo en datos abiertos de contratación pública paraguaya (2023–2026)  
**Programa:** Maestría en Inteligencia Artificial y Ciencia de Datos (MIAyCD)  
**Institución:** Universidad Nacional de Asunción — Facultad Politécnica (FP-UNA)  
**Autor:** Richard D. Jiménez-R.  
**Orientador:** Prof. Dr. Gustavo Daniel Sosa Cabrera  
**Corte de extracción:** 26 de noviembre de 2026 (documentación alineada al 01 de diciembre de 2026)

---

## 1. Alcance, Infraestructura y Linaje de Datos

Este informe resume la evidencia empírica obtenida durante la Fase 2 (Comprensión de los Datos) sobre los datos abiertos publicados por la Dirección Nacional de Contrataciones Públicas (**DNCP**) bajo el estándar **OCDS** para el periodo histórico **2010–2026**, con foco en delimitar con precisión la ventana de estudio **2023–2026** de la propuesta `TFM-01`.

![Linaje de datos desde la fuente DNCP hasta la ventana TFM](figuras/fig06_linaje_datos.png)

### Resultados de ingesta y almacenamiento
- **Archivos CSV procesados:** `2,114` archivos (`48.47 GB` sin comprimir), descargados con verificación de integridad SHA-256 por archivo.
- **Almacenamiento columnar en DuckDB:** dos bases locales desacopladas (`8.20 GB` en total, compresión de `83.08%`), `7` esquemas, `159` tablas relacionales y `210,393,237` filas:
  - `dncp_ocds_servicios.duckdb`: `68` tablas, `99,543,137` filas (`915` CSVs ingestados en `247.13 s`).
  - `dncp_ocds_licitaciones.duckdb`: `91` tablas, `110,850,100` filas (`1,199` CSVs ingestados en `297.86 s`).
- **Unidad procesal:** `251,234` registros de procesos (`records`), correspondientes a `242,230` llamados únicos según el sufijo numérico del identificador `ocid`.

### Especificación OCDS verificada en la DNCP
Según la documentación técnica oficial (`contrataciones.gov.py/datos/open-contracting-info`), la DNCP publica bajo **OCDS 1.0.0 / 1.1** con el prefijo global `ocds-03ad3f` (`ocds-03ad3f-<numero_licitacion>`), combinando API RESTful v3 y volcados anuales históricos en JSON/CSV, e incorporando extensiones nacionales como `lots`, `contracts.suppliers` (`dncpContractCode`) y múltiples llamados por proceso. El detalle completo figura en [20261127_Especificacion_Version_OCDS_DNCP.md](../02_arquitectura_y_modelo/20261127_Especificacion_Version_OCDS_DNCP.md).

### Vistas analíticas tipificadas (capa Plata)
En la carga inicial en bruto, los montos con separadores de miles y las fechas ISO 8601 ingresan como `VARCHAR`. Para trabajar con tipos nativos sin modificar los datos originales, se implementaron vistas SQL en DuckDB (`v_records_tipificados`, `v_awards_tipificados`, `v_awa_suppliers_tipificados`, `v_complaints_tipificados` y `v_resumen_proceso_analitico`), consultadas en modo `read_only=True`. Estas vistas tipifican montos a `DOUBLE`, derivan la fecha de convocatoria `t0` y agregan banderas de nulidad (`*_is_null`) y centinelas (`*_is_sentinel`).

### Reproducibilidad de las figuras
Todas las figuras técnicas de este informe (`fig01`–`fig11`) se generan y actualizan de forma determinista directamente desde el cuaderno reactivo [02_eda_licitaciones_completo.py](../../../notebooks/02_eda/02_eda_licitaciones_completo.py) (respaldado por `src/tfm_dncp/eda/visualizaciones.py`) y mediante el script CLI `scripts/python/eda/metricas/generar_disponibilidad_2023_2026.py`.

---

## 2. Diagnóstico de Calidad de Datos (6 Dimensiones)

La revisión diagnóstica se ejecutó sobre las tablas centrales del proceso licitatorio (`licitaciones.records`, `awards`, `awa_suppliers` y `complaints`):

| Dimensión | Observación empírica verificada | Implicancia para la preparación |
| :--- | :--- | :--- |
| **Completitud** | `100%` en `compiledRelease/id` (`0` nulos en `251,234` filas); `77.12%` en `tender_amount` global (`90.60%` en `2023–2026`); `99.997%` en `award_amount` (`9` nulos en `305,234` filas). | Preservar banderas `*_is_null` para no perder la señal informativa de la ausencia. |
| **Consistencia** | Integridad referencial estable mediante `compiledRelease/id` entre las `91` tablas de `licitaciones`. | Permite reconstruir la unidad de análisis por proceso sin duplicaciones. |
| **Exactitud** | En `records` hay `115` montos `<= 0`; en `awards`, `482` montos `<= 0` y `3` registros con monto `1 Gs.` | Mantener banderas de centinela sin eliminar procesos extremos reales de negocio. |
| **Unicidad** | `251,234` filas en `records` (`242,230` llamados únicos por múltiples llamados bajo un mismo proceso). | Respetar la granularidad de convocatoria (`compiledRelease/id`) y agrupar por `ocid` cuando corresponda. |
| **Validez** | Fechas ISO 8601 con formatos y zonas horarias heterogéneas; `3,508` registros (`1.40%`) carecen de fecha $t_0$. | Normalización mediante `TRY_CAST`; exclusión documentada de los `3,508` procesos sin $t_0$ para cortes temporales. |
| **Actualidad** | Extracción cubierta hasta el `26/11/2026`. | Aplicar ventana de maduración $\Delta_{\text{mad}} = 60$ días al evaluar etiquetas de protesta en Test OOT. |

### Patrones de ausencia (MAR y MNAR)
- **MAR:** campos como desglose presupuestario o anticipos aparecen condicionados al tipo o envergadura del llamado.
- **MNAR:** campos como `ten_enquiries` (consultas al pliego) solo existen cuando hubo consultas o cuestionamientos durante la convocatoria; su ausencia es informativa y debe representarse con banderas booleanas en lugar de imputaciones arbitrarias.

---

## 3. Alta Cardinalidad Nominal y Marco de MSU

El análisis de `licitaciones.records` y `licitaciones.awa_suppliers` muestra una concentración elevada de variables categóricas de alta cardinalidad:

| Variable OCDS | Dominio | Valores únicos (corpus) | Valores únicos (`2023–2026`) |
| :--- | :--- | :---: | :---: |
| `awa_suppliers/name` | Proveedor adjudicado | `19,054` | `4,662` (por `supplier_id`) |
| `buyer/name` | Entidad convocante | `376` | `369` |
| `mainProcurementCategoryDetails` | Rubro principal | `212` | `191` |
| `procurementMethodDetails` | Modalidad detallada | `55` | `44` |

![Alta cardinalidad nominal en el corpus completo](figuras/fig05_cardinalidad.png)

![Top 10 entidades convocantes](figuras/fig08_top_convocantes.png)

### Lectura metodológica frente a codificaciones dispersas
En trabajos previos sobre datos de la DNCP (como Niessen et al., 2020), la expansión directa mediante *One-Hot Encoding* o *feature hashing* sobre miles de proveedores y compradores produce matrices muy dispersas y difíciles de interpretar. En este contexto, la **Incertidumbre Simétrica Multivariante (MSU)** ofrece una alternativa basada en teoría de la información para cuantificar dependencia conjunta e interacciones entre subconjuntos de variables discretizadas sin expandir la dimensionalidad:

$$\mathrm{MSU}(X_1,\ldots,X_n)=\dfrac{n}{n-1}\left(1-\dfrac{H(X_1,\ldots,X_n)}{\sum_{i=1}^{n}H(X_i)}\right)\in[0,1]$$

![Fórmula estándar de MSU](figuras/fig10_formula_msu.png)

En el diseño experimental del TFM se evaluará MSU en dos modalidades —una estructural no supervisada $\mathrm{MSU}(F_{1:n})$ y otra guiada por la etiqueta proxy de protestas/denuncias $\mathrm{MSU}(F_{1:n}, Y)$ estimada estrictamente dentro de cada pliegue de entrenamiento (*in-fold*)— comparándola frente a modelos sin selección y filtros convencionales (SU/MI) bajo igualdad de representación, algoritmo y cortes temporales.

---

## 4. Asimetría Económica Extrema

Sobre las `304,743` adjudicaciones positivas registradas en `licitaciones.awards` (`0` nulos tras filtrar `> 0`), la distribución monetaria presenta una asimetría positiva marcada:

- **Mínimo:** `1 Gs.`
- **Q1 (P25):** `9,253,504 Gs.`
- **Mediana (Q2):** `48,232,299 Gs.`
- **Q3 (P75):** `180,863,341 Gs.` (`IQR = 171,609,837 Gs.`)
- **Media aritmética:** `981,348,892 Gs.` (**20.3×** la mediana)
- **Máximo:** `2,328,217,879,952 Gs.` (~`2.33` billones Gs.)

![Montos adjudicados por año de convocatoria](figuras/fig09_montos_por_anio.png)

Debido a que menos del 3% de contratos de gran escala desplazan la media aritmética en más de veinte veces respecto a la mediana, el flujo de preparación descarta la media y la desviación estándar como medidas centrales de escala o imputación, empleando en su lugar estadísticos robustos (mediana, IQR, MAD), transformaciones logarítmicas y discretización por cuantiles o entropía ajustada únicamente en entrenamiento.

---

## 5. Delimitación de la Ventana `2023–2026` por $t_0$ y Quiebre Normativo

### Hallazgo metodológico: `anho_cohorte` frente a fecha real de convocatoria ($t_0$)
Durante la auditoría se verificó que la columna `anho_cohorte` proviene del año del archivo CSV (`compiledRelease/date`), es decir, el año de la última compilación o modificación registrada y no la fecha real en que se convocó el llamado. En los archivos de `2024`, por ejemplo, `5,742` de `12,328` procesos correspondían a convocatorias de años anteriores recompiladas. Particionar por `anho_cohorte` mezclaría regímenes jurídicos e introduciría inconsistencia temporal.

![Año del archivo CSV frente al año real de convocatoria t0](figuras/fig01_archivo_vs_convocatoria.png)

Por ello se adoptó como referencia temporal la fecha real de convocatoria $t_0$:

$$t_0 = \mathrm{coalesce}(\text{tenderPeriod/startDate},\ \text{tender/datePublished},\ \text{planning/estimatedDate})$$

### Cortes empíricos verificados por $t_0$ (`disponibilidad_datos_2023_2026.json`)

| Corte por $t_0$ | Procesos | Con adjudicación | Con protesta | Tasa PU (%) | Convocantes |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Corpus completo (`2010–2026`)** | `251,234` | `164,758` | `9,807` | `3.904%` | `376` |
| **Sin fecha $t_0$ (excluidos)** | `3,508` | `12` | `0` | `0.000%` | `291` |
| **Previo a la ventana (`< 2023-01-01`)** | `211,548` | `136,439` | `7,410` | `3.503%` | `374` |
| **Ventana principal (`2023–2026`)** | `36,178` | `28,307` | `2,397` | `6.626%` | `369` |
| — Pre-quiebre (`ene.–ago. 2023`, Ley 2051/2003) | `7,876` | `5,028` | `595` | `7.555%` | `346` |
| — Post-quiebre (`sep. 2023–2026`, Ley 7021/2022) | `28,302` | `23,279` | `1,802` | `6.367%` | `364` |

En la ventana principal `2023–2026` se contabilizan además `46,473` adjudicaciones, `4,662` proveedores distintos, `4,029` eventos de protesta registrados y una mediana de monto adjudicado de `132,360,500 Gs.` (con `200,000,000 Gs.` de mediana en monto estimado de convocatoria).

### Quiebre normativo y deriva de concepto (*concept drift*)
La **Ley N.° 7021/2022** de Suministro y Contrataciones Públicas se formalizó mediante el **Decreto N.° 9823/2023**, con aplicación efectiva en los llamados a partir de **septiembre de 2023** (y reglamentación posterior mediante Decreto N.° 2264/2024 en agosto de 2024). En los datos se observa un periodo de transición (`sep. 2023 – ene. 2024`, `4,993` procesos) seguido de un quiebre operativo claro a partir del **07 de febrero de 2024**, cuando la modalidad *Menor cuantía nacional* pasa a concentrar el **70.82%** (`16,507` de `23,309` procesos post-febrero 2024).

![Línea temporal del quiebre normativo Ley 2051 vs. Ley 7021](figuras/fig07_quiebre_normativo.png)

![Deriva de modalidades de contratación antes y después del quiebre](figuras/fig04_deriva_modalidades.png)

![Volumen mensual y porcentaje de protestas en la ventana 2023–2026](figuras/fig02_ventana_mensual.png)

### Contraste empírico Ley N.° 2051/2003 vs. Ley N.° 7021/2022 (justificación del alcance TFM)

La comparación directa entre ambos marcos legales evidencia un cambio estructural de calidad, taxonomía y trazabilidad que fundamenta acotar el estudio principal a la ventana `2023–2026` (con foco en la Ley N.° 7021/2022) y conservar `2011–2023` como experimento secundario controlado de deriva normativa:

| Indicador empírico ($t_0$) | Ley N.° 2051/2003 | Ley N.° 7021/2022 (Pleno Feb. 2024+) | Factor / Cambio |
| :--- | :---: | :---: | :---: |
| **Completitud de monto (`> 0 Gs.`)** | `75.85%` | `99.07%` | `+23.22 pp` |
| **Modalidad definida** | `76.38%` | `99.52%` | `+23.14 pp` |
| **Rubros únicos (`categoryDetails`)** | `64` | `189` (régimen completo) | `3.0×` |
| **Consultas (`ten_enquiries`) y lift PU** | `6.57%` (`lift 8.4×`) | `37.48%` (`lift 6.5×`) | `5.7×` cobertura |

![Comparativa estructural Ley 2051/2003 vs. Ley 7021/2022](figuras/fig11_comparativa_ley2051_vs_ley7021.png)

---

## 6. Esquema Positive-Unlabeled (PU) y Maduración de Etiquetas

En datos abiertos de contratación pública, las protestas y denuncias constituyen eventos observables de impugnación, pero su ausencia no garantiza regularidad administrativa. Por esa razón, el problema se modela como **etiquetado parcial Positive-Unlabeled (PU)**.

![Cobertura anual de protestas por año real de convocatoria t0](figuras/fig03_cobertura_etiquetas.png)

- **Efecto de subregistro histórico temprano:** en `2010–2014` la tasa registrada fue `<= 0.14%`, lo que diluye el promedio histórico global a `3.904%` (`9,807 / 251,234`). En la ventana principal `2023–2026`, donde el registro es más uniforme, la proporción observada asciende a **6.63%** (`2,397 / 36,178`, relación `1:14.1`).
- **Maduración temporal ($\Delta_{\text{mad}} = 60$ días):** las protestas pueden presentarse semanas después de la convocatoria. Como la extracción está cubierta hasta el `26/11/2026`, la evaluación de métricas PU en la partición fuera de tiempo (*Test OOT*) incluirá únicamente procesos con $t_0 \le 27/09/2026$; los posteriores quedarán como observaciones no maduras y no se tratarán como negativos.
- **Métricas acordes:** dado el desbalanceo y la naturaleza PU, el desempeño no se evaluará con *accuracy* ni solo con *recall* global, sino mediante **PR-AUC**, **Precision@k**, **Recall@k** y **Lift@k** orientados a priorizar revisiones humanas.

---

## 7. Síntesis de Alineación con `TFM-01` (Rev00)

A partir de la evidencia recopilada en este EDA, el diseño experimental del trabajo queda anclado en los siguientes criterios:

1. **Título vigente:** *Evaluación de MSU para seleccionar características orientadas a priorizar señales de riesgo en datos abiertos de contratación pública paraguaya (2023–2026)*.
2. **Comparación principal controlada:** evaluar si la selección mediante MSU (no supervisada y PU *in-fold*, en bandas de cardinalidad $k \in \{2, 3, 4\}$) aporta valor frente a no seleccionar características y frente a filtros clásicos (SU/MI), manteniendo fijos la representación de datos, el algoritmo, las particiones temporales por $t_0$ y la cuota $k$.
3. **Referencias y alcance exploratorio:** la réplica de Niessen et al. (2020) cumple el rol de **referencia histórica complementaria**, `RFMSU` se aborda como **análisis exploratorio**, y el periodo histórico `2011–2023` (Ley N.° 2051/2003) sirve para estudiar transferencia y deriva normativa.
4. **Neutralidad y marco ético-legal:** los resultados se reportarán con neutralidad ante la hipótesis nula (incluso si MSU no supera a las referencias), respetando la licencia `CC BY 4.0` y los Arts. 126 y 133 de la Ley N.° 7021/2022, sin atribuir fraude ni automatizar decisiones administrativas.
