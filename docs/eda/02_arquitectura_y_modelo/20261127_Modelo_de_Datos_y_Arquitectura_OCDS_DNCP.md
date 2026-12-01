# Modelo de Datos y Arquitectura OCDS en Contrataciones Públicas de Paraguay (DNCP)

**Proyecto:** TFM — Evaluación de MSU para seleccionar características orientadas a priorizar señales de riesgo en datos abiertos de contratación pública paraguaya (2023–2026)  
**Programa:** Maestría en Inteligencia Artificial y Ciencia de Datos (MIAyCD)  
**Institución:** Universidad Nacional de Asunción — Facultad Politécnica (FP-UNA)  
**Autor:** Richard D. Jiménez-R.  
**Orientador:** Prof. Dr. Gustavo Daniel Sosa Cabrera  
**Fecha:** 27 de noviembre de 2026

---

## 1. Introducción y Fundamentos del Estándar OCDS

El **Open Contracting Data Standard (OCDS 1.0.0 / 1.1)** es un estándar global abierto diseñado para modelar y divulgar de forma transparente y estructurada todas las etapas del ciclo de vida de las contrataciones públicas. La Dirección Nacional de Contrataciones Públicas (DNCP) de Paraguay adoptó este estándar con el prefijo global asignado formalmente por la Open Contracting Partnership: `ocds-03ad3f` (estructura: `ocds-03ad3f-<numero_licitacion>`), publicando la información a través del Sistema de Información de Contrataciones Públicas (SICP).

Para mayores detalles de especificación de versiones, prefijos y extensiones de Paraguay, consultar:  
[20261127_Especificacion_Version_OCDS_DNCP.md](20261127_Especificacion_Version_OCDS_DNCP.md).

En su formato nativo JSON, OCDS organiza los eventos en **Releases** (entregas de eventos o modificaciones puntuales) y **Record Packages** (paquetes consolidados por proceso de contratación). Para facilitar el análisis masivo de datos mediante herramientas columnares y tabulares, la DNCP serializa estos documentos jerárquicos a archivos CSV mediante la herramienta oficial **OCDS Flatten Tool**.

---

## 2. Ciclo de Vida de las Contrataciones Públicas en Paraguay

El ciclo de contratación de la DNCP se estructura en seis etapas secuenciales interconectadas, acompañadas por un canal transversal de control jurídico (protestas y denuncias):

```mermaid
flowchart LR
    A["1. Planificación<br/>(Planning)"] --> B["2. Convocatoria<br/>(Tender)"]
    B --> C["3. Ofertas y Subastas<br/>(Bids & Auctions)"]
    C --> D["4. Adjudicación<br/>(Awards)"]
    D --> E["5. Contratos y Pagos<br/>(Contracts & Transactions)"]
    
    P["Control Jurídico:<br/>Protestas y Denuncias<br/>(Complaints)"] -.-> B
    P -.-> D
    P -.-> E
```

### Descripción Operativa de las Etapas:
- **1. Planificación (`planning`):** Contiene el presupuesto estimado del llamado, proyectos de inversión pública y la lista preliminar de ítems previstos por la entidad convocante.
- **2. Convocatoria (`tender`):** Es el llamado público oficial. Contiene los pliegos de bases y condiciones, requisitos técnicos, lotes licitados, ítems detallados, plazos de consultas y aclaraciones (`ten_enquiries`).
- **3. Ofertas y Subastas (`bids` y `auctions`):** Registra las ofertas recibidas de las empresas oferentes y las rondas de subasta a la baja electrónica en modalidades compatibles.
- **4. Adjudicación (`awards`):** Notificación oficial de resultados. Determina los proveedores seleccionados, los montos adjudicados, los ítems asignados y los oferentes descalificados.
- **5. Contratos y Ejecución (`contracts` y `transactions`):** Formalización jurídica del contrato firmado, garantías contractuales exigidas, órdenes de compra, modificaciones contractuales y pagos registrados.
- **6. Protestas y Denuncias (`complaints`):** Mecanismo de impugnación legal interpuesto por empresas o ciudadanos contra el pliego (en convocatoria) o contra la resolución de adjudicación (en awards). Actúa como señal de auditoría externa y etiqueta parcial (*Positive-Unlabeled*).

---

## 3. Modelo Entidad-Relación OCDS (Aplanamiento Tabular)

El aplanamiento tabular de OCDS segrega las estructuras anidadas en tablas normalizadas unidas mediante el identificador global `ocid` y llaves foráneas compuestas:

```mermaid
erDiagram
    RECORDS ||--o{ RELEASES : "contiene"
    RELEASES ||--o{ TENDER : "define"
    TENDER ||--o{ TEN_ITEMS : "incluye ítems"
    TENDER ||--o{ TEN_LOTS : "agrupa en lotes"
    TENDER ||--o{ TEN_ENQUIRIES : "recibe consultas"
    RELEASES ||--o{ AWARDS : "genera"
    AWARDS ||--o{ AWA_SUPPLIERS : "adjudica a"
    AWARDS ||--o{ AWA_ITEMS : "asigna ítems"
    AWARDS ||--o{ CONTRACTS : "deriva en"
    CONTRACTS ||--o{ CON_TRANSACTIONS : "registra pagos"
    CONTRACTS ||--o{ CON_GUARANTEES : "respalda con"
    TENDER ||--o{ COMPLAINTS : "impugnado por"
    AWARDS ||--o{ COMPLAINTS : "protestado por"
    COMPLAINTS ||--o{ INTERVENIENTS : "intervienen partes"
    RELEASES ||--o{ PARTIES : "participan actores"
    
    RECORDS {
        string ocid PK
        string compiledRelease_id
        string publisher_name
        int anho_cohorte
    }
    TENDER {
        string ocid FK
        string id PK
        string status
        string procurementMethodDetails
        double value_amount
        string buyer_name
    }
    AWARDS {
        string ocid FK
        string id PK
        string status
        double value_amount
        string date
    }
    CONTRACTS {
        string ocid FK
        string id PK
        string awardID FK
        string status
        double value_amount
        string dateSigned
    }
    COMPLAINTS {
        string ocid FK
        string id PK
        string type
        string status
        string dateSubmitted
    }
```

---

## 4. Quiebre Normativo y Temporal: Ley 2051/2003 vs. Ley 7021/2022

Un aspecto metodológico relevante de la investigación es el cambio de régimen jurídico que introduce deriva de concepto (*concept drift*) en las contrataciones públicas: la transición desde la **Ley N.° 2051/2003** hacia la **Ley N.° 7021/2022**, formalizada mediante el **Decreto N.° 9823/2023** con aplicación efectiva desde **septiembre de 2023** (y reglamentada posteriormente por el Decreto N.° 2264/2024).

| Eje Comparativo | Régimen Histórico (Ley N.° 2051/2003) | Nuevo Régimen (Ley N.° 7021/2022, desde sep. 2023) |
| :--- | :--- | :--- |
| **Enfoque Principal** | Procedimental y documental (SICP clásico) | Cadena de suministro integrada y valor por dinero |
| **Planificación** | Programa Anual de Contrataciones (PAC) reactivo | Planificación plurianual estratégica obligatoria |
| **Modalidades** | LPN, Licitación por Concurso, Contratación Directa | Nuevas figuras: Diálogo Competitivo, Acuerdos Marco |
| **Criterios de Adjudicación** | Precio más bajo preponderante | Evaluación multicriterio, ciclo de vida y sostenibilidad |
| **Control y Transparencia** | Impugnaciones y protestas ex-post | Alertas tempranas, control preventivo e interoperabilidad |
| **Implicancia en Datos** | Codificaciones fijas, alta ausencia en transacciones | Nuevos esquemas OCDS, mayor trazabilidad de pagos y contratos |

> [!IMPORTANT]
> **Regla Anti-Fuga Metodológica (*Data Leakage*):** Los modelos predictivos y el filtrado de características mediante MSU deben respetar la cronología temporal. Los experimentos deben evaluar la estabilidad del conjunto de variables seleccionadas ante el quiebre normativo de 2022–2024 para demostrar resiliencia al cambio de política pública.

---

## 5. Arquitectura de Almacenamiento Columnar Medallion en DuckDB

Para procesar los 210.4 millones de registros con rendimiento interactivo en el entorno local (Lenovo Slim 7 ProX, NVMe 1 TB, 32 GB RAM, DuckDB 12 threads), se implementó la arquitectura Medallion en dos almacenes columnares:

```mermaid
flowchart TD
    subgraph Ingesta_Raw [1. Capa Externa: Datos Crudos CSV]
        A1["D:/Storage/Opendata/DNCP/OCDS/ (2,114 CSVs / ~48.47 GB)"]
    end
    
    subgraph DuckDB_Bronce [2. Capa Bronce: Ingesta RAW en DuckDB]
        B1["dncp_ocds_servicios.duckdb<br/>(6 Esquemas / 68 Tablas / 99.5M Filas)"]
        B2["dncp_ocds_licitaciones.duckdb<br/>(1 Esquema / 91 Tablas / 110.8M Filas)"]
    end
    
    subgraph DuckDB_Plata [3. Capa Plata: Saneamiento y Tipificación]
        C1["Tipificación de Fechas ISO y Montos Decimal"]
        C2["Banderas *_is_null y Centinelas"]
        C3["Mapeo Relacional por ocid"]
    end
    
    subgraph DuckDB_Oro [4. Capa Oro: Feature Store para MSU]
        D1["Matriz Analítica Convocatoria/Licitación"]
        D2["Discretización Temporal sin Data Leakage"]
        D3["Selección de Características por MSU"]
    end
    
    A1 --> B1
    A1 --> B2
    B1 --> C1
    B2 --> C1
    C1 --> C2
    C2 --> C3
    C3 --> D1
    D1 --> D2
    D2 --> D3
```

---

## 6. Desafíos Técnicos de Modelado y Justificación de MSU

1. **Explosión Dimensional por Alta Cardinalidad:** Enfoques previos como Niessen et al. (2020) aplican One-Hot Encoding o Hashing sobre RUCs de proveedores, modalidades y entidades convocantes, generando miles de columnas dispersas que degradan algoritmos no supervisados (como Isolation Forest).
2. **Fatiga de Auditoría:** Un volumen excesivo de falsos positivos en alertas de contrataciones satura la capacidad operativa de los auditores de la DNCP.
3. **Ventaja Teórica de la Incertidumbre Simétrica Multivariante (MSU):**
   - Mide correlación no lineal e interacciones de orden superior basadas en teoría de la información (Entropía de Shannon).
   - Penaliza la redundancia entre pares y tripletes de variables categóricas.
   - Permite seleccionar un subconjunto compacto y explicable de características sin inflar la dimensionalidad.