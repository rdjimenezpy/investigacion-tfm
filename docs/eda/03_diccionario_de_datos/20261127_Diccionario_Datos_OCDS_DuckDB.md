# Diccionario de Datos OCDS — Base de Datos DuckDB (2010–2026)

**Proyecto:** TFM — Evaluación de MSU para seleccionar características orientadas a priorizar señales de riesgo en datos abiertos de contratación pública paraguaya (2023–2026)  
**Programa:** Maestría en Inteligencia Artificial y Ciencia de Datos (MIAyCD)  
**Institución:** Universidad Nacional de Asunción — Facultad Politécnica (FP-UNA)  
**Autor:** Richard D. Jiménez-R.  
**Orientador:** Prof. Dr. Gustavo Daniel Sosa Cabrera  
**Fecha:** 27 de noviembre de 2026 

---

## 1. Resumen de Dimensiones en DuckDB

| Base de Datos | Ubicación Física | Esquemas | Tablas | Total Filas | Tamaño Disco |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `dncp_ocds_servicios.duckdb` | `D:\Storage\Opendata\DNCP\DuckDB\` | 6 | 68 | 99,543,137 | 4.10 GB |
| `dncp_ocds_licitaciones.duckdb` | `D:\Storage\Opendata\DNCP\DuckDB\` | 1 | 91 | 110,850,100 | 4.10 GB |
| **TOTAL CONSOLIDADO** | **Almacenamiento Columnar** | **7** | **159** | **210,393,237** | **8.20 GB** |

---

## 2. Catálogo Detallado por Esquema (`dncp_ocds_servicios.duckdb`)

### Esquema: `adjudicaciones` (12 tablas | 33,571,964 filas)

| Tabla | Filas | Columnas | Llaves / Columnas Clave |
| :--- | :---: | :---: | :--- |
| `awa_documents` | 1,888,608 | 12 | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/documents/0/id`, `filename` |
| `awa_ite_additionalClassific` | 5,017,773 | 9 | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/items/0/id`, `compiledRelease/awards/0/items/0/additionalClassifications/0/id` |
| `awa_ite_attributes` | 16,484,766 | 8 | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/items/0/id`, `compiledRelease/awards/0/items/0/attributes/0/id` |
| `awa_ite_ben_additionalIdent` | 81,166 | 9 | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/items/0/id`, `compiledRelease/awards/0/items/0/beneficiaries/0/id` |
| `awa_ite_beneficiaries` | 53,767 | 13 | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/items/0/id`, `compiledRelease/awards/0/items/0/beneficiaries/0/id` |
| `awa_ite_subItems` | 2,044,223 | 13 | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/items/0/id`, `compiledRelease/awards/0/items/0/subItems/0/id` |
| `awa_ite_sub_attributes` | 1,749,475 | 9 | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/items/0/id`, `compiledRelease/awards/0/items/0/subItems/0/id` |
| `awa_items` | 5,010,244 | 18 | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/items/0/id`, `compiledRelease/awards/0/items/0/classification/id` |
| `awa_suppliers` | 306,053 | 6 | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/suppliers/0/id`, `compiledRelease/awards/0/suppliers/0/name` |
| `awards` | 305,234 | 13 | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/value/amount`, `compiledRelease/awards/0/buyer/id` |
| `records` | 251,234 | 57 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/bidOpening/date`, `compiledRelease/tender/bidOpening/address/streetAddress` |
| `releases` | 379,421 | 5 | `filename`, `anho_cohorte` |

### Esquema: `catalogo` (4 tablas | 222,306 filas)

| Tabla | Filas | Columnas | Llaves / Columnas Clave |
| :--- | :---: | :---: | :--- |
| `catalogo_n4` | 31,449 | 14 | `id`, `date`, `filename`, `anho_cohorte` |
| `catalogo_n5` | 42,546 | 14 | `id`, `date`, `filename`, `anho_cohorte` |
| `n4_attributes` | 5 | 5 | `id`, `attributes/0/id`, `attributes/0/name`, `filename` |
| `n5_categories` | 148,306 | 5 | `id`, `categories/0/id`, `categories/0/name`, `filename` |

### Esquema: `contratos` (19 tablas | 29,697,945 filas)

| Tabla | Filas | Columnas | Llaves / Columnas Clave |
| :--- | :---: | :---: | :--- |
| `con_amendments` | 55,977 | 19 | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/amendments/0/id`, `compiledRelease/contracts/0/amendments/0/amendsAmount/amount` |
| `con_documents` | 478,896 | 12 | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/documents/0/id`, `filename` |
| `con_guarantees` | 73,729 | 9 | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/guarantees/0/id`, `filename` |
| `con_imp_fin_breakdown` | 603,320 | 26 | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/financialProgress/breakdown/0/id`, `compiledRelease/contracts/0/implementation/financialProgress/breakdown/0/classifications/entidad` |
| `con_imp_mil_del_ben_additio` | 15,692 | 11 | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/milestones/0/id`, `compiledRelease/contracts/0/implementation/milestones/0/deliveries/0/id` |
| `con_imp_mil_deliveries` | 15,692 | 21 | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/milestones/0/id`, `compiledRelease/contracts/0/implementation/milestones/0/deliveries/0/id` |
| `con_imp_mil_documents` | 586,808 | 13 | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/milestones/0/id`, `compiledRelease/contracts/0/implementation/milestones/0/documents/0/id` |
| `con_imp_milestones` | 9,838,229 | 12 | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/milestones/0/id`, `filename` |
| `con_imp_pur_documents` | 254,843 | 12 | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/purchaseOrders/0/id`, `compiledRelease/contracts/0/implementation/purchaseOrders/0/documents/0/id` |
| `con_imp_pur_executionPeriod` | 270,017 | 7 | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/purchaseOrders/0/id`, `filename` |
| `con_imp_purchaseOrders` | 270,383 | 7 | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/purchaseOrders/0/id`, `filename` |
| `con_imp_reportedPayment` | 41,378 | 15 | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/reportedPayment/0/id`, `compiledRelease/contracts/0/implementation/reportedPayment/0/value/amount` |
| `con_imp_tra_fin_retentions` | 12,642,308 | 11 | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/transactions/0/id`, `compiledRelease/contracts/0/implementation/transactions/0/finantialObligations/0/id` |
| `con_imp_tra_finantialObliga` | 1,806,044 | 11 | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/transactions/0/id`, `compiledRelease/contracts/0/implementation/transactions/0/finantialObligations/0/id` |
| `con_imp_transactions` | 1,806,044 | 15 | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/transactions/0/id`, `compiledRelease/contracts/0/implementation/transactions/0/value/amount` |
| `con_investmentProjects` | 8,037 | 7 | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/investmentProjects/0/id`, `compiledRelease/contracts/0/investmentProjects/0/name` |
| `contracts` | 299,893 | 13 | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/value/amount`, `filename` |
| `records` | 251,234 | 57 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/bidOpening/date`, `compiledRelease/tender/bidOpening/address/streetAddress` |
| `releases` | 379,421 | 5 | `filename`, `anho_cohorte` |

### Esquema: `convocatorias` (22 tablas | 32,221,521 filas)

| Tabla | Filas | Columnas | Llaves / Columnas Clave |
| :--- | :---: | :---: | :--- |
| `records` | 251,234 | 57 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/bidOpening/date`, `compiledRelease/tender/bidOpening/address/streetAddress` |
| `releases` | 379,421 | 5 | `filename`, `anho_cohorte` |
| `ten_clarificationMeetings` | 34,780 | 7 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/clarificationMeetings/0/id`, `filename` |
| `ten_cri_req_requirements` | 222,871 | 9 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/criteria/0/id`, `compiledRelease/tender/criteria/0/requirementGroups/0/id` |
| `ten_cri_requirementGroups` | 191,458 | 7 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/criteria/0/id`, `compiledRelease/tender/criteria/0/requirementGroups/0/id` |
| `ten_criteria` | 191,458 | 9 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/criteria/0/id`, `filename` |
| `ten_documents` | 1,800,198 | 12 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/documents/0/id`, `filename` |
| `ten_enquiries` | 292,027 | 12 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/enquiries/0/id`, `compiledRelease/tender/enquiries/0/author/id` |
| `ten_ite_additionalClassific` | 5,691,772 | 9 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/items/0/id`, `compiledRelease/tender/items/0/additionalClassifications/0/id` |
| `ten_ite_attributes` | 9,495,370 | 8 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/items/0/id`, `compiledRelease/tender/items/0/attributes/0/id` |
| `ten_ite_ben_additionalIdent` | 87,432 | 9 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/items/0/id`, `compiledRelease/tender/items/0/beneficiaries/0/id` |
| `ten_ite_beneficiaries` | 58,589 | 13 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/items/0/id`, `compiledRelease/tender/items/0/beneficiaries/0/id` |
| `ten_ite_subItems` | 2,531,319 | 14 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/items/0/id`, `compiledRelease/tender/items/0/subItems/0/id` |
| `ten_ite_sub_attributes` | 2,069,559 | 9 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/items/0/id`, `compiledRelease/tender/items/0/subItems/0/id` |
| `ten_items` | 5,665,238 | 18 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/items/0/id`, `compiledRelease/tender/items/0/classification/id` |
| `ten_lot_attributes` | 1,075,174 | 8 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/lots/0/id`, `compiledRelease/tender/lots/0/attributes/0/id` |
| `ten_lot_sustainability` | 290 | 7 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/lots/0/id`, `filename` |
| `ten_lots` | 1,075,174 | 15 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/lots/0/id`, `compiledRelease/tender/lots/0/value/amount` |
| `ten_notifiedSuppliers` | 762,306 | 6 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/notifiedSuppliers/0/id`, `compiledRelease/tender/notifiedSuppliers/0/name` |
| `ten_participationFees` | 749 | 9 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/participationFees/0/id`, `compiledRelease/tender/participationFees/0/value/amount` |
| `ten_suitability` | 3,377 | 5 | `compiledRelease/id`, `compiledRelease/tender/id`, `filename`, `anho_cohorte` |
| `ten_tenderers` | 341,725 | 6 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/tenderers/0/id`, `compiledRelease/tender/tenderers/0/name` |

### Esquema: `planificaciones` (5 tablas | 2,834,290 filas)

| Tabla | Filas | Columnas | Llaves / Columnas Clave |
| :--- | :---: | :---: | :--- |
| `pla_bud_budgetBreakdown` | 402,641 | 22 | `compiledRelease/id`, `compiledRelease/planning/budget/budgetBreakdown/0/id`, `compiledRelease/planning/budget/budgetBreakdown/0/sourceParty/id`, `compiledRelease/planning/budget/budgetBreakdown/0/sourceParty/name` |
| `pla_investmentProjects` | 7,598 | 6 | `compiledRelease/id`, `compiledRelease/planning/investmentProjects/0/id`, `compiledRelease/planning/investmentProjects/0/name`, `filename` |
| `pla_items` | 1,793,396 | 9 | `compiledRelease/id`, `compiledRelease/planning/items/0/id`, `compiledRelease/planning/items/0/classification/id`, `filename` |
| `records` | 251,234 | 57 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/bidOpening/date`, `compiledRelease/tender/bidOpening/address/streetAddress` |
| `releases` | 379,421 | 5 | `filename`, `anho_cohorte` |

### Esquema: `protestas` (6 tablas | 995,111 filas)

| Tabla | Filas | Columnas | Llaves / Columnas Clave |
| :--- | :---: | :---: | :--- |
| `complaints` | 16,622 | 4 | `compiledRelease/id`, `compiledRelease/complaints/0/id`, `filename`, `anho_cohorte` |
| `documents` | 23,842 | 10 | `compiledRelease/id`, `compiledRelease/complaints/0/id`, `compiledRelease/complaints/0/documents/0/id`, `filename` |
| `events` | 240,217 | 10 | `compiledRelease/id`, `compiledRelease/complaints/0/id`, `compiledRelease/complaints/0/events/0/id`, `filename` |
| `intervenients` | 83,775 | 7 | `compiledRelease/id`, `compiledRelease/complaints/0/id`, `compiledRelease/complaints/0/intervenients/0/id`, `compiledRelease/complaints/0/intervenients/0/name` |
| `records` | 251,234 | 57 | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/bidOpening/date`, `compiledRelease/tender/bidOpening/address/streetAddress` |
| `releases` | 379,421 | 5 | `filename`, `anho_cohorte` |

---

## 3. Catálogo Detallado de Licitaciones (`dncp_ocds_licitaciones.duckdb`)

### Esquema: `licitaciones` (91 tablas relacionales | 110,850,100 filas)

| Tabla Relacional | Filas | Columnas | Dominio OCDS | Columnas Clave |
| :--- | :---: | :---: | :--- | :--- |
| `auc_sta_bid_tenderers` | 1,163,698 | 8 | Subastas (Auctions) | `compiledRelease/id`, `compiledRelease/auctions/0/id`, `compiledRelease/auctions/0/stages/0/id` |
| `auc_sta_bids` | 1,163,698 | 10 | Subastas (Auctions) | `compiledRelease/id`, `compiledRelease/auctions/0/id`, `compiledRelease/auctions/0/stages/0/id` |
| `auc_sta_rounds` | 149,687 | 8 | Subastas (Auctions) | `compiledRelease/id`, `compiledRelease/auctions/0/id`, `compiledRelease/auctions/0/stages/0/id` |
| `auc_stages` | 149,687 | 6 | Subastas (Auctions) | `compiledRelease/id`, `compiledRelease/auctions/0/id`, `compiledRelease/auctions/0/stages/0/id` |
| `auc_win_tenderers` | 93,439 | 7 | Subastas (Auctions) | `compiledRelease/id`, `compiledRelease/auctions/0/id`, `compiledRelease/auctions/0/winningBids/0/id` |
| `auc_winningBids` | 68,343 | 8 | Subastas (Auctions) | `compiledRelease/id`, `compiledRelease/auctions/0/id`, `compiledRelease/auctions/0/winningBids/0/id` |
| `auctions` | 66,872 | 7 | Subastas (Auctions) | `compiledRelease/id`, `compiledRelease/auctions/0/id` |
| `awa_documents` | 1,888,608 | 12 | Adjudicación (Awards) | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/documents/0/id` |
| `awa_ite_additionalClassific` | 5,017,773 | 9 | Adjudicación (Awards) | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/items/0/id` |
| `awa_ite_attributes` | 16,484,766 | 8 | Adjudicación (Awards) | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/items/0/id` |
| `awa_ite_ben_additionalIdent` | 81,166 | 9 | Adjudicación (Awards) | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/items/0/id` |
| `awa_ite_beneficiaries` | 53,767 | 13 | Adjudicación (Awards) | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/items/0/id` |
| `awa_ite_subItems` | 2,044,223 | 13 | Adjudicación (Awards) | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/items/0/id` |
| `awa_ite_sub_attributes` | 1,749,475 | 9 | Adjudicación (Awards) | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/items/0/id` |
| `awa_items` | 5,010,244 | 18 | Adjudicación (Awards) | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/items/0/id` |
| `awa_suppliers` | 306,053 | 6 | Adjudicación (Awards) | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/suppliers/0/id` |
| `awards` | 305,234 | 13 | Adjudicación (Awards) | `compiledRelease/id`, `compiledRelease/awards/0/id`, `compiledRelease/awards/0/buyer/id` |
| `bid_det_ite_attributes` | 4,690,468 | 8 | Ofertas (Bids) | `compiledRelease/id`, `compiledRelease/bids/details/0/id`, `compiledRelease/bids/details/0/items/0/id` |
| `bid_det_items` | 1,172,617 | 10 | Ofertas (Bids) | `compiledRelease/id`, `compiledRelease/bids/details/0/id`, `compiledRelease/bids/details/0/items/0/id` |
| `bid_det_requirementResponse` | 18,731 | 9 | Ofertas (Bids) | `compiledRelease/id`, `compiledRelease/bids/details/0/id`, `compiledRelease/bids/details/0/requirementResponses/0/id` |
| `bid_det_tenderers` | 58,438 | 6 | Ofertas (Bids) | `compiledRelease/id`, `compiledRelease/bids/details/0/id`, `compiledRelease/bids/details/0/tenderers/0/id` |
| `bid_details` | 48,215 | 10 | Ofertas (Bids) | `compiledRelease/id`, `compiledRelease/bids/details/0/id`, `compiledRelease/bids/details/0/status` |
| `complaints` | 16,622 | 4 | Protestas / Denuncias | `compiledRelease/id`, `compiledRelease/complaints/0/id` |
| `con_amendments` | 55,977 | 19 | Contratos (Contracts) | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/amendments/0/id` |
| `con_documents` | 478,896 | 12 | Contratos (Contracts) | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/documents/0/id` |
| `con_guarantees` | 73,729 | 9 | Contratos (Contracts) | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/guarantees/0/id` |
| `con_imp_fin_breakdown` | 603,320 | 26 | Contratos (Contracts) | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/financialProgress/breakdown/0/id` |
| `con_imp_mil_del_ben_additio` | 15,692 | 11 | Contratos (Contracts) | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/milestones/0/id` |
| `con_imp_mil_deliveries` | 15,692 | 21 | Contratos (Contracts) | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/milestones/0/id` |
| `con_imp_mil_documents` | 586,808 | 13 | Contratos (Contracts) | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/milestones/0/id` |
| `con_imp_milestones` | 9,838,229 | 12 | Contratos (Contracts) | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/milestones/0/id` |
| `con_imp_pur_documents` | 254,843 | 12 | Contratos (Contracts) | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/purchaseOrders/0/id` |
| `con_imp_pur_executionPeriod` | 270,017 | 7 | Contratos (Contracts) | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/purchaseOrders/0/id` |
| `con_imp_purchaseOrders` | 270,383 | 7 | Contratos (Contracts) | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/purchaseOrders/0/id` |
| `con_imp_reportedPayment` | 41,378 | 15 | Contratos (Contracts) | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/reportedPayment/0/id` |
| `con_imp_tra_fin_retentions` | 12,642,308 | 11 | Contratos (Contracts) | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/transactions/0/id` |
| `con_imp_tra_finantialObliga` | 1,806,044 | 11 | Contratos (Contracts) | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/transactions/0/id` |
| `con_imp_transactions` | 1,806,044 | 15 | Contratos (Contracts) | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/implementation/transactions/0/id` |
| `con_investmentProjects` | 8,037 | 7 | Contratos (Contracts) | `compiledRelease/id`, `compiledRelease/contracts/0/id`, `compiledRelease/contracts/0/investmentProjects/0/id` |
| `contracts` | 299,893 | 13 | Contratos (Contracts) | `compiledRelease/id`, `compiledRelease/contracts/0/id` |
| `documents` | 23,842 | 10 | General | `compiledRelease/id`, `compiledRelease/complaints/0/id`, `compiledRelease/complaints/0/documents/0/id` |
| `events` | 240,217 | 10 | Protestas / Denuncias | `compiledRelease/id`, `compiledRelease/complaints/0/id`, `compiledRelease/complaints/0/events/0/id` |
| `intervenients` | 83,775 | 7 | Protestas / Denuncias | `compiledRelease/id`, `compiledRelease/complaints/0/id`, `compiledRelease/complaints/0/intervenients/0/id` |
| `par_additionalIdentifiers` | 252,100 | 7 | Actores Institucionales (Parties) | `compiledRelease/id`, `compiledRelease/parties/0/id`, `compiledRelease/parties/0/additionalIdentifiers/0/id` |
| `par_det_categories` | 3,183,119 | 6 | Actores Institucionales (Parties) | `compiledRelease/id`, `compiledRelease/parties/0/id`, `compiledRelease/parties/0/details/categories/0/id` |
| `par_det_classifications` | 2,929 | 7 | Actores Institucionales (Parties) | `compiledRelease/id`, `compiledRelease/parties/0/id`, `compiledRelease/parties/0/details/classifications/0/id` |
| `par_memberOf` | 48,784 | 6 | Actores Institucionales (Parties) | `compiledRelease/id`, `compiledRelease/parties/0/id`, `compiledRelease/parties/0/memberOf/0/id` |
| `parties` | 1,446,969 | 24 | Actores Institucionales (Parties) | `compiledRelease/id`, `compiledRelease/parties/0/id`, `compiledRelease/parties/0/identifier/id` |
| `pla_bud_budgetBreakdown` | 402,641 | 22 | Planificación (Planning) | `compiledRelease/id`, `compiledRelease/planning/budget/budgetBreakdown/0/id`, `compiledRelease/planning/budget/budgetBreakdown/0/sourceParty/id` |
| `pla_investmentProjects` | 7,598 | 6 | Planificación (Planning) | `compiledRelease/id`, `compiledRelease/planning/investmentProjects/0/id` |
| `pla_items` | 1,793,396 | 9 | Planificación (Planning) | `compiledRelease/id`, `compiledRelease/planning/items/0/id`, `compiledRelease/planning/items/0/classification/id` |
| `records` | 251,234 | 57 | General | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/bidOpening/date` |
| `relatedProcesses` | 8,271 | 7 | General | `compiledRelease/id`, `compiledRelease/relatedProcesses/0/id`, `compiledRelease/relatedProcesses/0/identifier` |
| `releases` | 379,421 | 5 | General | `releases/0/date`, `releases/0/tag`, `releases/0/url` |
| `sec_candidates` | 326 | 6 | Segunda Etapa (Second Stage) | `compiledRelease/id`, `compiledRelease/secondStage/id`, `compiledRelease/secondStage/candidates/0/id` |
| `sec_documents` | 2,133 | 11 | Segunda Etapa (Second Stage) | `compiledRelease/id`, `compiledRelease/secondStage/documents/0/id`, `compiledRelease/secondStage/id` |
| `sec_inv_clarificationMeetin` | 40 | 7 | Segunda Etapa (Second Stage) | `compiledRelease/id`, `compiledRelease/secondStage/invitations/0/id`, `compiledRelease/secondStage/invitations/0/clarificationMeetings/0/id` |
| `sec_inv_cri_req_requirement` | 236 | 9 | Segunda Etapa (Second Stage) | `compiledRelease/id`, `compiledRelease/secondStage/invitations/0/id`, `compiledRelease/secondStage/invitations/0/criteria/0/id` |
| `sec_inv_cri_requirementGrou` | 217 | 7 | Segunda Etapa (Second Stage) | `compiledRelease/id`, `compiledRelease/secondStage/invitations/0/id`, `compiledRelease/secondStage/invitations/0/criteria/0/id` |
| `sec_inv_criteria` | 217 | 8 | Segunda Etapa (Second Stage) | `compiledRelease/id`, `compiledRelease/secondStage/invitations/0/id`, `compiledRelease/secondStage/invitations/0/criteria/0/id` |
| `sec_inv_documents` | 2,004 | 11 | Segunda Etapa (Second Stage) | `compiledRelease/id`, `compiledRelease/secondStage/invitations/0/id`, `compiledRelease/secondStage/invitations/0/documents/0/id` |
| `sec_inv_enquiries` | 746 | 12 | Segunda Etapa (Second Stage) | `compiledRelease/id`, `compiledRelease/secondStage/invitations/0/id`, `compiledRelease/secondStage/invitations/0/enquiries/0/id` |
| `sec_inv_ite_additionalClass` | 3,182 | 9 | Segunda Etapa (Second Stage) | `compiledRelease/id`, `compiledRelease/secondStage/invitations/0/id`, `compiledRelease/secondStage/invitations/0/items/0/id` |
| `sec_inv_ite_attributes` | 5 | 8 | Segunda Etapa (Second Stage) | `compiledRelease/id`, `compiledRelease/secondStage/invitations/0/id`, `compiledRelease/secondStage/invitations/0/items/0/id` |
| `sec_inv_ite_subItems` | 1,137 | 13 | Segunda Etapa (Second Stage) | `compiledRelease/id`, `compiledRelease/secondStage/invitations/0/id`, `compiledRelease/secondStage/invitations/0/items/0/id` |
| `sec_inv_items` | 3,182 | 17 | Segunda Etapa (Second Stage) | `compiledRelease/id`, `compiledRelease/secondStage/invitations/0/id`, `compiledRelease/secondStage/invitations/0/items/0/id` |
| `sec_inv_lots` | 352 | 14 | Segunda Etapa (Second Stage) | `compiledRelease/id`, `compiledRelease/secondStage/invitations/0/id`, `compiledRelease/secondStage/invitations/0/lots/0/id` |
| `sec_inv_notifiedSuppliers` | 890 | 6 | Segunda Etapa (Second Stage) | `compiledRelease/id`, `compiledRelease/secondStage/invitations/0/id`, `compiledRelease/secondStage/invitations/0/notifiedSuppliers/0/id` |
| `sec_inv_submitters` | 555 | 6 | Segunda Etapa (Second Stage) | `compiledRelease/id`, `compiledRelease/secondStage/invitations/0/id`, `compiledRelease/secondStage/invitations/0/submitters/0/id` |
| `sec_invitations` | 217 | 38 | Segunda Etapa (Second Stage) | `compiledRelease/id`, `compiledRelease/secondStage/invitations/0/id`, `compiledRelease/secondStage/invitations/0/bidOpening/date` |
| `sources` | 250,385 | 6 | General | `compiledRelease/id`, `compiledRelease/sources/0/id` |
| `ten_clarificationMeetings` | 34,780 | 7 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/clarificationMeetings/0/id` |
| `ten_cri_req_requirements` | 222,871 | 9 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/criteria/0/id` |
| `ten_cri_requirementGroups` | 191,458 | 7 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/criteria/0/id` |
| `ten_criteria` | 191,458 | 9 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/criteria/0/id` |
| `ten_documents` | 1,800,198 | 12 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/documents/0/id` |
| `ten_enquiries` | 292,027 | 12 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/enquiries/0/id` |
| `ten_ite_additionalClassific` | 5,691,772 | 9 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/items/0/id` |
| `ten_ite_attributes` | 9,495,370 | 8 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/items/0/id` |
| `ten_ite_ben_additionalIdent` | 87,432 | 9 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/items/0/id` |
| `ten_ite_beneficiaries` | 58,589 | 13 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/items/0/id` |
| `ten_ite_subItems` | 2,531,319 | 14 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/items/0/id` |
| `ten_ite_sub_attributes` | 2,069,559 | 9 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/items/0/id` |
| `ten_items` | 5,665,238 | 18 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/items/0/id` |
| `ten_lot_attributes` | 1,075,174 | 8 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/lots/0/id` |
| `ten_lot_sustainability` | 290 | 7 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/lots/0/id` |
| `ten_lots` | 1,075,174 | 15 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/lots/0/id` |
| `ten_notifiedSuppliers` | 762,306 | 6 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/notifiedSuppliers/0/id` |
| `ten_participationFees` | 749 | 9 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/participationFees/0/id` |
| `ten_suitability` | 3,377 | 5 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id` |
| `ten_tenderers` | 341,725 | 6 | Convocatoria (Tender) | `compiledRelease/id`, `compiledRelease/tender/id`, `compiledRelease/tender/tenderers/0/id` |

---

## 4. Matriz de Variables Candidatas para Selección de Características MSU

| Variable OCDS | Tabla Origen | Tipo de Dato | Rol Analítico | Desafío Técnico |
| :--- | :--- | :--- | :--- | :--- |
| `buyer/name` | `licitaciones.records` | Categórico Nominal | Entidad Convocante | Alta cardinalidad nominal (`376` entidades en el corpus; `369` en 2023–2026) |
| `procurementMethodDetails` | `licitaciones.records` | Categórico Nominal | Modalidad de Llamado | Deriva y desbalanceo de modalidades (Ley 2051 vs. Ley 7021) |
| `tender/value/amount` | `licitaciones.records` | Numérico Continuo | Monto Estimado del Llamado | Asimetría positiva extrema, colas pesadas |
| `awards/value/amount` | `licitaciones.awards` | Numérico Continuo | Monto Adjudicado | Relación de descuento frente al monto estimado |
| `awa_suppliers/id` | `licitaciones.awa_suppliers` | Categórico Nominal | RUC del Proveedor Adjudicado | Alta cardinalidad (`19,054` nombres / `19,051` IDs en el corpus; `4,662` en 2023–2026) |
| `ten_tenderers/id` | `licitaciones.ten_tenderers` | Categórico Nominal | RUC del Oferente Participante | Competitividad y número de oferentes concurrentes |
| `ten_items/classification/id` | `licitaciones.ten_items` | Categórico Jerárquico | Código de Rubro / Catálogo | Desagregación en árbol de 5 niveles de productos |
| `tenderPeriod/durationDays` | Derivada Temporal | Numérico Entero | Duración del Periodo de Ofertas | Variabilidad y plazos abreviados según modalidad |
| `complaints/id` | `licitaciones.complaints` | Etiqueta Binaria / Conteos | Protestas y Denuncias | Etiqueta parcial Positive-Unlabeled (PU) |

---

## 5. Vistas Analíticas Tipificadas (Capa Plata / Silver) en DuckDB

Para resolver el desafío técnico de la tipificación en CSVs crudos (`VARCHAR`) y acelerar las consultas analíticas de los notebooks Marimo, se despliegan vistas relacionales tipificadas que aplican `TRY_CAST`, normalización temporal y cálculo de banderas de calidad:

| Vista Analítica | Esquema Base | Propósito y Transformaciones Clave | Columnas Principales |
| :--- | :--- | :--- | :--- |
| `v_records_tipificados` | `licitaciones` | Tipificación de fechas ISO 8601 a `TIMESTAMP`, derivación de `t0` (fecha de convocatoria), montos a `DOUBLE`, duración en días (`date_diff`) y régimen legal según `t0` (corte sep. 2023). | `ocid`, `tender_id`, `buyer_name`, `t0`, `tender_amount`, `tender_duration_days`, `anho_cohorte`, `regimen_legal` |
| `v_awards_tipificados` | `licitaciones` | Limpieza de separadores de miles en montos adjudicados, casteo a `DOUBLE` y banderas booleanas de valor nulo o centinela. | `ocid`, `award_id`, `award_date`, `award_amount`, `award_amount_is_sentinel`, `anho_cohorte` |
| `v_awa_suppliers_tipificados` | `licitaciones` | Extracción limpia de RUC y razón social de los proveedores adjudicados. | `ocid`, `award_id`, `supplier_id`, `supplier_name`, `anho_cohorte` |
| `v_complaints_tipificados` | `licitaciones` | Normalización de identificadores de protestas y denuncias formales para etiquetado PU. | `ocid`, `complaint_id`, `anho_cohorte` |
| `v_resumen_proceso_analitico` | `licitaciones` | Consolidación por proceso: agrega montos adjudicados, proveedores únicos, protestas, etiqueta `has_complaint` (PU), ratio de descuento y fecha `t0`. | `ocid`, `buyer_name`, `t0`, `tender_amount`, `total_monto_adjudicado`, `total_proveedores_unicos`, `has_complaint`, `discount_ratio` |

---

## 6. Reglas de Consulta y Buenas Prácticas DuckDB en Entorno Local

> [!TIP]
> - **Lecturas Concurrentes:** Todas las consultas analíticas en Python y Marimo deben utilizar `read_only=True` para permitir múltiples conexiones concurrentes sin generar colisiones de archivo.
> - **Pragmas de Cómputo:** Mantener en toda sesión `threads=12`, `memory_limit='16GB'` y `temp_directory='D:/Temp/duckdb_tmp'`.
> - **Partición Temporal por $t_0$:** Utilizar siempre la fecha real de convocatoria $t_0$ (y no `anho_cohorte`, que refleja el año de compilación del archivo CSV) para cortar regímenes normativos y evitar *data leakage*.
> - **Uso de Vistas Tipificadas:** Para exploración y preparación, consultar preferentemente `v_resumen_proceso_analitico` y `v_records_tipificados` para disponer de tipos nativos sin repetir conversiones SQL.