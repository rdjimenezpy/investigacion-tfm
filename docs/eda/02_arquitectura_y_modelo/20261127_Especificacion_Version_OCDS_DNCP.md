# Especificación Técnica: Versión del Estándar OCDS y Extensiones DNCP (Paraguay)

**Proyecto:** TFM — Evaluación de MSU para seleccionar características orientadas a priorizar señales de riesgo en datos abiertos de contratación pública paraguaya (2023–2026)  
**Programa:** Maestría en Inteligencia Artificial y Ciencia de Datos (MIAyCD)  
**Institución:** Universidad Nacional de Asunción — Facultad Politécnica (FP-UNA)  
**Autor:** Richard D. Jiménez-R.  
**Orientador:** Prof. Dr. Gustavo Daniel Sosa Cabrera  
**Fecha:** 27 de noviembre de 2026

---

## 1. Identificación de la Versión del Estándar OCDS en la DNCP

La Dirección Nacional de Contrataciones Públicas (DNCP) de Paraguay adoptó formalmente el **Estándar de Datos para las Contrataciones Abiertas (OCDS / Open Contracting Data Standard)** para toda su plataforma de datos abiertos (SICP).

| Atributo del Estándar | Especificación Oficial DNCP | Detalle Técnico |
| :--- | :--- | :--- |
| **Versión Base Adoptada** | **OCDS 1.0.0 / 1.1** | Esquema base de referencia `https://standard.open-contracting.org/1.0/en/schema/reference/` con extensiones de esquema compatibles con OCDS 1.1. |
| **Prefijo de Registro OCID** | `ocds-03ad3f` | Prefijo global asignado formalmente por la *Open Contracting Partnership* a la República del Paraguay. |
| **Estructura del OCID** | `ocds-03ad3f-<numero_licitacion>` | Ejemplos reales: `ocds-03ad3f-193399`, `ocds-03ad3f-272219`. Identifica unívocamente todo el ciclo de vida de una licitación. |
| **Nivel de Publicación Web** | **Nivel 3 a 4 Estrellas** | Mapeado contra el esquema de 5 estrellas de Tim Berners-Lee y patrones OCP (archivos JSON/CSV procesables por máquina con URIs identificables). |
| **Mecanismo de Despliegue** | **Publicación Dual** | API RESTful v3 (tiempo real, estado actual) y Descarga Masiva Estática (histórico 2010–2026 en JSON/CSV). |

```mermaid
flowchart TD
    subgraph OCP["Open Contracting Partnership (Global)"]
        OCID["Prefijo Asignado:<br>ocds-03ad3f"]
        Schema["Especificación OCDS 1.0 / 1.1"]
    end
    subgraph DNCP["DNCP Paraguay (SICP)"]
        Dual["Estrategia de Publicación Dual"]
        API["API RESTful v3<br>(Estado actual en tiempo real)"]
        Bulk["Archivos Estáticos 2010–2026<br>(Reconstrucción histórica masiva)"]
    end
    OCP --> DNCP
    Dual --> API & Bulk
```

---

## 2. Estrategia de Publicación Dual: API vs. Archivos Estáticos

La DNCP diseñó deliberadamente dos canales complementarios para publicar datos abiertos:

1. **API de Servicios (v3):**  
   - **Propósito:** Proveer el **estado final actual** (*latest state*) en tiempo real de planificaciones, convocatorias, adjudicaciones, contratos y adendas.  
   - **Uso Analítico:** Ideal para monitoreo operativo y consumo por sistemas externos.
2. **Descarga Masiva de Archivos Estáticos (2010–2026):**  
   - **Propósito:** Proveer el **histórico acumulativo de cambios** estructurado por año en archivos JSON y volcados CSV mediante *Flatten Tool*.  
   - **Uso para el TFM:** Permite reconstruir la evolución temporal exacta de cada proceso desde su llamado inicial hasta su ejecución, habilitando particionamiento temporal estricto sin *data leakage* (*point-in-time*).

---

## 3. Particularidades y Extensiones del Modelo de Paraguay

El modelo de contrataciones públicas de Paraguay (regulado inicialmente por la Ley N.° 2051/2003 y actualmente por la Ley N.° 7021/2022) contiene particularidades operativas que motivaron a la DNCP a introducir **extensiones específicas al estándar OCDS**:

### A. Múltiples Convocatorias por Proceso (`tender`)
- **Estándar OCDS Internacional:** Prevé una única convocatoria por proceso de contratación.
- **Modelo Paraguay (Extensión DNCP):** En Paraguay un mismo proceso puede tener múltiples convocatorias secuenciales (por ejemplo, cuando un primer llamado queda desierto y se convoca a un «Segundo Llamado» o «Tercer Llamado»), con la condición de que **solo una de ellas esté activa a la vez**.
- **Solución Técnica:** Cada llamado genera un nuevo *release* compartiendo el mismo `ocid`.

### B. Lotes y Agrupación de Ítems (`lots` e `items`)
- **Estándar OCDS Internacional:** Considera los ítems de manera plana sin agrupación intermedia por lotes en las primeras versiones.
- **Modelo Paraguay (Extensión DNCP):** Se creó formalmente la clase `lots` tanto en `tender` como en `contracts`. Cada lote contiene un arreglo con los IDs de los ítems que lo componen (`items: ["id1", "id2", ...]`), permitiendo adjudicaciones parciales por lotes o por ítems independientes.

### C. Proveedor Vinculado en Contratos (`contracts.suppliers`)
- **Estándar OCDS Internacional:** Relaciona al proveedor únicamente en la etapa de adjudicación (`awards`).
- **Modelo Paraguay (Extensión DNCP):** En Paraguay, de una adjudicación pueden derivar múltiples contratos formalizados con distintos proveedores. La DNCP extendió la clase `contract` para incluir directamente el objeto `suppliers` y el atributo de negocio nacional:
  ```json
  "dncpContractCode": "CD-13003-13-70684"
  ```

### D. Trazabilidad por URLs de Endpoints Institucionales
- Se agregó el atributo `url` en cada clase (`planning.url`, `tender.url`, `awards.url`) apuntando a la URI resoluble en el portal oficial (`https://www.contrataciones.gov.py/datos/id/...`).

---

## 4. Relevancia Metodológica para la Selección de Características (MSU)

Comprender la versión OCDS y sus extensiones específicas resuelve tres desafíos técnicos fundamentales de la tesis:

1. **Jerarquía Relacional de Lotes e Ítems:** La presencia de `lots` explica por qué existen tablas intermedias como `ten_lots`, `ten_lot_attributes`, `awa_ite_subItems` y `bid_det_items`. No son redundancias, sino la estructura desagregada de adquisiciones por lote.
2. **Consistencia de Claves Primarias:** El OCID (`ocds-03ad3f-...`) y el `compiledRelease/id` son los únicos identificadores que garantizan la trazabilidad libre de fugas temporales a través de las 159 tablas relacionales en DuckDB.
3. **Cálculo de Variables Derivadas:** Las variables de competitividad (número de oferentes por lote, descuento frente al precio referencial del lote) deben agregarse a nivel de `lots` antes de alimentar el algoritmo de selección de variables MSU.
