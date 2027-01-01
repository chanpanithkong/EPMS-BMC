ICT BMC   /   ENTERPRISE SOFTWARE ENGINEERING DIVISION

Retail POS

Electronics & Phone Shops

Software Requirements Specification

Document identifier     ICTBMC-EPOS-SRS-2026-001

Version     1.0 / Draft for stakeholder review

Issue date     12 December 2026

Prepared for     Electronics retailers, store managers and service teams

Organization     ICT BMC, Cambodia

Deployment     Cloud multi-tenant or on-premises

Languages and currencies     English / Khmer     •     USD / KHR

Reference structure     ISO/IEC/IEEE 29148:2018

Approvals     Pending

Illustrative amounts and policies support acceptance testing. Appendix M lists the decisions required from the business, finance and technology leads.

# 2. Document Control

### 2.1 Ownership and audience

ICT BMC Enterprise Software Engineering Division maintains this proposed baseline for retailers of mobile phones, laptops, consumer electronics and accessories in Cambodia. It supports review by shop owners, buyers, sales staff, technicians, service coordinators, finance teams and developers.

### 2.2 Approval record

| Decision owner | Review responsibility | Status |
| --- | --- | --- |
| Retail director | Product scope, service channels and branch rollout | Pending |
| Stock and purchasing leads | Serial capture, receiving, costs, stock discrepancies and supplier returns | Pending |
| Service manager | Warranty terms, repair intake, used-device inspection and release | Pending |
| Finance and local advisers | Tax, trade credits, deposits, returns, documentation and financial controls | Pending |
| Technology and privacy leads | Hosting, role permissions, customer evidence and retention | Pending |

### 2.3 Change control

Review the affected requirement IDs, active stock positions, history, integration contracts and acceptance fixtures before approving a revision. Retain the policy attached to each prior sale, credit and service decision.

### 2.4 Document identity

ICTBMC-EPOS-SRS-2026-001. Version 1.0 dated 12 December 2026. Draft for stakeholder review.

# 3. Revision History

| Version | Date | Scope | Approval |
| --- | --- | --- | --- |
| 1.0 | 12 December 2026 | Initial multi-store electronics retail and after-sales requirements | Pending |

4. Table of Contents

2. Document Control  2

3. Revision History  3

5. Introduction  6

6. Overall Description  7

7. Functional Requirements  12

8. Business Rules  29

9. Non-Functional Requirements  33

10. Database Design  36

11. Entity Relationship Diagram (ERD)  102

12. System Architecture  120

13. System Workflows  123

14. User Interface Requirements  139

15. API Specifications  176

16. Role and Permission Matrix  220

17. Data Validation Rules  223

18. Error Handling  224

19. Security Requirements  225

20. Reporting Requirements  227

21. Integration Requirements  231

22. Acceptance Criteria  232

23. Test Scenarios (Given-When-Then)  246

24. Project Scope and Implementation Phases  260

25. Risks and Mitigation  261

26. Appendices  262

Contents  /  Appendices

Appendix A. Docker Compose Deployment Blueprint  263

Appendix B. Requirements Traceability Matrix  264

Appendix C. Database Data Dictionary Catalogue  275

Appendix D. API Endpoint Inventory  279

Appendix E. UI Screen Inventory and Navigation Map  280

Appendix F. Accounting Export and Control Accounts  283

Appendix G. Document Numbering Conventions  285

Appendix H. Business Document Status Transitions  286

Appendix I. Sample Business Data and Transaction Scenarios  289

Appendix J. Environment Variable and Configuration Specifications  290

Appendix K. Business Document Templates  291

Appendix L. Data Migration and Reconciliation Plan  292

Appendix M. Outstanding Stakeholder Decisions and Assumptions  293

Appendix N. Requirements Coverage Summary and Quality Control Report  294

Appendix O. Mermaid Diagram Source  298

# 5. Introduction

### 5.1 Purpose

Store teams need to distinguish a model from the exact device in a customer's hand. The system links a physical device, every authorized hardware reference, its original purchase cost, sale, warranty, return and service history. Accessories use count-based stock when the SKU requires no individual identity.

### 5.2 Scope

The baseline covers phones, tablets, computers, wearables, accessories, spare parts and used merchandise. It includes counter and assisted sales, preorders, deposits, bundles, cash and electronic settlement, inter-store transfers, warranties, supplier cases, customer repairs and trade-ins. Online marketplaces, carrier activation, credit underwriting, device unlocking, repair diagnostics and a general ledger are outside the proposed release.

### 5.3 Key terms

| Term | System meaning |
| --- | --- |
| Model and SKU | A product family and its specific sellable variant, such as P10, 128 GB, black, local region. |
| Device | One physical unit with a permanent internal ID. It can have several hardware references. |
| IMEI | An equipment identifier captured for a supported cellular device. Two identifiers associated with one handset still represent one physical unit. |
| Serial-only product | A tracked unit such as a laptop for which the manufacturer serial is the primary lookup. |
| Quantity item | A count-based product such as a cable or case. A barcode identifies the SKU and optional pack quantity. |
| RMA | A supplier return authorization linking a sent unit with its documented repair, credit or replacement. |
| Custody | The current physical holder, independently of who owns the merchandise. |

### 5.4 Reference basis

The ICT BMC format uses ISO/IEC/IEEE 29148:2018 as a requirements-engineering reference. The example coverage periods, amounts, approval thresholds and customer-evidence rules require merchant approval. They are proposed product behavior for testing.

# 6. Overall Description

### 6.1 Product perspective

A merchant operates stores with controlled sales registers, display cabinets, return areas and service desks. Product master data may span stores. A physical unit can occupy only one current custody position. A trade-in can become store property through an approved acquisition. A repair handset remains customer property through collection.

System context of the Retail POS for Electronics & Phone Shops

### 6.2 Product Functions Summary

The EPOS consists of 16 modules. The dependency column lists modules whose services or data the module requires; the phase column refers to Section 24.

| Module ID | Module Name | Required Capabilities | Depends on | Phase | Type | FRs |
| --- | --- | --- | --- | --- | --- | --- |
| M01 | Stores and access control | outlets, terminals, users, grants | Merchant provisioning | 1 | Core | 8 |
| M02 | Products and compatibility | models, skus, barcodes, compatibility | IAM and outlet scope | 1 | Core | 8 |
| M03 | Devices and identifiers | devices, identifiers, condition checks, device events | IAM and outlet scope | 1 | Core | 10 |
| M04 | Suppliers and receiving | suppliers, purchase orders, receipts, receipt lines | IAM and outlet scope | 1 | Core | 8 |
| M05 | Inventory and transfers | locations, balances, movements, transfers | IAM and outlet scope | 2 | Core | 10 |
| M06 | Prices and bundles | prices, bundles, promotions, overrides | IAM and outlet scope | 2 | Core | 8 |
| M07 | Counter sales and invoices | carts, cart lines, sales, sale lines | IAM and outlet scope | 2 | Core | 10 |
| M08 | Payments and credit balances | tenders, provider events, fx rates, store credits | IAM and outlet scope | 2 | Core | 8 |
| M09 | Customers and reservations | customers, consents, reservations, deposits | IAM and outlet scope | 2 | Core | 8 |
| M10 | Warranty and supplier claims | policies, entitlements, claims, supplier cases | IAM and outlet scope | 3 | Core | 10 |
| M11 | Returns and exchanges | returns, inspections, refunds, exchanges | IAM and outlet scope | 3 | Core | 8 |
| M12 | Trade-ins and used merchandise | intakes, appraisals, trade offers, acquisitions | IAM and outlet scope | 3 | Core | 8 |
| M13 | Repair desk and parts | jobs, estimates, part issues, job events | IAM and outlet scope | 3 | Core | 8 |
| M14 | Stocktake and loss review | counts, observations, discrepancies, adjustments | IAM and outlet scope | 3 | Core | 8 |
| M15 | Daily finance and accounting | shifts, cash entries, closings, journals | IAM and outlet scope | 2 | Core | 8 |
| M16 | Reporting and governance | report runs, audit events, imports, documents | IAM and outlet scope | 4 | Core | 8 |

Module dependency map

### 6.3 User classes

| Role code | User class (role) | Characteristics and typical use | Main modules |
| --- | --- | --- | --- |
| ADM | System administrator | Assigned duties in stores and access control. | IAM |
| CAT | Catalogue manager | Assigned duties in products and compatibility, prices and bundles. | CAT, PRC |
| STOCK | Stock controller | Assigned duties in devices and identifiers, inventory and transfers, suppliers and receiving, stocktake and loss review, products and compatibility. | CAT, DEV, PUR, INV, CNT |
| BUY | Purchasing officer | Assigned duties in suppliers and receiving, trade-ins and used merchandise, devices and identifiers, products and compatibility, payments and credit balances, inventory and transfers. | CAT, DEV, PUR, INV, PAY, TRD |

6.3 User classes

| Role code | User class (role) | Characteristics and typical use | Main modules |
| --- | --- | --- | --- |
| CASH | Cashier | Assigned duties in counter sales and invoices, products and compatibility, devices and identifiers, inventory and transfers, prices and bundles, payments and credit balances, customers and reservations, daily finance and accounting, reporting and governance, returns and exchanges. | CAT, DEV, INV, PRC, POS, PAY, CRM, RET, FIN, RPT |
| FIN | Finance officer | Assigned duties in payments and credit balances, daily finance and accounting, returns and exchanges, trade-ins and used merchandise, counter sales and invoices, reporting and governance. | POS, PAY, RET, TRD, FIN, RPT |
| SALES | Sales associate | Assigned duties in customers and reservations, products and compatibility, devices and identifiers, prices and bundles, counter sales and invoices, inventory and transfers. | CAT, DEV, INV, PRC, POS, CRM |
| SERVICE | Service coordinator | Assigned duties in warranty and supplier claims, devices and identifiers, repair desk and parts, counter sales and invoices, reporting and governance. | DEV, POS, WAR, REP, RPT |
| SUP | Store supervisor | Assigned duties in returns and exchanges, stores and access control, prices and bundles, devices and identifiers, inventory and transfers, counter sales and invoices, payments and credit balances, customers and reservations, warranty and supplier claims, trade-ins and used merchandise, repair desk and parts, stocktake and loss review, daily finance and accounting, suppliers and receiving, reporting and governance. | IAM, DEV, PUR, INV, PRC, POS, PAY, CRM, WAR, RET, TRD, REP, CNT, FIN, RPT |
| TECH | Repair technician | Assigned duties in repair desk and parts, devices and identifiers, warranty and supplier claims, inventory and transfers. | DEV, INV, WAR, REP |
| AUD | Inventory auditor | Assigned duties in stocktake and loss review, reporting and governance, inventory and transfers, daily finance and accounting, counter sales and invoices, devices and identifiers, payments and credit balances. | DEV, INV, POS, PAY, CNT, FIN, RPT |
| SYS | Service worker | Assigned duties in stores and access control, products and compatibility, devices and identifiers, suppliers and receiving, inventory and transfers, prices and bundles, counter sales and invoices, payments and credit balances, customers and reservations, warranty and supplier claims, returns and exchanges, trade-ins and used merchandise, repair desk and parts, stocktake and loss review, daily finance and accounting, reporting and governance. | IAM, CAT, DEV, PUR, INV, PRC, POS, PAY, CRM, WAR, RET, TRD, REP, CNT, FIN, RPT |

### 6.4 Operating environment

Desktop and tablet browsers connect to a central cloud application or a controlled on-premises service. USB scanners, thermal receipt printers, warranty label printers and cash drawers use approved device profiles. Access is scoped by staff identity, merchant, branch, terminal and current assignment.

### 6.5 Constraints

Final posting requires the authoritative inventory service. A disconnected terminal retains a marked draft and recovers the original provider reference before collecting any further payment. A carton mismatch cannot be corrected by silently overwriting a posted device identity.

### 6.6 Pilot inputs

The retailer provides a SKU list with tracking mode, sample device labels, local warranties, approved store roles, service forms, payment test access, opening serials, available accessory quantities and outstanding repair and supplier cases.

# 7. Functional Requirements

Every functional requirement has a measurable acceptance criterion in Section 22. API permissions are upper bounds. The current operator, outlet, ownership and state checks in Section 16 apply to each action, including barcode scans and imports.

### 7.0 Requirement Summary by Module

| Module | Mandatory (M) | Optional (O) | Total | FR range |
| --- | --- | --- | --- | --- |
| M01 Stores and access control | 8 | 0 | 8 | FR-001 – FR-008 |
| M02 Products and compatibility | 8 | 0 | 8 | FR-009 – FR-016 |
| M03 Devices and identifiers | 10 | 0 | 10 | FR-017 – FR-026 |
| M04 Suppliers and receiving | 8 | 0 | 8 | FR-027 – FR-034 |
| M05 Inventory and transfers | 10 | 0 | 10 | FR-035 – FR-044 |
| M06 Prices and bundles | 8 | 0 | 8 | FR-045 – FR-052 |
| M07 Counter sales and invoices | 10 | 0 | 10 | FR-053 – FR-062 |
| M08 Payments and credit balances | 8 | 0 | 8 | FR-063 – FR-070 |
| M09 Customers and reservations | 8 | 0 | 8 | FR-071 – FR-078 |
| M10 Warranty and supplier claims | 10 | 0 | 10 | FR-079 – FR-088 |
| M11 Returns and exchanges | 8 | 0 | 8 | FR-089 – FR-096 |
| M12 Trade-ins and used merchandise | 8 | 0 | 8 | FR-097 – FR-104 |
| M13 Repair desk and parts | 8 | 0 | 8 | FR-105 – FR-112 |
| M14 Stocktake and loss review | 8 | 0 | 8 | FR-113 – FR-120 |
| M15 Daily finance and accounting | 8 | 0 | 8 | FR-121 – FR-128 |
| M16 Reporting and governance | 8 | 0 | 8 | FR-129 – FR-136 |
| Total | 136 | 0 | 136 |  |

### 7.1 M01 Stores and access control

Capabilities — outlets, terminals, users, grants. Dependencies — Merchant provisioning.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
| --- | --- | --- | --- |
| FR-001 | M | Assign each retail outlet a distinct code within its merchant | The system shall assign each retail outlet a distinct code within its merchant. Acceptance: AC-001 (Section 22). Trace: Rules: BR-IAM-01; Tables: outlets; API: API-IAM-005; UI: UI-IAM-01 |
| FR-002 | M | Preserve source store details on historical invoices | The system shall preserve source store details on historical invoices. Acceptance: AC-002 (Section 22). Trace: Rules: BR-IAM-01; Tables: outlets; API: API-IAM-006; UI: UI-IAM-01 |
| FR-003 | M | Bind a register to its authorized store and drawer profile | The system shall bind a register to its authorized store and drawer profile. Acceptance: AC-003 (Section 22). Trace: Rules: BR-IAM-02; Tables: terminals; API: API-IAM-012; UI: UI-IAM-02 |
| FR-004 | M | Revoke posting access on a retired register | The system shall revoke posting access on a retired register. Acceptance: AC-004 (Section 22). Trace: Rules: BR-IAM-02; Tables: terminals; API: API-IAM-013; UI: UI-IAM-02 |
| FR-005 | M | Revoke active sessions when a staff account is disabled | The system shall revoke active sessions when a staff account is disabled. Acceptance: AC-005 (Section 22). Trace: Tables: users; API: API-IAM-019; UI: UI-IAM-03 |
| FR-006 | M | Require step-up authentication for privileged administration | The system shall require step-up authentication for privileged administration. Acceptance: AC-006 (Section 22). Trace: Tables: users; API: API-IAM-017; UI: UI-IAM-03 |
| FR-007 | M | Restrict access by store, duty and effective dates | The system shall restrict access by store, duty and effective dates. Acceptance: AC-007 (Section 22). Trace: Tables: grants; API: API-IAM-025; UI: UI-IAM-04 |
| FR-008 | M | Expire temporary access on the recorded boundary | The system shall expire temporary access on the recorded boundary. Acceptance: AC-008 (Section 22). Trace: Tables: grants; API: API-IAM-026; UI: UI-IAM-04 |

### 7.2 M02 Products and compatibility

Capabilities — models, skus, barcodes, compatibility. Dependencies — IAM and outlet scope.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
| --- | --- | --- | --- |
| FR-009 | M | Maintain one model identity with its manufacturer and product family | The system shall maintain one model identity with its manufacturer and product family. Acceptance: AC-009 (Section 22). Trace: Rules: BR-CAT-01; Tables: models; API: API-CAT-005; UI: UI-CAT-01 |
| FR-010 | M | Retain invoice descriptions after catalogue retirement | The system shall retain invoice descriptions after catalogue retirement. Acceptance: AC-010 (Section 22). Trace: Rules: BR-CAT-01; Tables: models; API: API-CAT-006; UI: UI-CAT-01 |
| FR-011 | M | Configure tracking as IMEI, manufacturer serial or quantity by SKU | The system shall configure tracking as IMEI, manufacturer serial or quantity by SKU. Acceptance: AC-011 (Section 22). Trace: Rules: BR-CAT-02; Tables: skus; API: API-CAT-012; UI: UI-CAT-02 |
| FR-012 | M | Keep regional and storage variants distinct | The system shall keep regional and storage variants distinct. Acceptance: AC-012 (Section 22). Trace: Rules: BR-CAT-02; Tables: skus; API: API-CAT-010; UI: UI-CAT-02 |
| FR-013 | M | Resolve a product barcode to one active SKU and pack size | The system shall resolve a product barcode to one active SKU and pack size. Acceptance: AC-013 (Section 22). Trace: Tables: barcodes; API: API-CAT-018; UI: UI-CAT-03 |
| FR-014 | M | Require a unique device scan for serialized merchandise | The system shall require a unique device scan for serialized merchandise. Acceptance: AC-014 (Section 22). Trace: Tables: barcodes; API: API-CAT-019; UI: UI-CAT-03 |
| FR-015 | M | Maintain reviewed accessory-to-device compatibility records | The system shall maintain reviewed accessory-to-device compatibility records. Acceptance: AC-015 (Section 22). Trace: Tables: compatibility; API: API-CAT-025; UI: UI-CAT-04 |
| FR-016 | M | Warn about incompatible selections without inventing compatibility | The system shall warn about incompatible selections without inventing compatibility. Acceptance: AC-016 (Section 22). Trace: Tables: compatibility; API: API-CAT-023; UI: UI-CAT-04 |

### 7.3 M03 Devices and identifiers

Capabilities — devices, identifiers, condition checks, device events. Dependencies — IAM and outlet scope.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
| --- | --- | --- | --- |
| FR-017 | M | Assign one immutable internal identity per physical device | The system shall assign one immutable internal identity per physical device. Acceptance: AC-017 (Section 22). Trace: Rules: BR-DEV-01; Tables: devices; API: API-DEV-004; UI: UI-DEV-01, UI-DEV-05 |
| FR-018 | M | Separate customer property, consigned units and merchant inventory | The system shall separate customer property, consigned units and merchant inventory. Acceptance: AC-018 (Section 22). Trace: Rules: BR-DEV-01; Tables: devices; API: API-DEV-003; UI: UI-DEV-01, UI-DEV-05 |
| FR-019 | M | Capture identifier values as text and validate their type-specific format | The system shall capture identifier values as text and validate their type-specific format. Acceptance: AC-019 (Section 22). Trace: Rules: BR-DEV-02; Tables: identifiers; API: API-DEV-010; UI: UI-DEV-02, UI-DEV-05 |
| FR-020 | M | Prevent one active hardware identifier from representing multiple device records | The system shall prevent one active hardware identifier from representing multiple device records. Acceptance: AC-020 (Section 22). Trace: Rules: BR-DEV-02; Tables: identifiers; API: API-DEV-011; UI: UI-DEV-02, UI-DEV-05 |
| FR-021 | M | Record physical condition, included accessories and inspection evidence before resale | The system shall record physical condition, included accessories and inspection evidence before resale. Acceptance: AC-021 (Section 22). Trace: Tables: condition_checks; API: API-DEV-016; UI: UI-DEV-03 |
| FR-022 | M | Keep prior inspections when a later grade is approved | The system shall keep prior inspections when a later grade is approved. Acceptance: AC-022 (Section 22). Trace: Tables: condition_checks; API: API-DEV-015; UI: UI-DEV-03 |
| FR-023 | M | Trace a physical unit across receipt, movement, sale, return and replacement | The system shall trace a physical unit across receipt, movement, sale, return and replacement. Acceptance: AC-023 (Section 22). Trace: Tables: device_events; API: API-DEV-020; UI: UI-DEV-04, UI-DEV-05 |
| FR-024 | M | Restrict identity corrections to reviewed, attributable evidence | The system shall restrict identity corrections to reviewed, attributable evidence. Acceptance: AC-024 (Section 22). Trace: Tables: device_events; API: API-DEV-019; UI: UI-DEV-04, UI-DEV-05 |
| FR-025 | M | Serial-only products | The system shall accept a manufacturer serial for a serial-tracked laptop without requiring a cellular identifier. Acceptance: AC-025 (Section 22). Trace: Tables: devices, identifiers, skus; API: API-DEV-004, API-DEV-010; UI: UI-DEV-01, UI-DEV-05, UI-DEV-02 |
| FR-026 | M | Identity conflict review | The system shall preserve the captured reference and quarantine conflicting inventory until independent review. Acceptance: AC-026 (Section 22). Trace: Tables: devices, identifiers, receipt_lines; API: API-DEV-003, API-DEV-010; UI: UI-DEV-01, UI-DEV-05, UI-DEV-02 |

### 7.4 M04 Suppliers and receiving

Capabilities — suppliers, purchase orders, receipts, receipt lines. Dependencies — IAM and outlet scope.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
| --- | --- | --- | --- |
| FR-027 | M | Allow purchasing only from approved suppliers | The system shall allow purchasing only from approved suppliers. Acceptance: AC-027 (Section 22). Trace: Rules: BR-PUR-01; Tables: suppliers; API: API-PUR-005; UI: UI-PUR-01 |
| FR-028 | M | Preserve historic purchase and supplier warranty references | The system shall preserve historic purchase and supplier warranty references. Acceptance: AC-028 (Section 22). Trace: Rules: BR-PUR-01; Tables: suppliers; API: API-PUR-006; UI: UI-PUR-01 |
| FR-029 | M | Approve quantity, SKU and cost before a standard receipt | The system shall approve quantity, SKU and cost before a standard receipt. Acceptance: AC-029 (Section 22). Trace: Rules: BR-PUR-02; Tables: purchase_orders; API: API-PUR-012; UI: UI-PUR-02 |
| FR-030 | M | Track the remaining quantity on a partial shipment | The system shall track the remaining quantity on a partial shipment. Acceptance: AC-030 (Section 22). Trace: Rules: BR-PUR-02; Tables: purchase_orders; API: API-PUR-013; UI: UI-PUR-02 |
| FR-031 | M | Deduplicate a supplier delivery by merchant, supplier and source reference | The system shall deduplicate a supplier delivery by merchant, supplier and source reference. Acceptance: AC-031 (Section 22). Trace: Tables: receipts; API: API-PUR-020; UI: UI-PUR-03 |
| FR-032 | M | Separate inspection holds from sellable on-hand | The system shall separate inspection holds from sellable on-hand. Acceptance: AC-032 (Section 22). Trace: Tables: receipts; API: API-PUR-021; UI: UI-PUR-03 |
| FR-033 | M | Reconcile unique device count with accepted serialized quantity | The system shall reconcile unique device count with accepted serialized quantity. Acceptance: AC-033 (Section 22). Trace: Rules: BR-PUR-04; Tables: receipt_lines; API: API-PUR-027; UI: UI-PUR-04 |
| FR-034 | M | Allocate landed cost using the selected purchase basis | The system shall allocate landed cost using the selected purchase basis. Acceptance: AC-034 (Section 22). Trace: Rules: BR-PUR-04; Tables: receipt_lines; API: API-PUR-025; UI: UI-PUR-04 |

### 7.5 M05 Inventory and transfers

Capabilities — locations, balances, movements, transfers. Dependencies — IAM and outlet scope.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
| --- | --- | --- | --- |
| FR-035 | M | Separate display stock, back room, demo units, returns and workshop custody | The system shall separate display stock, back room, demo units, returns and workshop custody. Acceptance: AC-035 (Section 22). Trace: Rules: BR-INV-01; Tables: locations; API: API-INV-005; UI: UI-INV-01 |
| FR-036 | M | Block location retirement while units or quantities remain | The system shall block location retirement while units or quantities remain. Acceptance: AC-036 (Section 22). Trace: Rules: BR-INV-01; Tables: locations; API: API-INV-003; UI: UI-INV-01 |
| FR-037 | M | Reserve specific devices and finite accessory quantities atomically | The system shall reserve specific devices and finite accessory quantities atomically. Acceptance: AC-037 (Section 22). Trace: Rules: BR-INV-02; Tables: balances; API: API-INV-009; UI: UI-INV-02 |
| FR-038 | M | Protect a newer reservation from stale release requests | The system shall protect a newer reservation from stale release requests. Acceptance: AC-038 (Section 22). Trace: Rules: BR-INV-02; Tables: balances; API: API-INV-010; UI: UI-INV-02 |
| FR-039 | M | Append linked stock events for every custody change | The system shall append linked stock events for every custody change. Acceptance: AC-039 (Section 22). Trace: Tables: movements; API: API-INV-014; UI: UI-INV-03 |
| FR-040 | M | Correct committed movements through compensating entries | The system shall correct committed movements through compensating entries. Acceptance: AC-040 (Section 22). Trace: Tables: movements; API: API-INV-013; UI: UI-INV-03 |
| FR-041 | M | Retain per-device transit custody between stores | The system shall retain per-device transit custody between stores. Acceptance: AC-041 (Section 22). Trace: Tables: transfers; API: API-INV-019; UI: UI-INV-04 |
| FR-042 | M | Identify the exact missing unit in a partial transfer | The system shall identify the exact missing unit in a partial transfer. Acceptance: AC-042 (Section 22). Trace: Tables: transfers; API: API-INV-020; UI: UI-INV-04 |
| FR-043 | M | Accessory valuation | The system shall calculate the moving-average cost of count-only goods from existing quantity and accepted purchase cost within one outlet currency. Acceptance: AC-043 (Section 22). Trace: Tables: balances, receipt_lines; API: API-INV-008, API-PUR-020; UI: UI-INV-02, UI-PUR-03 |
| FR-044 | M | Reorder threshold | The system shall compare available stock with each store's configured minimum and show open orders separately. Acceptance: AC-044 (Section 22). Trace: Tables: balances, skus, purchase_orders; API: API-INV-007, API-RPT-003; UI: UI-INV-02, UI-RPT-01 |

### 7.6 M06 Prices and bundles

Capabilities — prices, bundles, promotions, overrides. Dependencies — IAM and outlet scope.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
| --- | --- | --- | --- |
| FR-045 | M | Resolve the active price by variant, channel, currency and store | The system shall resolve the active price by variant, channel, currency and store. Acceptance: AC-045 (Section 22). Trace: Rules: BR-PRC-01; Tables: prices; API: API-PRC-005; UI: UI-PRC-01 |
| FR-046 | M | Keep prior sale prices unchanged after a catalogue update | The system shall keep prior sale prices unchanged after a catalogue update. Acceptance: AC-046 (Section 22). Trace: Rules: BR-PRC-01; Tables: prices; API: API-PRC-003; UI: UI-PRC-01 |
| FR-047 | M | Validate component availability before reserving a complete bundle | The system shall validate component availability before reserving a complete bundle. Acceptance: AC-047 (Section 22). Trace: Rules: BR-PRC-02; Tables: bundles; API: API-PRC-011; UI: UI-PRC-02 |
| FR-048 | M | Preserve each component's allocated value for later returns | The system shall preserve each component's allocated value for later returns. Acceptance: AC-048 (Section 22). Trace: Rules: BR-PRC-02; Tables: bundles; API: API-PRC-009; UI: UI-PRC-02 |
| FR-049 | M | Apply eligible promotions once under the configured stacking rule | The system shall apply eligible promotions once under the configured stacking rule. Acceptance: AC-049 (Section 22). Trace: Tables: promotions; API: API-PRC-017; UI: UI-PRC-03 |
| FR-050 | M | Exclude a promotion at its end instant | The system shall exclude a promotion at its end instant. Acceptance: AC-050 (Section 22). Trace: Tables: promotions; API: API-PRC-018; UI: UI-PRC-03 |
| FR-051 | M | Require independent review for restricted price changes | The system shall require independent review for restricted price changes. Acceptance: AC-051 (Section 22). Trace: Tables: overrides; API: API-PRC-024; UI: UI-PRC-04 |
| FR-052 | M | Hide procurement cost from unauthorized users during review | The system shall hide procurement cost from unauthorized users during review. Acceptance: AC-052 (Section 22). Trace: Tables: overrides; API: API-PRC-025; UI: UI-PRC-04 |

### 7.7 M07 Counter sales and invoices

Capabilities — carts, cart lines, sales, sale lines. Dependencies — IAM and outlet scope.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
| --- | --- | --- | --- |
| FR-053 | M | Hold a mixed basket with named devices and quantity accessories | The system shall hold a mixed basket with named devices and quantity accessories. Acceptance: AC-053 (Section 22). Trace: Rules: BR-POS-01; Tables: carts; API: API-POS-005; UI: UI-POS-01, UI-POS-05 |
| FR-054 | M | Refresh expired or changed claims before taking payment | The system shall refresh expired or changed claims before taking payment. Acceptance: AC-054 (Section 22). Trace: Rules: BR-POS-01; Tables: carts; API: API-POS-003; UI: UI-POS-01, UI-POS-05 |
| FR-055 | M | Resolve an IMEI or serial to its eligible SKU, condition and location | The system shall resolve an IMEI or serial to its eligible SKU, condition and location. Acceptance: AC-055 (Section 22). Trace: Rules: BR-POS-02; Tables: cart_lines; API: API-POS-010; UI: UI-POS-02, UI-POS-05 |
| FR-056 | M | Enforce integer base quantities for count-only accessories | The system shall enforce integer base quantities for count-only accessories. Acceptance: AC-056 (Section 22). Trace: Rules: BR-POS-02; Tables: cart_lines; API: API-POS-009; UI: UI-POS-02, UI-POS-05 |
| FR-057 | M | Commit paid sale, device ownership, inventory cost, warranty and receipt job atomically | The system shall commit paid sale, device ownership, inventory cost, warranty and receipt job atomically. Acceptance: AC-057 (Section 22). Trace: Tables: sales; API: API-POS-016; UI: UI-POS-03, UI-POS-05 |
| FR-058 | M | Protect a posted invoice from direct amount edits | The system shall protect a posted invoice from direct amount edits. Acceptance: AC-058 (Section 22). Trace: Tables: sales; API: API-POS-017; UI: UI-POS-03, UI-POS-05 |
| FR-059 | M | Freeze sold serial, accessory allocation, coverage and actual historical cost on each line | The system shall freeze sold serial, accessory allocation, coverage and actual historical cost on each line. Acceptance: AC-059 (Section 22). Trace: Rules: BR-POS-04; Tables: sale_lines; API: API-POS-021; UI: UI-POS-04 |
| FR-060 | M | Generate a receipt copy without issuing stock again | The system shall generate a receipt copy without issuing stock again. Acceptance: AC-060 (Section 22). Trace: Rules: BR-POS-04; Tables: sale_lines; API: API-POS-020; UI: UI-POS-04 |
| FR-061 | M | Historical cost and margin | The system shall retain component cost at posting and calculate gross profit on proceeds excluding sales tax. Acceptance: AC-061 (Section 22). Trace: Tables: sales, sale_lines; API: API-POS-016, API-POS-020; UI: UI-POS-03, UI-POS-05, UI-POS-04 |
| FR-062 | M | Recover an uncertain checkout | The system shall retrieve the committed sale by its original operation key and reject a changed payload under that key. Acceptance: AC-062 (Section 22). Trace: Tables: sales, movements, tenders; API: API-POS-016; UI: UI-POS-03, UI-POS-05 |

### 7.8 M08 Payments and credit balances

Capabilities — tenders, provider events, fx rates, store credits. Dependencies — IAM and outlet scope.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
| --- | --- | --- | --- |
| FR-063 | M | Allow split tender against the exact outstanding balance | The system shall allow split tender against the exact outstanding balance. Acceptance: AC-063 (Section 22). Trace: Rules: BR-PAY-01; Tables: tenders; API: API-PAY-005; UI: UI-PAY-01, UI-POS-05 |
| FR-064 | M | Show cash received, applied amount and change separately | The system shall show cash received, applied amount and change separately. Acceptance: AC-064 (Section 22). Trace: Rules: BR-PAY-01; Tables: tenders; API: API-PAY-006; UI: UI-PAY-01, UI-POS-05 |
| FR-065 | M | Verify merchant, amount, currency and event identity before applying remote funds | The system shall verify merchant, amount, currency and event identity before applying remote funds. Acceptance: AC-065 (Section 22). Trace: Rules: BR-PAY-02; Tables: provider_events; API: API-PAY-011; UI: UI-PAY-02 |
| FR-066 | M | Reconcile a capture received after stock reservation expiry | The system shall reconcile a capture received after stock reservation expiry. Acceptance: AC-066 (Section 22). Trace: Rules: BR-PAY-02; Tables: provider_events; API: API-PAY-010; UI: UI-PAY-02 |
| FR-067 | M | Snapshot conversion direction, date and rate per tender | The system shall snapshot conversion direction, date and rate per tender. Acceptance: AC-067 (Section 22). Trace: Tables: fx_rates; API: API-PAY-016; UI: UI-PAY-03 |
| FR-068 | M | Reject missing or nonpositive conversion rates | The system shall reject missing or nonpositive conversion rates. Acceptance: AC-068 (Section 22). Trace: Tables: fx_rates; API: API-PAY-014; UI: UI-PAY-03 |
| FR-069 | M | Issue a customer-bound credit only from an authorized business event | The system shall issue a customer-bound credit only from an authorized business event. Acceptance: AC-069 (Section 22). Trace: Rules: BR-PAY-04; Tables: store_credits; API: API-PAY-022; UI: UI-PAY-04 |
| FR-070 | M | Serialize competing credit redemptions | The system shall serialize competing credit redemptions. Acceptance: AC-070 (Section 22). Trace: Rules: BR-PAY-04; Tables: store_credits; API: API-PAY-023; UI: UI-PAY-04 |

### 7.9 M09 Customers and reservations

Capabilities — customers, consents, reservations, deposits. Dependencies — IAM and outlet scope.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
| --- | --- | --- | --- |
| FR-071 | M | Support identified and walk-in customers under the configured sale policy | The system shall support identified and walk-in customers under the configured sale policy. Acceptance: AC-071 (Section 22). Trace: Rules: BR-CRM-01; Tables: customers; API: API-CRM-004; UI: UI-CRM-01 |
| FR-072 | M | Review possible duplicates without merging solely on phone number | The system shall review possible duplicates without merging solely on phone number. Acceptance: AC-072 (Section 22). Trace: Rules: BR-CRM-01; Tables: customers; API: API-CRM-003; UI: UI-CRM-01 |
| FR-073 | M | Keep service updates separate from marketing choices | The system shall keep service updates separate from marketing choices. Acceptance: AC-073 (Section 22). Trace: Rules: BR-CRM-02; Tables: consents; API: API-CRM-010; UI: UI-CRM-02 |
| FR-074 | M | Recheck consent at send time | The system shall recheck consent at send time. Acceptance: AC-074 (Section 22). Trace: Rules: BR-CRM-02; Tables: consents; API: API-CRM-008; UI: UI-CRM-02 |
| FR-075 | M | Distinguish a preorder request from a reserved physical unit | The system shall distinguish a preorder request from a reserved physical unit. Acceptance: AC-075 (Section 22). Trace: Tables: reservations; API: API-CRM-016; UI: UI-CRM-03 |
| FR-076 | M | Block another sale once a specific device is committed | The system shall block another sale once a specific device is committed. Acceptance: AC-076 (Section 22). Trace: Tables: reservations; API: API-CRM-017; UI: UI-CRM-03 |
| FR-077 | M | Keep preorder funds as a customer liability until application or return | The system shall keep preorder funds as a customer liability until application or return. Acceptance: AC-077 (Section 22). Trace: Tables: deposits; API: API-CRM-023; UI: UI-CRM-04 |
| FR-078 | M | Prevent repeated application of the original deposit | The system shall prevent repeated application of the original deposit. Acceptance: AC-078 (Section 22). Trace: Tables: deposits; API: API-CRM-024; UI: UI-CRM-04 |

### 7.10 M10 Warranty and supplier claims

Capabilities — policies, entitlements, claims, supplier cases. Dependencies — IAM and outlet scope.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
| --- | --- | --- | --- |
| FR-079 | M | Version manufacturer and store coverage independently | The system shall version manufacturer and store coverage independently. Acceptance: AC-079 (Section 22). Trace: Rules: BR-WAR-01; Tables: policies; API: API-WAR-005; UI: UI-WAR-01 |
| FR-080 | M | Preserve terms in effect at the original sale | The system shall preserve terms in effect at the original sale. Acceptance: AC-080 (Section 22). Trace: Rules: BR-WAR-01; Tables: policies; API: API-WAR-006; UI: UI-WAR-01 |
| FR-081 | M | Bind warranty evidence to the actual sold unit and invoice | The system shall bind warranty evidence to the actual sold unit and invoice. Acceptance: AC-081 (Section 22). Trace: Rules: BR-WAR-02; Tables: entitlements; API: API-WAR-012; UI: UI-WAR-02, UI-WAR-05 |
| FR-082 | M | Apply the approved inclusive-start and exclusive-end check | The system shall apply the approved inclusive-start and exclusive-end check. Acceptance: AC-082 (Section 22). Trace: Rules: BR-WAR-02; Tables: entitlements; API: API-WAR-013; UI: UI-WAR-02, UI-WAR-05 |
| FR-083 | M | Record coverage review separately from automatic date eligibility | The system shall record coverage review separately from automatic date eligibility. Acceptance: AC-083 (Section 22). Trace: Tables: claims; API: API-WAR-019; UI: UI-WAR-03, UI-WAR-05 |
| FR-084 | M | Retain the rejection reason and customer disposition | The system shall retain the rejection reason and customer disposition. Acceptance: AC-084 (Section 22). Trace: Tables: claims; API: API-WAR-020; UI: UI-WAR-03, UI-WAR-05 |
| FR-085 | M | Track supplier return authorization, custody and outcome by device | The system shall track supplier return authorization, custody and outcome by device. Acceptance: AC-085 (Section 22). Trace: Tables: supplier_cases; API: API-WAR-027; UI: UI-WAR-04, UI-WAR-05 |
| FR-086 | M | Link a manufacturer replacement without rewriting the original sale | The system shall link a manufacturer replacement without rewriting the original sale. Acceptance: AC-086 (Section 22). Trace: Tables: supplier_cases; API: API-WAR-028; UI: UI-WAR-04, UI-WAR-05 |
| FR-087 | M | Replacement coverage decision | The system shall retain prior coverage and record the issuer's confirmed remaining-term or new-term decision for a replacement. Acceptance: AC-087 (Section 22). Trace: Tables: entitlements, supplier_cases; API: API-WAR-013, API-WAR-029; UI: UI-WAR-02, UI-WAR-05, UI-WAR-04 |
| FR-088 | M | Service lookup visibility | The system shall mask alternate hardware identifiers in service search results until an authorized staff member opens the scoped case. Acceptance: AC-088 (Section 22). Trace: Tables: claims, identifiers, audit_events; API: API-WAR-017, API-DEV-006; UI: UI-WAR-03, UI-WAR-05, UI-DEV-02, UI-DEV-05 |

### 7.11 M11 Returns and exchanges

Capabilities — returns, inspections, refunds, exchanges. Dependencies — IAM and outlet scope.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
| --- | --- | --- | --- |
| FR-089 | M | Check returned device identity against the sold line and entitlement | The system shall check returned device identity against the sold line and entitlement. Acceptance: AC-089 (Section 22). Trace: Rules: BR-RET-01; Tables: returns; API: API-RET-005; UI: UI-RET-01 |
| FR-090 | M | Limit quantity accessory returns to the unreturned balance | The system shall limit quantity accessory returns to the unreturned balance. Acceptance: AC-090 (Section 22). Trace: Rules: BR-RET-01; Tables: returns; API: API-RET-006; UI: UI-RET-01 |
| FR-091 | M | Quarantine returned products pending inspection and disposition | The system shall quarantine returned products pending inspection and disposition. Acceptance: AC-091 (Section 22). Trace: Rules: BR-RET-02; Tables: inspections; API: API-RET-012; UI: UI-RET-02 |
| FR-092 | M | Record missing bundled accessories before authorizing resale | The system shall record missing bundled accessories before authorizing resale. Acceptance: AC-092 (Section 22). Trace: Rules: BR-RET-02; Tables: inspections; API: API-RET-013; UI: UI-RET-02 |
| FR-093 | M | Cap a component refund at the approved original allocation less prior credits | The system shall cap a component refund at the approved original allocation less prior credits. Acceptance: AC-093 (Section 22). Trace: Rules: BR-RET-03; Tables: refunds; API: API-RET-019; UI: UI-RET-03 |
| FR-094 | M | Recover uncertain refunds by original provider reference | The system shall recover uncertain refunds by original provider reference. Acceptance: AC-094 (Section 22). Trace: Rules: BR-RET-03; Tables: refunds; API: API-RET-020; UI: UI-RET-03 |
| FR-095 | M | Secure the replacement unit before releasing a customer entitlement | The system shall secure the replacement unit before releasing a customer entitlement. Acceptance: AC-095 (Section 22). Trace: Tables: exchanges; API: API-RET-026; UI: UI-RET-04 |
| FR-096 | M | Settle an approved price difference and link both device histories | The system shall settle an approved price difference and link both device histories. Acceptance: AC-096 (Section 22). Trace: Tables: exchanges; API: API-RET-027; UI: UI-RET-04 |

### 7.12 M12 Trade-ins and used merchandise

Capabilities — intakes, appraisals, trade offers, acquisitions. Dependencies — IAM and outlet scope.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
| --- | --- | --- | --- |
| FR-097 | M | Record temporary custody and customer authorization before appraisal | The system shall record temporary custody and customer authorization before appraisal. Acceptance: AC-097 (Section 22). Trace: Rules: BR-TRD-01; Tables: intakes; API: API-TRD-005; UI: UI-TRD-01, UI-TRD-05 |
| FR-098 | M | Retain evidence of customer collection after a declined offer | The system shall retain evidence of customer collection after a declined offer. Acceptance: AC-098 (Section 22). Trace: Rules: BR-TRD-01; Tables: intakes; API: API-TRD-006; UI: UI-TRD-01, UI-TRD-05 |
| FR-099 | M | Require recorded condition and ownership-review outcomes before an offer | The system shall require recorded condition and ownership-review outcomes before an offer. Acceptance: AC-099 (Section 22). Trace: Rules: BR-TRD-02; Tables: appraisals; API: API-TRD-011; UI: UI-TRD-02, UI-TRD-05 |
| FR-100 | M | Keep personal content outside the condition checklist | The system shall keep personal content outside the condition checklist. Acceptance: AC-100 (Section 22). Trace: Rules: BR-TRD-02; Tables: appraisals; API: API-TRD-010; UI: UI-TRD-02, UI-TRD-05 |
| FR-101 | M | Require customer acceptance of the exact offer and its validity period | The system shall require customer acceptance of the exact offer and its validity period. Acceptance: AC-101 (Section 22). Trace: Tables: trade_offers; API: API-TRD-017; UI: UI-TRD-03, UI-TRD-05 |
| FR-102 | M | Prevent payment or inventory acquisition after decline | The system shall prevent payment or inventory acquisition after decline. Acceptance: AC-102 (Section 22). Trace: Tables: trade_offers; API: API-TRD-018; UI: UI-TRD-03, UI-TRD-05 |
| FR-103 | M | Acquire the accepted used unit once with its own carrying cost | The system shall acquire the accepted used unit once with its own carrying cost. Acceptance: AC-103 (Section 22). Trace: Rules: BR-TRD-04; Tables: acquisitions; API: API-TRD-024; UI: UI-TRD-04, UI-TRD-05 |
| FR-104 | M | Gate resale on completed custody, data-clearance evidence and condition approval | The system shall gate resale on completed custody, data-clearance evidence and condition approval. Acceptance: AC-104 (Section 22). Trace: Rules: BR-TRD-04; Tables: acquisitions; API: API-TRD-025; UI: UI-TRD-04, UI-TRD-05 |

### 7.13 M13 Repair desk and parts

Capabilities — jobs, estimates, part issues, job events. Dependencies — IAM and outlet scope.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
| --- | --- | --- | --- |
| FR-105 | M | Issue a repair acknowledgment naming the correct device and accessories | The system shall issue a repair acknowledgment naming the correct device and accessories. Acceptance: AC-105 (Section 22). Trace: Rules: BR-REP-01; Tables: jobs; API: API-REP-005; UI: UI-REP-01, UI-REP-05 |
| FR-106 | M | Verify collection authority and approved settlement before handover | The system shall verify collection authority and approved settlement before handover. Acceptance: AC-106 (Section 22). Trace: Rules: BR-REP-01; Tables: jobs; API: API-REP-006; UI: UI-REP-01, UI-REP-05 |
| FR-107 | M | Preserve customer acceptance against a particular estimate revision | The system shall preserve customer acceptance against a particular estimate revision. Acceptance: AC-107 (Section 22). Trace: Rules: BR-REP-02; Tables: estimates; API: API-REP-012; UI: UI-REP-02, UI-REP-05 |
| FR-108 | M | Separate parts and labor in the customer estimate | The system shall separate parts and labor in the customer estimate. Acceptance: AC-108 (Section 22). Trace: Rules: BR-REP-02; Tables: estimates; API: API-REP-013; UI: UI-REP-02, UI-REP-05 |
| FR-109 | M | Issue components from available shop stock to an authorized service job | The system shall issue components from available shop stock to an authorized service job. Acceptance: AC-109 (Section 22). Trace: Rules: BR-REP-03; Tables: part_issues; API: API-REP-018; UI: UI-REP-03 |
| FR-110 | M | Return unused parts through a linked stock event | The system shall return unused parts through a linked stock event. Acceptance: AC-110 (Section 22). Trace: Rules: BR-REP-03; Tables: part_issues; API: API-REP-019; UI: UI-REP-03 |
| FR-111 | M | Track each intake, technician assignment, quality review and release | The system shall track each intake, technician assignment, quality review and release. Acceptance: AC-111 (Section 22). Trace: Tables: job_events; API: API-REP-022; UI: UI-REP-04, UI-REP-05 |
| FR-112 | M | Prevent duplicate delivery and duplicate charging | The system shall prevent duplicate delivery and duplicate charging. Acceptance: AC-112 (Section 22). Trace: Tables: job_events; API: API-REP-021; UI: UI-REP-04, UI-REP-05 |

### 7.14 M14 Stocktake and loss review

Capabilities — counts, observations, discrepancies, adjustments. Dependencies — IAM and outlet scope.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
| --- | --- | --- | --- |
| FR-113 | M | Freeze a selected location or reconcile movements to an explicit cutoff | The system shall freeze a selected location or reconcile movements to an explicit cutoff. Acceptance: AC-113 (Section 22). Trace: Rules: BR-CNT-01; Tables: counts; API: API-CNT-005; UI: UI-CNT-01 |
| FR-114 | M | Keep expected quantities hidden during the first pass | The system shall keep expected quantities hidden during the first pass. Acceptance: AC-114 (Section 22). Trace: Rules: BR-CNT-01; Tables: counts; API: API-CNT-006; UI: UI-CNT-01 |
| FR-115 | M | Count a device once per pass regardless of identifier used | The system shall count a device once per pass regardless of identifier used. Acceptance: AC-115 (Section 22). Trace: Rules: BR-CNT-02; Tables: observations; API: API-CNT-011; UI: UI-CNT-02 |
| FR-116 | M | Record quantity accessories independently of identified units | The system shall record quantity accessories independently of identified units. Acceptance: AC-116 (Section 22). Trace: Rules: BR-CNT-02; Tables: observations; API: API-CNT-010; UI: UI-CNT-02 |
| FR-117 | M | Distinguish wrong location, missing stock, unidentified units and quantity differences | The system shall distinguish wrong location, missing stock, unidentified units and quantity differences. Acceptance: AC-117 (Section 22). Trace: Tables: discrepancies; API: API-CNT-017; UI: UI-CNT-03 |
| FR-118 | M | Preserve unresolved ownership questions outside saleable stock | The system shall preserve unresolved ownership questions outside saleable stock. Acceptance: AC-118 (Section 22). Trace: Tables: discrepancies; API: API-CNT-015; UI: UI-CNT-03 |
| FR-119 | M | Require independent approval for inventory loss and corrections | The system shall require independent approval for inventory loss and corrections. Acceptance: AC-119 (Section 22). Trace: Tables: adjustments; API: API-CNT-023; UI: UI-CNT-04 |
| FR-120 | M | Issue a single compensating movement after authorization | The system shall issue a single compensating movement after authorization. Acceptance: AC-120 (Section 22). Trace: Tables: adjustments; API: API-CNT-024; UI: UI-CNT-04 |

### 7.15 M15 Daily finance and accounting

Capabilities — shifts, cash entries, closings, journals. Dependencies — IAM and outlet scope.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
| --- | --- | --- | --- |
| FR-121 | M | Enforce one open drawer per register and currency | The system shall enforce one open drawer per register and currency. Acceptance: AC-121 (Section 22). Trace: Rules: BR-FIN-01; Tables: shifts; API: API-FIN-004; UI: UI-FIN-01, UI-FIN-05 |
| FR-122 | M | Maintain separate currency totals for a dual-currency till | The system shall maintain separate currency totals for a dual-currency till. Acceptance: AC-122 (Section 22). Trace: Rules: BR-FIN-01; Tables: shifts; API: API-FIN-003; UI: UI-FIN-01, UI-FIN-05 |
| FR-123 | M | Post cash receipts and authorized payouts as signed entries | The system shall post cash receipts and authorized payouts as signed entries. Acceptance: AC-123 (Section 22). Trace: Rules: BR-FIN-02; Tables: cash_entries; API: API-FIN-009; UI: UI-FIN-02, UI-FIN-05 |
| FR-124 | M | Exclude QR clearing from the cash count | The system shall exclude QR clearing from the cash count. Acceptance: AC-124 (Section 22). Trace: Rules: BR-FIN-02; Tables: cash_entries; API: API-FIN-008; UI: UI-FIN-02, UI-FIN-05 |
| FR-125 | M | Calculate variance as counted cash less expected cash | The system shall calculate variance as counted cash less expected cash. Acceptance: AC-125 (Section 22). Trace: Rules: BR-FIN-03; Tables: closings; API: API-FIN-014; UI: UI-FIN-03, UI-FIN-05 |
| FR-126 | M | Require supervisor disposition for an unexplained difference | The system shall require supervisor disposition for an unexplained difference. Acceptance: AC-126 (Section 22). Trace: Rules: BR-FIN-03; Tables: closings; API: API-FIN-012; UI: UI-FIN-03, UI-FIN-05 |
| FR-127 | M | Export balanced sale and cost entries per event and currency | The system shall export balanced sale and cost entries per event and currency. Acceptance: AC-127 (Section 22). Trace: Tables: journals; API: API-FIN-018; UI: UI-FIN-04 |
| FR-128 | M | Preserve stable source references across exports | The system shall preserve stable source references across exports. Acceptance: AC-128 (Section 22). Trace: Tables: journals; API: API-FIN-017; UI: UI-FIN-04 |

### 7.16 M16 Reporting and governance

Capabilities — report runs, audit events, imports, documents. Dependencies — IAM and outlet scope.

| Req ID | Prio | Requirement Title | Detailed Functional Specification |
| --- | --- | --- | --- |
| FR-129 | M | Restrict reports to authorized outlets and field permissions | The system shall restrict reports to authorized outlets and field permissions. Acceptance: AC-129 (Section 22). Trace: Rules: BR-RPT-01; Tables: report_runs; API: API-RPT-003; UI: UI-RPT-01 |
| FR-130 | M | Retain the cutoff and filter snapshot for each run | The system shall retain the cutoff and filter snapshot for each run. Acceptance: AC-130 (Section 22). Trace: Rules: BR-RPT-01; Tables: report_runs; API: API-RPT-002; UI: UI-RPT-01 |
| FR-131 | M | Record identity corrections, cost changes, approvals and warranty decisions | The system shall record identity corrections, cost changes, approvals and warranty decisions. Acceptance: AC-131 (Section 22). Trace: Rules: BR-RPT-02; Tables: audit_events; API: API-RPT-007; UI: UI-RPT-02 |
| FR-132 | M | Mask customer details and full hardware identifiers outside authorized detail views | The system shall mask customer details and full hardware identifiers outside authorized detail views. Acceptance: AC-132 (Section 22). Trace: Rules: BR-RPT-02; Tables: audit_events; API: API-RPT-006; UI: UI-RPT-02 |
| FR-133 | M | Validate phone identities, serials and accessory counts before legacy import | The system shall validate phone identities, serials and accessory counts before legacy import. Acceptance: AC-133 (Section 22). Trace: Tables: imports; API: API-RPT-012; UI: UI-RPT-03 |
| FR-134 | M | Replay an accepted batch using stable source keys | The system shall replay an accepted batch using stable source keys. Acceptance: AC-134 (Section 22). Trace: Tables: imports; API: API-RPT-013; UI: UI-RPT-03 |
| FR-135 | M | Produce authorized receipts, warranty slips and repair acknowledgments from snapshots | The system shall produce authorized receipts, warranty slips and repair acknowledgments from snapshots. Acceptance: AC-135 (Section 22). Trace: Tables: documents; API: API-RPT-018; UI: UI-RPT-04 |
| FR-136 | M | Recheck permissions before private evidence downloads | The system shall recheck permissions before private evidence downloads. Acceptance: AC-136 (Section 22). Trace: Tables: documents; API: API-RPT-017; UI: UI-RPT-04 |

# 8. Business Rules

Apply these controls to every branch, including imported transactions. The examples use synthetic prices and fixture policies.

### 8.1 Business Rule Register

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
| --- | --- | --- | --- |
| BR-IAM-01 | Outlets | Assign each retail outlet a distinct code within its merchant. Two merchants may use PP01 while one merchant cannot register PP01 twice. | Preserve source store details on historical invoices. Renaming a branch does not alter an issued invoice. |
| BR-IAM-02 | Terminals | Bind a register to its authorized store and drawer profile. A terminal paired at PP01 cannot open an SR01 drawer. | Revoke posting access on a retired register. A revoked terminal cannot submit the next payment. |
| BR-CAT-01 | Models | Maintain one model identity with its manufacturer and product family. Two color variants of P10 share the same model record. | Retain invoice descriptions after catalogue retirement. Retiring P10 keeps the former description on the original receipt. |
| BR-CAT-02 | Skus | Configure tracking as IMEI, manufacturer serial or quantity by SKU. A serialized laptop needs a serial while a cable can sell by count. | Keep regional and storage variants distinct. 128 GB and 256 GB versions have independent quantities and retail prices. |
| BR-DEV-01 | Devices | Assign one immutable internal identity per physical device. A dual-SIM phone with two IMEIs contributes exactly one stock unit. | Separate customer property, consigned units and merchant inventory. A repair customer's handset cannot be listed as retail stock. |
| BR-DEV-02 | Identifiers | Capture identifier values as text and validate their type-specific format. A numeric IMEI fixture with a leading zero retains all 15 digits. | Prevent one active hardware identifier from representing multiple device records. A second device attempting to claim the same normalized IMEI is blocked for review. |
| BR-PUR-01 | Suppliers | Allow purchasing only from approved suppliers. A suspended distributor cannot receive a new order. | Preserve historic purchase and supplier warranty references. Changing a supplier name leaves the original receiving document unchanged. |
| BR-PUR-02 | Purchase orders | Approve quantity, SKU and cost before a standard receipt. An unapproved PO cannot post a delivery. | Track the remaining quantity on a partial shipment. Receiving seven of ten phones leaves three outstanding. |
| BR-PUR-04 | Receipt lines | Reconcile unique device count with accepted serialized quantity. Three IMEI values across two dual-capable phones cannot count as three devices. | Allocate landed cost using the selected purchase basis. USD 600 for two equal-cost phones plus USD 20 freight yields USD 310 per unit. |
| BR-INV-01 | Locations | Separate display stock, back room, demo units, returns and workshop custody. A demo cabinet item remains physically present but excluded from normal selling. | Block location retirement while units or quantities remain. One cable remaining prevents closure of its bin. |
| BR-INV-02 | Balances | Reserve specific devices and finite accessory quantities atomically. Two tills reserving the same phone produce one successful claim. | Protect a newer reservation from stale release requests. Expiry of an earlier hold cannot release a phone now claimed by another cart. |

8.1 Business Rule Register

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
| --- | --- | --- | --- |
| BR-PRC-01 | Prices | Resolve the active price by variant, channel, currency and store. At PP01 the 128 GB fixture phone sells for USD 400 regardless of its 256 GB sibling's price. | Keep prior sale prices unchanged after a catalogue update. Increasing tomorrow's price to USD 420 leaves today's USD 400 line intact. |
| BR-PRC-02 | Bundles | Validate component availability before reserving a complete bundle. A missing required case prevents a complete phone-and-case bundle from being posted. | Preserve each component's allocated value for later returns. A USD 420 basket reduced by USD 21 allocates USD 380 to the phone and USD 19 to the case. |
| BR-POS-01 | Carts | Hold a mixed basket with named devices and quantity accessories. One handset and two cables claim one exact unit and two available cable units. | Refresh expired or changed claims before taking payment. An expired phone reservation requires a fresh availability check. |
| BR-POS-02 | Cart lines | Resolve an IMEI or serial to its eligible SKU, condition and location. Scanning the second IMEI of the same phone leaves one handset in the basket. | Enforce integer base quantities for count-only accessories. An attempted sale of 1.5 cases fails before tender. |
| BR-POS-04 | Sale lines | Freeze sold serial, accessory allocation, coverage and actual historical cost on each line. A USD 380 phone line retains its USD 310 cost after a supplier price increase. | Generate a receipt copy without issuing stock again. Three reprints preserve the original number and one device sale. |
| BR-PAY-01 | Tenders | Allow split tender against the exact outstanding balance. USD 99 cash plus USD 300 verified QR settles USD 399. | Show cash received, applied amount and change separately. USD 400 cash against USD 399 yields USD 1 change. |
| BR-PAY-02 | Provider events | Verify merchant, amount, currency and event identity before applying remote funds. A USD 299 callback cannot complete a USD 300 intent. | Reconcile a capture received after stock reservation expiry. The provider amount remains traceable without issuing a device now owned by another sale. |
| BR-PAY-04 | Store credits | Issue a customer-bound credit only from an authorized business event. An approved USD 100 trade credit lowers USD 399 due to USD 299. | Serialize competing credit redemptions. Two USD 80 attempts against USD 100 cannot both succeed. |
| BR-CRM-01 | Customers | Support identified and walk-in customers under the configured sale policy. A cable cash sale is permitted without a named account. | Review possible duplicates without merging solely on phone number. Two family members sharing a phone retain distinct histories. |
| BR-CRM-02 | Consents | Keep service updates separate from marketing choices. Withdrawing promotions leaves an independently requested repair update eligible. | Recheck consent at send time. A queued advertisement is suppressed after withdrawal. |
| BR-WAR-01 | Policies | Version manufacturer and store coverage independently. A twelve-month supplier policy can coexist with a distinct store policy. | Preserve terms in effect at the original sale. Editing coverage for new stock leaves prior entitlements unchanged. |
| BR-WAR-02 | Entitlements | Bind warranty evidence to the actual sold unit and invoice. Either linked IMEI retrieves the same handset entitlement after staff authorization. | Apply the approved inclusive-start and exclusive-end check. An entitlement ending before 2027-12-12 is eligible on 2027-12-11 and expired on 2027-12-12. |

8.1 Business Rule Register

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
| --- | --- | --- | --- |
| BR-RET-01 | Returns | Check returned device identity against the sold line and entitlement. A different phone of the same model cannot satisfy the return. | Limit quantity accessory returns to the unreturned balance. Two previously returned cables against a three-unit line leave one eligible. |
| BR-RET-02 | Inspections | Quarantine returned products pending inspection and disposition. An accepted phone return cannot immediately appear as factory-new stock. | Record missing bundled accessories before authorizing resale. A missing charger remains visible in the accepted open-box checklist. |
| BR-RET-03 | Refunds | Cap a component refund at the approved original allocation less prior credits. A case allocated USD 19 cannot automatically refund its USD 20 shelf price. | Recover uncertain refunds by original provider reference. A provider timeout followed by success posts one refund only. |
| BR-TRD-01 | Intakes | Record temporary custody and customer authorization before appraisal. An intake acknowledgment produces zero merchant-owned stock. | Retain evidence of customer collection after a declined offer. A declined unit leaves custody with one recorded release. |
| BR-TRD-02 | Appraisals | Require recorded condition and ownership-review outcomes before an offer. An incomplete checklist cannot produce an approved acquisition. | Keep personal content outside the condition checklist. The approved fixture includes condition and accessories without private files or account credentials. |
| BR-TRD-04 | Acquisitions | Acquire the accepted used unit once with its own carrying cost. A USD 100 trade accepted twice by retry yields one USD 100 stock event and one settlement. | Gate resale on completed custody, data-clearance evidence and condition approval. An acquired unit lacking required clearance remains unavailable to the POS. |
| BR-REP-01 | Jobs | Issue a repair acknowledgment naming the correct device and accessories. The intake record identifies one device, one charger and its documented condition. | Verify collection authority and approved settlement before handover. An unsigned release with an outstanding charge remains pending. |
| BR-REP-02 | Estimates | Preserve customer acceptance against a particular estimate revision. Acceptance of revision 1 cannot authorize additional work in revision 2. | Separate parts and labor in the customer estimate. USD 30 parts plus USD 15 labor yields USD 45 total before tax. |
| BR-REP-03 | Part issues | Issue components from available shop stock to an authorized service job. Issuing one part against quantity five leaves four available. | Return unused parts through a linked stock event. One accepted unused part restores the balance to five without deleting its issue. |
| BR-CNT-01 | Counts | Freeze a selected location or reconcile movements to an explicit cutoff. A transfer after cutoff is not mistaken for a missing device at cutoff. | Keep expected quantities hidden during the first pass. A blind count screen omits book values and expected quantities. |
| BR-CNT-02 | Observations | Count a device once per pass regardless of identifier used. Scanning both IMEIs of the same unit produces one observation and one duplicate warning. | Record quantity accessories independently of identified units. A count of 30 cables does not add 30 serialized device records. |
| BR-FIN-01 | Shifts | Enforce one open drawer per register and currency. Two simultaneous requests to open the same USD drawer create one shift. | Maintain separate currency totals for a dual-currency till. KHR receipts never inflate physical USD counts. |

8.1 Business Rule Register

| Rule ID | Rule Name | Mandatory Specification | Exceptions and Governance |
| --- | --- | --- | --- |
| BR-FIN-02 | Cash entries | Post cash receipts and authorized payouts as signed entries. A USD 99 cash portion adds exactly USD 99 to expected drawer cash. | Exclude QR clearing from the cash count. The USD 300 electronic portion has zero effect on physical cash. |
| BR-FIN-03 | Closings | Calculate variance as counted cash less expected cash. USD 50 float plus USD 99 cash less USD 10 payout gives USD 139 expected and USD 138 counted gives minus USD 1. | Require supervisor disposition for an unexplained difference. An unresolved shortage stays pending review. |
| BR-RPT-01 | Report runs | Restrict reports to authorized outlets and field permissions. A cashier cannot export supplier costs or chain-wide gross margins. | Retain the cutoff and filter snapshot for each run. A later refund leaves the earlier report reproducible. |
| BR-RPT-02 | Audit events | Record identity corrections, cost changes, approvals and warranty decisions. A stock identity correction retains the original reference and independent approver. | Mask customer details and full hardware identifiers outside authorized detail views. A general management log exposes only the last four identifier digits. |

### 8.2 Worked retail examples

Allocate a USD 21 discount across eligible USD 400 and USD 20 components using their price proportions. The phone receives USD 20 of discount and the case USD 1. The resulting USD 380 and USD 19 amounts become the posted bases for eligible line refunds. Assign any minor-unit residual to the final eligible line in stable order. Refund limits include already paid and still pending credits.

A dual-identifier handset contributes one physical device and one specific acquisition cost. A pack of five cables contributes five count units. For ten cables at USD 2 followed by ten at USD 3, divide USD 50 by 20 units for USD 2.50 average. Retain issue cost when later receipts arrive. Merchant-owned available quantities exclude reservations, workshop property and unreleased trade-ins.

# 9. Non-Functional Requirements

Non-functional requirements are measurable. Targets marked "Proposed" are ICT BMC proposals pending stakeholder confirmation (Appendix M). The reference workload for performance targets is defined in NFR rows "Concurrent users" and "Large dataset handling". Security requirements are specified separately in Section 19.

### 9.1 Quality Attribute Requirements

| NFR ID | Category | Attribute | Measurable Requirement Specification |
| --- | --- | --- | --- |
| NFR-01 | Performance | Concurrent users | Proposed pilot load is 40 tills, 15 service users and ten reporting users across five stores for 30 minutes. Server errors remain below 1%. |
| NFR-02 | Performance | Large dataset handling | On 200,000 devices, 500,000 invoices and 3 million movement events, exact scoped identifier search completes within 1 second at p95. |
| NFR-03 | Performance | Basket scan | Resolve a valid unit to its price, store and sale state within 800 ms at p95 under reference load. |
| NFR-04 | Performance | Cash posting | Commit ten mixed items within 2 seconds at p95 excluding local printer delays. |
| NFR-05 | Performance | Warranty retrieval | Retrieve the linked sale and entitlement summary within 2 seconds at p95 for 100 sampled lookups. |
| NFR-06 | Performance | Count uploads | Validate a batch of 5,000 count observations within 60 seconds in the pilot environment. |
| NFR-07 | Performance | Inventory report | A 50,000-row private report acknowledges within 2 seconds and completes within five minutes under reference load. |
| NFR-08 | Availability | Store trading | Proposed monthly availability for sale and lookup endpoints is 99.5% during agreed operating hours. |
| NFR-09 | Availability | Printer outage | A 30-minute output outage preserves all committed receipts for later retrieval. |
| NFR-10 | Reliability | Double sale | For 100 attempts at one unit through multiple identifiers, at most one active claim commits. |
| NFR-11 | Reliability | Bundle rollback | Twenty interrupted mixed-basket postings leave no unowned partial allocations. |
| NFR-12 | Reliability | Provider replay | One hundred repeated success notifications produce a single settled tender against the intended sale. |
| NFR-13 | Reliability | Unknown capture | Every simulated uncertain capture retains the original reference and a visible reconciliation state. |
| NFR-14 | Reliability | Repair handover | Five simultaneous completion requests produce one release record for an eligible job. |
| NFR-15 | Reliability | Transfer recovery | A failed destination acknowledgment leaves each unresolved unit in transit or dispute with a sending reference. |

9.1 Quality Attribute Requirements

| NFR ID | Category | Attribute | Measurable Requirement Specification |
| --- | --- | --- | --- |
| NFR-16 | Scalability | Holiday peaks | At double the baseline scan load and scaled API capacity, p95 exact lookup remains below 2 seconds. |
| NFR-17 | Maintainability | Compatibility | Every release reruns dual-identifier, serial-only and quantity-only sale and return cases. |
| NFR-18 | Maintainability | Migration | Demonstrate one forward upgrade and a rollback rehearsal against representative historical records per release. |
| NFR-19 | Usability | Counter efficiency | Four of five trained staff complete a phone and case cash sale within 90 seconds. |
| NFR-20 | Usability | After-sales lookup | Four of five service agents locate a unit and its current warranty evidence within 45 seconds using an authorized identifier. |
| NFR-21 | Usability | Repair intake | Complete a two-accessory repair receipt in under three minutes for four of five trained intake staff. |
| NFR-22 | Accessibility | Keyboard | Complete sale lookup, quantity edit, payment and receipt retrieval with a keyboard. |
| NFR-23 | Accessibility | Device states | Available, reserved, returned, demo and customer-owned records have distinct text labels in every stock search. |
| NFR-24 | Accessibility | Zoom | At 200% browser zoom the payment summary and all decision controls remain reachable. |
| NFR-25 | Compatibility | Barcode devices | Fifty scans on each approved reader preserve leading zeros and produce no unintended double additions. |
| NFR-26 | Compatibility | Print profiles | Verify serial references and totals in ten bilingual thermal receipts and ten A4 warranty slips without clipping. |
| NFR-27 | Localization | Khmer | A native reviewer checks 20 product and customer names and at least five service-document fixtures. |
| NFR-28 | Localization | Date handling | Store UTC event times and reproduce the approved local warranty boundary for all month-end and leap-day fixtures. |
| NFR-29 | Localization | Currency | Reproduce tender currency, applied value, rate and change in all approved dual-currency examples. |
| NFR-30 | Data | Unit uniqueness | Every active normalized identifier in the test import resolves to exactly one tenant-owned device. |
| NFR-31 | Data | Stock position | For 100 sampled physical units, current custody matches the last effective posted movement. |
| NFR-32 | Data | Cost preservation | A later supplier price change alters none of the 50 sampled historical sale margins. |
| NFR-33 | Data | Opening import | Replaying 5,000 stable source keys produces zero duplicate devices or quantity movements. |

9.1 Quality Attribute Requirements

| NFR ID | Category | Attribute | Measurable Requirement Specification |
| --- | --- | --- | --- |
| NFR-34 | Privacy | Display masking | All general inventory and management list views hide full device identifiers by default. |
| NFR-35 | Privacy | Repair content | No repair or trade intake fixture requires a device password or private customer file. |
| NFR-36 | Auditability | Returns | Trace each of 30 sampled credits to the item allocation, supervisor decision and original settlement. |
| NFR-37 | Auditability | Replacement chains | Resolve ten multi-event supplier replacements to the original unit, successor and service disposition. |
| NFR-38 | Operability | Exception age | Alert the store lead within five minutes after the approved overdue transfer or unresolved payment threshold. |
| NFR-39 | Operability | Daily drift | Run a daily custody comparison and report each duplicate active position with its affected references. |
| NFR-40 | Operability | Pending service | Show all open jobs overdue at the local cutoff in an assigned service queue. |
| NFR-41 | Backup | Recovery point | Proposed database recovery point is within 15 minutes of the rehearsal outage. |
| NFR-42 | Backup | Recovery time | Recover an isolated pilot merchant including its warranty and repair documents within four hours. |
| NFR-43 | Deployment | Pilot gate | Pass one receipt, dual-SIM sale, provider retry, device return, service collection and cash close on each pilot configuration. |
| NFR-44 | Portability | On-premises | Install the approved image set on a clean supported host and complete a cross-store stock transfer test. |
| NFR-45 | Supportability | Incident lookup | Locate a disputed sale, its device and all associated tender outcomes within five minutes from an invoice number. |

### 9.2 Localization and device labels

| ID | Requirement |
| --- | --- |
| LOC-01 | Support English and Khmer product names, receipts, return forms, repair tickets and warranty slips. Preserve original spelling. |
| LOC-02 | Record event instants in UTC and apply Asia/Phnom_Penh by default for outlet dates and coverage boundaries. |
| LOC-03 | Keep USD and KHR tender amounts separate and retain exact rate, direction, date and applied amount. |
| LOC-04 | Keep hardware references as text to preserve leading zeroes and vendor-defined punctuation. |
| LOC-05 | Configure tax and rounding per outlet and effective date. All base fixtures use zero tax; 10% is a separate example. |

# 10. Database Design

### 10.1 Ownership and key design

Each store record carries tenant ownership and outlet context. Enforce same-tenant foreign keys on all business references. Standard columns include UUID, timestamps and actor. Mutable documents use a version and a document number. Preserve transaction snapshots and append corrections to posted events. Use exact decimal money and cost fields.

Model SKU, device and identifiers separately. A serialized balance has one device ID and a quantity of zero or one at a specific location. A count-only balance has no device ID and an integer base-unit quantity. The SKU tracking mode determines which representation is valid. A historical device can re-enter the merchant's custody through an accepted return or trade-in using its existing device identity.

### 10.2 Normalized PostgreSQL Table Specifications

The data dictionary defines 64 tables. Each table lists its standard columns followed by table-specific columns; audit and versioning columns follow the kind definitions in Section 10.1. Store original transaction evidence and use tenant-scoped foreign keys. Current balances can be rebuilt from posted movements.

#### 10.2.1 outlets

Outlets for stores and access control. Module: M01 Stores and access control. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| code | TEXT | - | N | - | Code. |
| display_name | TEXT | - | N | - | Display name. |
| zone | TEXT | - | N | - | Zone. |
| base_currency | TEXT | - | N | - | Base currency. |

#### 10.2.2 terminals

Terminals for stores and access control. Module: M01 Stores and access control. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| outlet_id | UUID | FK→outlets; IDX | N | - | Reference to outlets in this merchant. |
| register_no | TEXT | IDX | N | - | Register no. |
| printer_profile | TEXT | - | N | - | Printer profile. |
| active | BOOLEAN | - | N | - | Active. |

#### 10.2.3 users

Users for stores and access control. Module: M01 Stores and access control. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| login_name | TEXT | - | N | - | Login name. |
| active | BOOLEAN | - | N | - | Active. |
| mfa_enabled | BOOLEAN | - | N | - | Mfa enabled. |

#### 10.2.4 grants

Grants for stores and access control. Module: M01 Stores and access control. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| user_id | UUID | FK→users; IDX | N | - | Reference to users in this merchant. |
| outlet_id | UUID | FK→outlets; IDX | N | - | Reference to outlets in this merchant. |
| role_code | TEXT | IDX | N | - | Role code. |
| expires_at | TIMESTAMPTZ | IDX | Y | - | Expires at. UTC instant. |

#### 10.2.5 models

Models for products and compatibility. Module: M02 Products and compatibility. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| brand | TEXT | - | N | - | Brand. |
| model_code | TEXT | IDX | N | - | Model code. |
| category | TEXT | - | N | - | Category. |
| name_en | TEXT | - | N | - | Name en. |
| name_km | TEXT | - | N | - | Name km. |

#### 10.2.6 skus

Skus for products and compatibility. Module: M02 Products and compatibility. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| model_id | UUID | FK→models; IDX | N | - | Reference to models in this merchant. |
| sku | TEXT | - | N | - | Sku. |
| storage_size | TEXT | - | Y | - | Storage size. |
| colour | TEXT | - | Y | - | Colour. |
| region | TEXT | - | Y | - | Region. |
| tracking_mode | TEXT | - | N | - | Tracking mode. |

#### 10.2.7 barcodes

Barcodes for products and compatibility. Module: M02 Products and compatibility. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| sku_id | UUID | FK→skus; IDX | N | - | Reference to skus in this merchant. |
| barcode | TEXT | - | N | - | Barcode. |
| package_units | INTEGER | - | N | - | Package units. |

#### 10.2.8 compatibility

Compatibility for products and compatibility. Module: M02 Products and compatibility. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| accessory_id | UUID | FK→skus; IDX | N | - | Reference to skus in this merchant. |
| model_id | UUID | FK→models; IDX | N | - | Reference to models in this merchant. |
| fit_code | TEXT | IDX | N | - | Fit code. |
| note | TEXT | - | N | - | Note. |

#### 10.2.9 devices

Devices for devices and identifiers. Module: M03 Devices and identifiers. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| sku_id | UUID | FK→skus; IDX | N | - | Reference to skus in this merchant. |
| unit_code | TEXT | IDX | N | - | Unit code. |
| owner_kind | TEXT | - | N | - | Owner kind. |
| condition_grade | TEXT | - | N | - | Condition grade. |
| cost | NUMERIC(18,6) | - | N | - | Cost. Historical cost basis. |
| status_code | TEXT | IDX | N | - | Status code. |
| acquired_at | TIMESTAMPTZ | IDX | Y | - | Acquired at. UTC instant. |
| custody_ref | TEXT | IDX | Y | - | Custody ref. |

#### 10.2.10 identifiers

Identifiers for devices and identifiers. Module: M03 Devices and identifiers. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| device_id | UUID | FK→devices; IDX | N | - | Reference to devices in this merchant. |
| kind | TEXT | - | N | - | Kind. |
| normalized_value | TEXT | - | N | - | Normalized value. |
| slot_no | INTEGER | IDX | Y | - | Slot no. |
| active | BOOLEAN | - | N | - | Active. |
| reviewed_by | UUID | FK→users; IDX | Y | - | Reference to users in this merchant. |
| supersedes_id | UUID | FK→identifiers; IDX | Y | - | Reference to identifiers in this merchant. |
| reason | TEXT | - | Y | - | Reason. |

#### 10.2.11 condition_checks

Condition checks for devices and identifiers. Module: M03 Devices and identifiers. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| device_id | UUID | FK→devices; IDX | N | - | Reference to devices in this merchant. |
| grade | TEXT | - | N | - | Grade. |
| checklist | JSONB | - | N | - | Checklist. |
| inspector_id | UUID | FK→users; IDX | N | - | Reference to users in this merchant. |
| checked_at | TIMESTAMPTZ | IDX | N | - | Checked at. UTC instant. |

#### 10.2.12 device_events

Device events for devices and identifiers. Module: M03 Devices and identifiers. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; immutable event. |
| device_id | UUID | FK→devices; IDX | N | - | Reference to devices in this merchant. |
| event_type | TEXT | - | N | - | Event type. |
| source_ref | TEXT | IDX | N | - | Source ref. |
| actor_id | UUID | FK→users; IDX | N | - | Reference to users in this merchant. |
| occurred_at | TIMESTAMPTZ | IDX | N | - | Occurred at. UTC instant. |
| previous_state | TEXT | - | Y | - | Previous state. |
| next_state | TEXT | - | N | - | Next state. |

#### 10.2.13 suppliers

Suppliers for suppliers and receiving. Module: M04 Suppliers and receiving. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| supplier_code | TEXT | IDX | N | - | Supplier code. |
| trading_name | TEXT | - | N | - | Trading name. |
| currency | TEXT | - | N | - | Currency. |
| approved | BOOLEAN | - | N | - | Approved. |

#### 10.2.14 purchase_orders

Purchase orders for suppliers and receiving. Module: M04 Suppliers and receiving. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| supplier_id | UUID | FK→suppliers; IDX | N | - | Reference to suppliers in this merchant. |
| currency | TEXT | - | N | - | Currency. |
| ordered_lines | JSONB | - | N | - | Ordered lines. |
| total | NUMERIC(18,4) | - | N | - | Total. In document currency. |

#### 10.2.15 receipts

Receipts for suppliers and receiving. Module: M04 Suppliers and receiving. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| purchase_id | UUID | FK→purchase_orders; IDX | N | - | Reference to purchase orders in this merchant. |
| delivery_ref | TEXT | IDX | N | - | Delivery ref. |
| received_by | UUID | FK→users; IDX | N | - | Reference to users in this merchant. |
| received_at | TIMESTAMPTZ | IDX | N | - | Received at. UTC instant. |
| supplier_id | UUID | FK→suppliers; IDX | N | - | Reference to suppliers in this merchant. |

#### 10.2.16 receipt_lines

Receipt lines for suppliers and receiving. Module: M04 Suppliers and receiving. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| receipt_id | UUID | FK→receipts; IDX | N | - | Reference to receipts in this merchant. |
| sku_id | UUID | FK→skus; IDX | N | - | Reference to skus in this merchant. |
| device_id | UUID | FK→devices; IDX | Y | - | Reference to devices in this merchant. |
| quantity | NUMERIC(18,6) | - | N | - | Quantity. Record source precision and unit. |
| landed_cost | NUMERIC(18,6) | - | N | - | Landed cost. Historical cost basis. |
| supplier_serial_ref | TEXT | IDX | Y | - | Supplier serial ref. |

#### 10.2.17 locations

Locations for inventory and transfers. Module: M05 Inventory and transfers. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| outlet_id | UUID | FK→outlets; IDX | N | - | Reference to outlets in this merchant. |
| label | TEXT | - | N | - | Label. |
| purpose | TEXT | - | N | - | Purpose. |
| sellable | BOOLEAN | - | N | - | Sellable. |

#### 10.2.18 balances

Balances for inventory and transfers. Module: M05 Inventory and transfers. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| average_cost | NUMERIC(18,6) | - | Y | - | Moving average for count-only merchandise. |
| reorder_min | INTEGER | - | Y | - | Outlet replenishment threshold. |
| location_id | UUID | FK→locations; IDX | N | - | Reference to locations in this merchant. |
| sku_id | UUID | FK→skus; IDX | N | - | Reference to skus in this merchant. |
| device_id | UUID | FK→devices; IDX | Y | - | Reference to devices in this merchant. |
| on_hand | NUMERIC(18,6) | - | N | - | On hand. Record source precision and unit. |
| reserved | NUMERIC(18,6) | - | N | - | Reserved. Record source precision and unit. |
| claim_ref | TEXT | IDX | Y | - | Claim ref. |
| expires_at | TIMESTAMPTZ | IDX | Y | - | Expires at. UTC instant. |
| version | INTEGER | - | N | - | Version. |

#### 10.2.19 movements

Movements for inventory and transfers. Module: M05 Inventory and transfers. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; immutable event. |
| sku_id | UUID | FK→skus; IDX | N | - | Reference to skus in this merchant. |
| device_id | UUID | FK→devices; IDX | Y | - | Reference to devices in this merchant. |
| from_id | UUID | FK→locations; IDX | Y | - | Reference to locations in this merchant. |
| to_id | UUID | FK→locations; IDX | Y | - | Reference to locations in this merchant. |
| quantity | NUMERIC(18,6) | - | N | - | Quantity. Record source precision and unit. |
| event_ref | TEXT | IDX | N | - | Event ref. |
| kind | TEXT | - | N | - | Kind. |
| reversal_id | UUID | FK→movements; IDX | Y | - | Reference to movements in this merchant. |
| actor_id | UUID | FK→users; IDX | N | - | Reference to users in this merchant. |

#### 10.2.20 transfers

Transfers for inventory and transfers. Module: M05 Inventory and transfers. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| origin_id | UUID | FK→locations; IDX | N | - | Reference to locations in this merchant. |
| target_id | UUID | FK→locations; IDX | N | - | Reference to locations in this merchant. |
| manifest | JSONB | - | N | - | Manifest. |
| dispatched_by | UUID | FK→users; IDX | N | - | Reference to users in this merchant. |
| received_by | UUID | FK→users; IDX | Y | - | Reference to users in this merchant. |

#### 10.2.21 prices

Prices for prices and bundles. Module: M06 Prices and bundles. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| sku_id | UUID | FK→skus; IDX | N | - | Reference to skus in this merchant. |
| outlet_id | UUID | FK→outlets; IDX | N | - | Reference to outlets in this merchant. |
| channel | TEXT | - | N | - | Channel. |
| currency | TEXT | - | N | - | Currency. |
| amount | NUMERIC(18,4) | - | N | - | Amount. In document currency. |
| effective_at | TIMESTAMPTZ | IDX | N | - | Effective at. UTC instant. |
| valid_until | TIMESTAMPTZ | - | Y | - | Valid until. UTC instant. |

#### 10.2.22 bundles

Bundles for prices and bundles. Module: M06 Prices and bundles. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| code | TEXT | - | N | - | Code. |
| contents | JSONB | - | N | - | Contents. |
| amount | NUMERIC(18,4) | - | N | - | Amount. In document currency. |
| allocation_basis | TEXT | - | N | - | Allocation basis. |
| currency | TEXT | - | N | - | Currency. |

#### 10.2.23 promotions

Promotions for prices and bundles. Module: M06 Prices and bundles. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| code | TEXT | - | N | - | Code. |
| criteria | JSONB | - | N | - | Criteria. |
| discount | NUMERIC(18,4) | - | N | - | Discount. In document currency. |
| starts_at | TIMESTAMPTZ | IDX | N | - | Starts at. UTC instant. |
| ends_at | TIMESTAMPTZ | IDX | N | - | Ends at. UTC instant. |

#### 10.2.24 overrides

Overrides for prices and bundles. Module: M06 Prices and bundles. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| sku_id | UUID | FK→skus; IDX | N | - | Reference to skus in this merchant. |
| requested_by | UUID | FK→users; IDX | N | - | Reference to users in this merchant. |
| approved_by | UUID | FK→users; IDX | Y | - | Reference to users in this merchant. |
| old_amount | NUMERIC(18,4) | - | N | - | Old amount. In document currency. |
| new_amount | NUMERIC(18,4) | - | N | - | New amount. In document currency. |
| reason | TEXT | - | N | - | Reason. |

#### 10.2.25 carts

Carts for counter sales and invoices. Module: M07 Counter sales and invoices. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| terminal_id | UUID | FK→terminals; IDX | N | - | Reference to terminals in this merchant. |
| customer_id | UUID | FK→customers; IDX | Y | - | Reference to customers in this merchant. |
| channel | TEXT | - | N | - | Channel. |
| expires_at | TIMESTAMPTZ | IDX | N | - | Expires at. UTC instant. |
| currency | TEXT | - | N | - | Currency. |
| customer_ref | TEXT | IDX | Y | - | Customer ref. |

#### 10.2.26 cart_lines

Cart lines for counter sales and invoices. Module: M07 Counter sales and invoices. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| cart_id | UUID | FK→carts; IDX | N | - | Reference to carts in this merchant. |
| sku_id | UUID | FK→skus; IDX | N | - | Reference to skus in this merchant. |
| device_id | UUID | FK→devices; IDX | Y | - | Reference to devices in this merchant. |
| quantity | NUMERIC(18,6) | - | N | - | Quantity. Record source precision and unit. |
| unit_price | NUMERIC(18,4) | - | N | - | Unit price. In document currency. |
| promotion_id | UUID | FK→promotions; IDX | Y | - | Reference to promotions in this merchant. |
| allocation | NUMERIC(18,4) | - | N | - | Allocation. In document currency. |

#### 10.2.27 sales

Sales for counter sales and invoices. Module: M07 Counter sales and invoices. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| cart_id | UUID | FK→carts; IDX | N | - | Reference to carts in this merchant. |
| shift_id | UUID | FK→shifts; IDX | N | - | Reference to shifts in this merchant. |
| currency | TEXT | - | N | - | Currency. |
| subtotal | NUMERIC(18,4) | - | N | - | Subtotal. In document currency. |
| discount | NUMERIC(18,4) | - | N | - | Discount. In document currency. |
| tax | NUMERIC(18,4) | - | N | - | Tax. In document currency. |
| total | NUMERIC(18,4) | - | N | - | Total. In document currency. |
| receipt_no | TEXT | IDX | N | - | Receipt no. |
| event_key | TEXT | - | N | - | Event key. |
| policy_snapshot | JSONB | - | N | - | Policy snapshot. |
| posted_at | TIMESTAMPTZ | IDX | Y | - | Posted at. UTC instant. |

#### 10.2.28 sale_lines

Sale lines for counter sales and invoices. Module: M07 Counter sales and invoices. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| applied_discount | NUMERIC(18,4) | - | N | 0 | Frozen discount attributed to this component. |
| sale_id | UUID | FK→sales; IDX | N | - | Reference to sales in this merchant. |
| sku_id | UUID | FK→skus; IDX | N | - | Reference to skus in this merchant. |
| device_id | UUID | FK→devices; IDX | Y | - | Reference to devices in this merchant. |
| quantity | NUMERIC(18,6) | - | N | - | Quantity. Record source precision and unit. |
| net | NUMERIC(18,4) | - | N | - | Net. In document currency. |
| cost | NUMERIC(18,6) | - | N | - | Cost. Historical cost basis. |
| snapshot | JSONB | - | N | - | Snapshot. |
| warranty_snapshot | JSONB | - | Y | - | Warranty snapshot. |
| bundle_id | UUID | FK→bundles; IDX | Y | - | Reference to bundles in this merchant. |

#### 10.2.29 tenders

Tenders for payments and credit balances. Module: M08 Payments and credit balances. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| sale_id | UUID | FK→sales; IDX | N | - | Reference to sales in this merchant. |
| method | TEXT | - | N | - | Method. |
| currency | TEXT | - | N | - | Currency. |
| received | NUMERIC(18,4) | - | N | - | Received. In document currency. |
| applied | NUMERIC(18,4) | - | N | - | Applied. In document currency. |
| change_amount | NUMERIC(18,4) | - | N | - | Change amount. In document currency. |
| operation_key | TEXT | - | N | - | Operation key. |
| fx_id | UUID | FK→fx_rates; IDX | Y | - | Reference to fx rates in this merchant. |
| provider_ref | TEXT | IDX | Y | - | Provider ref. |

#### 10.2.30 provider_events

Provider events for payments and credit balances. Module: M08 Payments and credit balances. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; immutable event. |
| review_owner_id | UUID | FK→users | Y | - | Finance owner of an unresolved event. |
| tender_id | UUID | FK→tenders; IDX | Y | - | Reference to tenders in this merchant. |
| provider_ref | TEXT | IDX | N | - | Provider ref. |
| event_key | TEXT | - | N | - | Event key. |
| currency | TEXT | - | N | - | Currency. |
| amount | NUMERIC(18,4) | - | N | - | Amount. In document currency. |
| outcome | TEXT | - | N | - | Outcome. |
| resolution_code | TEXT | IDX | Y | - | Resolution code. |
| received_at | TIMESTAMPTZ | IDX | N | - | Received at. UTC instant. |

#### 10.2.31 fx_rates

Fx rates for payments and credit balances. Module: M08 Payments and credit balances. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| source_currency | TEXT | - | N | - | Source currency. |
| target_currency | TEXT | - | N | - | Target currency. |
| rate | NUMERIC(18,8) | - | N | - | Rate. Store exact rate at event time. |
| effective_at | TIMESTAMPTZ | IDX | N | - | Effective at. UTC instant. |

#### 10.2.32 store_credits

Store credits for payments and credit balances. Module: M08 Payments and credit balances. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this merchant. |
| source_ref | TEXT | IDX | N | - | Source ref. |
| amount | NUMERIC(18,4) | - | N | - | Amount. In document currency. |
| currency | TEXT | - | N | - | Currency. |
| remaining | NUMERIC(18,4) | - | N | - | Remaining. In document currency. |
| operation_key | TEXT | - | N | - | Operation key. |

#### 10.2.33 customers

Customers for customers and reservations. Module: M09 Customers and reservations. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| customer_no | TEXT | IDX | N | - | Customer no. |
| display_name | TEXT | - | N | - | Display name. |
| phone | TEXT | - | Y | - | Phone. |
| locale | TEXT | - | N | - | Locale. |

#### 10.2.34 consents

Consents for customers and reservations. Module: M09 Customers and reservations. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this merchant. |
| purpose | TEXT | - | N | - | Purpose. |
| channel | TEXT | - | N | - | Channel. |
| allowed | BOOLEAN | - | N | - | Allowed. |
| changed_at | TIMESTAMPTZ | IDX | N | - | Changed at. UTC instant. |

#### 10.2.35 reservations

Reservations for customers and reservations. Module: M09 Customers and reservations. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this merchant. |
| sku_id | UUID | FK→skus; IDX | N | - | Reference to skus in this merchant. |
| device_id | UUID | FK→devices; IDX | Y | - | Reference to devices in this merchant. |
| expires_at | TIMESTAMPTZ | IDX | N | - | Expires at. UTC instant. |
| promised_price | NUMERIC(18,4) | - | N | - | Promised price. In document currency. |
| policy_snapshot | JSONB | - | N | - | Policy snapshot. |

#### 10.2.36 deposits

Deposits for customers and reservations. Module: M09 Customers and reservations. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; immutable event. |
| reservation_id | UUID | FK→reservations; IDX | N | - | Reference to reservations in this merchant. |
| amount | NUMERIC(18,4) | - | N | - | Amount. In document currency. |
| currency | TEXT | - | N | - | Currency. |
| event_ref | TEXT | IDX | N | - | Event ref. |
| entry_type | TEXT | - | N | - | Entry type. |

#### 10.2.37 policies

Policies for warranty and supplier claims. Module: M10 Warranty and supplier claims. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| sku_id | UUID | FK→skus; IDX | N | - | Reference to skus in this merchant. |
| provider_type | TEXT | - | N | - | Provider type. |
| duration_months | INTEGER | - | N | - | Duration months. |
| coverage | JSONB | - | N | - | Coverage. |
| version | INTEGER | - | N | - | Version. |

#### 10.2.38 entitlements

Entitlements for warranty and supplier claims. Module: M10 Warranty and supplier claims. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| sale_line_id | UUID | FK→sale_lines; IDX | N | - | Reference to sale lines in this merchant. |
| device_id | UUID | FK→devices; IDX | N | - | Reference to devices in this merchant. |
| policy_id | UUID | FK→policies; IDX | N | - | Reference to policies in this merchant. |
| starts_on | DATE | - | N | - | Starts on. |
| ends_before | DATE | - | N | - | Ends before. |
| predecessor_id | UUID | FK→entitlements; IDX | Y | - | Reference to entitlements in this merchant. |
| policy_snapshot | JSONB | - | N | - | Policy snapshot. |

#### 10.2.39 claims

Claims for warranty and supplier claims. Module: M10 Warranty and supplier claims. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| entitlement_id | UUID | FK→entitlements; IDX | N | - | Reference to entitlements in this merchant. |
| symptom_text | TEXT | - | N | - | Symptom text. |
| decision_code | TEXT | IDX | Y | - | Decision code. |
| reviewer_id | UUID | FK→users; IDX | Y | - | Reference to users in this merchant. |

#### 10.2.40 supplier_cases

Supplier cases for warranty and supplier claims. Module: M10 Warranty and supplier claims. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| claim_id | UUID | FK→claims; IDX | N | - | Reference to claims in this merchant. |
| supplier_id | UUID | FK→suppliers; IDX | N | - | Reference to suppliers in this merchant. |
| case_ref | TEXT | IDX | N | - | Case ref. |
| shipped_at | TIMESTAMPTZ | IDX | Y | - | Shipped at. UTC instant. |
| outcome_code | TEXT | IDX | Y | - | Outcome code. |
| replacement_id | UUID | FK→devices; IDX | Y | - | Reference to devices in this merchant. |
| predecessor_id | UUID | FK→devices; IDX | Y | - | Reference to devices in this merchant. |

#### 10.2.41 returns

Returns for returns and exchanges. Module: M11 Returns and exchanges. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| sale_line_id | UUID | FK→sale_lines; IDX | N | - | Reference to sale lines in this merchant. |
| device_id | UUID | FK→devices; IDX | Y | - | Reference to devices in this merchant. |
| quantity | NUMERIC(18,6) | - | N | - | Quantity. Record source precision and unit. |
| reason | TEXT | - | N | - | Reason. |
| requested_by | UUID | FK→users; IDX | N | - | Reference to users in this merchant. |
| approved_by | UUID | FK→users; IDX | Y | - | Reference to users in this merchant. |

#### 10.2.42 inspections

Inspections for returns and exchanges. Module: M11 Returns and exchanges. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| return_id | UUID | FK→returns; IDX | N | - | Reference to returns in this merchant. |
| grade | TEXT | - | N | - | Grade. |
| accessories | JSONB | - | N | - | Accessories. |
| inspected_by | UUID | FK→users; IDX | N | - | Reference to users in this merchant. |
| disposition | TEXT | - | N | - | Disposition. |

#### 10.2.43 refunds

Refunds for returns and exchanges. Module: M11 Returns and exchanges. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| return_id | UUID | FK→returns; IDX | N | - | Reference to returns in this merchant. |
| tender_id | UUID | FK→tenders; IDX | N | - | Reference to tenders in this merchant. |
| amount | NUMERIC(18,4) | - | N | - | Amount. In document currency. |
| currency | TEXT | - | N | - | Currency. |
| operation_key | TEXT | - | N | - | Operation key. |
| approved_by | UUID | FK→users; IDX | Y | - | Reference to users in this merchant. |
| provider_ref | TEXT | IDX | Y | - | Provider ref. |

#### 10.2.44 exchanges

Exchanges for returns and exchanges. Module: M11 Returns and exchanges. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| return_id | UUID | FK→returns; IDX | N | - | Reference to returns in this merchant. |
| replacement_id | UUID | FK→devices; IDX | N | - | Reference to devices in this merchant. |
| new_sale_id | UUID | FK→sales; IDX | Y | - | Reference to sales in this merchant. |
| difference | NUMERIC(18,4) | - | N | - | Difference. In document currency. |

#### 10.2.45 intakes

Intakes for trade-ins and used merchandise. Module: M12 Trade-ins and used merchandise. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this merchant. |
| device_id | UUID | FK→devices; IDX | N | - | Reference to devices in this merchant. |
| owner_statement_ref | TEXT | IDX | N | - | Owner statement ref. |
| intake_note | TEXT | - | N | - | Intake note. |

#### 10.2.46 appraisals

Appraisals for trade-ins and used merchandise. Module: M12 Trade-ins and used merchandise. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| intake_id | UUID | FK→intakes; IDX | N | - | Reference to intakes in this merchant. |
| examiner_id | UUID | FK→users; IDX | N | - | Reference to users in this merchant. |
| condition_grade | TEXT | - | N | - | Condition grade. |
| checklist | JSONB | - | N | - | Checklist. |
| proposed_value | NUMERIC(18,4) | - | N | - | Proposed value. In document currency. |

#### 10.2.47 trade_offers

Trade offers for trade-ins and used merchandise. Module: M12 Trade-ins and used merchandise. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| appraisal_id | UUID | FK→appraisals; IDX | N | - | Reference to appraisals in this merchant. |
| amount | NUMERIC(18,4) | - | N | - | Amount. In document currency. |
| currency | TEXT | - | N | - | Currency. |
| expires_at | TIMESTAMPTZ | IDX | N | - | Expires at. UTC instant. |
| decision_ref | TEXT | IDX | Y | - | Decision ref. |
| approved_by | UUID | FK→users; IDX | Y | - | Reference to users in this merchant. |

#### 10.2.48 acquisitions

Acquisitions for trade-ins and used merchandise. Module: M12 Trade-ins and used merchandise. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| offer_id | UUID | FK→trade_offers; IDX | N | - | Reference to trade offers in this merchant. |
| device_id | UUID | FK→devices; IDX | N | - | Reference to devices in this merchant. |
| settlement_ref | TEXT | IDX | N | - | Settlement ref. |
| release_evidence | TEXT | - | Y | - | Release evidence. |
| cost | NUMERIC(18,6) | - | N | - | Cost. Historical cost basis. |
| release_approved_by | UUID | FK→users; IDX | Y | - | Reference to users in this merchant. |

#### 10.2.49 jobs

Jobs for repair desk and parts. Module: M13 Repair desk and parts. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| estimate_id | UUID | FK→estimates | Y | - | Current approved quotation. |
| customer_id | UUID | FK→customers; IDX | N | - | Reference to customers in this merchant. |
| device_id | UUID | FK→devices; IDX | N | - | Reference to devices in this merchant. |
| fault_note | TEXT | - | N | - | Fault note. |
| accessories | JSONB | - | N | - | Accessories. |
| due_at | TIMESTAMPTZ | IDX | N | - | Due at. UTC instant. |
| custody_list | JSONB | - | N | - | Custody list. |
| charge_total | NUMERIC(18,4) | - | N | - | Charge total. In document currency. |
| settlement_ref | TEXT | IDX | Y | - | Settlement ref. |

#### 10.2.50 estimates

Estimates for repair desk and parts. Module: M13 Repair desk and parts. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| job_id | UUID | FK→jobs; IDX | N | - | Reference to jobs in this merchant. |
| revision | INTEGER | - | N | - | Revision. |
| parts | NUMERIC(18,4) | - | N | - | Parts. In document currency. |
| labor | NUMERIC(18,4) | - | N | - | Labor. In document currency. |
| decision_ref | TEXT | IDX | Y | - | Decision ref. |

#### 10.2.51 part_issues

Part issues for repair desk and parts. Module: M13 Repair desk and parts. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; immutable event. |
| direction | TEXT | - | N | - | Issue or linked unused return. |
| job_id | UUID | FK→jobs; IDX | N | - | Reference to jobs in this merchant. |
| sku_id | UUID | FK→skus; IDX | N | - | Reference to skus in this merchant. |
| quantity | NUMERIC(18,6) | - | N | - | Quantity. Record source precision and unit. |
| cost | NUMERIC(18,6) | - | N | - | Cost. Historical cost basis. |
| source_ref | TEXT | IDX | N | - | Source ref. |

#### 10.2.52 job_events

Job events for repair desk and parts. Module: M13 Repair desk and parts. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; immutable event. |
| job_id | UUID | FK→jobs; IDX | N | - | Reference to jobs in this merchant. |
| actor_id | UUID | FK→users; IDX | N | - | Reference to users in this merchant. |
| event_code | TEXT | IDX | N | - | Event code. |
| occurred_at | TIMESTAMPTZ | IDX | N | - | Occurred at. UTC instant. |
| recipient_ref | TEXT | IDX | Y | - | Recipient ref. |
| handover_proof | TEXT | - | Y | - | Handover proof. |

#### 10.2.53 counts

Counts for stocktake and loss review. Module: M14 Stocktake and loss review. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| location_id | UUID | FK→locations; IDX | N | - | Reference to locations in this merchant. |
| cutoff_at | TIMESTAMPTZ | IDX | N | - | Cutoff at. UTC instant. |
| scope_type | TEXT | - | N | - | Scope type. |
| owner_id | UUID | FK→users; IDX | N | - | Reference to users in this merchant. |

#### 10.2.54 observations

Observations for stocktake and loss review. Module: M14 Stocktake and loss review. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| count_id | UUID | FK→counts; IDX | N | - | Reference to counts in this merchant. |
| device_id | UUID | FK→devices; IDX | Y | - | Reference to devices in this merchant. |
| sku_id | UUID | FK→skus; IDX | N | - | Reference to skus in this merchant. |
| quantity | NUMERIC(18,6) | - | N | - | Quantity. Record source precision and unit. |
| pass_no | INTEGER | IDX | N | - | Pass no. |
| observer_id | UUID | FK→users; IDX | N | - | Reference to users in this merchant. |

#### 10.2.55 discrepancies

Discrepancies for stocktake and loss review. Module: M14 Stocktake and loss review. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| count_id | UUID | FK→counts; IDX | N | - | Reference to counts in this merchant. |
| source_ref | TEXT | IDX | N | - | Source ref. |
| discrepancy_type | TEXT | - | N | - | Discrepancy type. |
| expected | NUMERIC(18,6) | - | N | - | Expected. Record source precision and unit. |
| observed | NUMERIC(18,6) | - | N | - | Observed. Record source precision and unit. |

#### 10.2.56 adjustments

Adjustments for stocktake and loss review. Module: M14 Stocktake and loss review. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| discrepancy_id | UUID | FK→discrepancies; IDX | N | - | Reference to discrepancies in this merchant. |
| requested_by | UUID | FK→users; IDX | N | - | Reference to users in this merchant. |
| approved_by | UUID | FK→users; IDX | Y | - | Reference to users in this merchant. |
| reason | TEXT | - | N | - | Reason. |
| value_delta | NUMERIC(18,4) | - | N | - | Value delta. In document currency. |

#### 10.2.57 shifts

Shifts for daily finance and accounting. Module: M15 Daily finance and accounting. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| terminal_id | UUID | FK→terminals; IDX | N | - | Reference to terminals in this merchant. |
| cashier_id | UUID | FK→users; IDX | N | - | Reference to users in this merchant. |
| currency | TEXT | - | N | - | Currency. |
| opening | NUMERIC(18,4) | - | N | - | Opening. In document currency. |
| opened_at | TIMESTAMPTZ | IDX | N | - | Opened at. UTC instant. |

#### 10.2.58 cash_entries

Cash entries for daily finance and accounting. Module: M15 Daily finance and accounting. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; immutable event. |
| shift_id | UUID | FK→shifts; IDX | N | - | Reference to shifts in this merchant. |
| tender_id | UUID | FK→tenders; IDX | Y | - | Reference to tenders in this merchant. |
| signed_amount | NUMERIC(18,4) | - | N | - | Signed amount. In document currency. |
| reason_code | TEXT | IDX | N | - | Reason code. |
| event_ref | TEXT | IDX | N | - | Event ref. |
| reversal_id | UUID | FK→cash_entries; IDX | Y | - | Reference to cash entries in this merchant. |

#### 10.2.59 closings

Closings for daily finance and accounting. Module: M15 Daily finance and accounting. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| shift_id | UUID | FK→shifts; IDX | N | - | Reference to shifts in this merchant. |
| counted | NUMERIC(18,4) | - | N | - | Counted. In document currency. |
| expected | NUMERIC(18,4) | - | N | - | Expected. In document currency. |
| variance | NUMERIC(18,4) | - | N | - | Variance. In document currency. |
| reviewed_by | UUID | FK→users; IDX | Y | - | Reference to users in this merchant. |

#### 10.2.60 journals

Journals for daily finance and accounting. Module: M15 Daily finance and accounting. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; immutable event. |
| source_ref | TEXT | IDX | N | - | Source ref. |
| account_code | TEXT | IDX | N | - | Account code. |
| debit | NUMERIC(18,4) | - | N | - | Debit. In document currency. |
| credit | NUMERIC(18,4) | - | N | - | Credit. In document currency. |
| currency | TEXT | - | N | - | Currency. |
| posting_date | DATE | - | N | - | Posting date. |

#### 10.2.61 report_runs

Report runs for reporting and governance. Module: M16 Reporting and governance. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| requested_by | UUID | FK→users; IDX | N | - | Reference to users in this merchant. |
| report_code | TEXT | IDX | N | - | Report code. |
| filters | JSONB | - | N | - | Filters. |
| cutoff_at | TIMESTAMPTZ | IDX | N | - | Cutoff at. UTC instant. |
| output_ref | TEXT | IDX | Y | - | Output ref. |

#### 10.2.62 audit_events

Audit events for reporting and governance. Module: M16 Reporting and governance. Kind: ledger.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "ledger": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; immutable event. |
| actor_ref | TEXT | IDX | N | - | Actor ref. |
| source_ref | TEXT | IDX | N | - | Source ref. |
| event_type | TEXT | - | N | - | Event type. |
| occurred_at | TIMESTAMPTZ | IDX | N | - | Occurred at. UTC instant. |
| reason | TEXT | - | Y | - | Reason. |
| before_after | JSONB | - | N | - | Before after. |

#### 10.2.63 imports

Imports for reporting and governance. Module: M16 Reporting and governance. Kind: doc. Status transitions: Appendix H.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "doc": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version, doc_no and status. |
| source_digest | TEXT | - | N | - | Source digest. |
| batch_type | TEXT | - | N | - | Batch type. |
| row_count | INTEGER | - | N | - | Row count. |
| errors | INTEGER | - | N | - | Errors. |
| mapping | JSONB | - | N | - | Mapping. |

#### 10.2.64 documents

Documents for reporting and governance. Module: M16 Reporting and governance. Kind: master.

| Column Name | Data Type | Key / Index | Nullable | Default | Description and Constraints |
| --- | --- | --- | --- | --- | --- |
| (standard columns) | per Section 10.1 | PK / FK / RLS | N | — | Kind "master": UUID id, tenant_id, created_at, created_by, outlet scope as applicable; updated_at, updated_by, row_version. |
| source_ref | TEXT | IDX | N | - | Source ref. |
| document_type | TEXT | - | N | - | Document type. |
| locale | TEXT | - | N | - | Locale. |
| object_key | TEXT | - | N | - | Object key. |
| digest | TEXT | - | N | - | Digest. |
| template_revision | INTEGER | - | N | - | Template revision. |

### 10.3 Integrity checks and indexes

Apply uniqueness to active merchant/type/normalized-identifier keys, active device slots by type, and the current custody position of an identified device. Manufacturer-specific serial namespaces belong in the configured identifier type. Index sale-line device references, warranty end dates, supplier case references, outlet stock status, and customer service ticket numbers. Use merchant-specific operation keys and provider event references.

### 10.3.1 Reconciliation logic

For tracked products count distinct physical devices, never joined identifier rows. For quantity SKUs calculate available as posted eligible on-hand less active reservations. Unresolved receipts, supplier-held units, workshop property, unreleased trade-ins and quarantine stock remain separately visible. Use historical unit cost for serialized goods and the approved inventory cost method for accessories.

### 10.4 Transaction boundaries

Reserve every required unit and accessory quantity in stable key order. Validate identity, store, condition, price version, promotion, approval limits and payment evidence before posting. Save invoice, immutable component prices and costs, stock movement, ownership event, warranty eligibility and receipt job together. Failure before commit leaves no partial invoice. A completed remote capture is retained independently for finance review.

For a return, lock the sold line and remaining eligible amount. Bind the inspection and refund to the original identity and policy. For exchanges, secure the new unit before completing the linked credit. Replace or supersede an entitlement only with the approved supplier or store outcome.

# 11. Entity Relationship Diagram (ERD)

The ERDs are generated from the foreign keys of the data dictionary, so cardinalities always match Section 10.2: ||--o{ mandatory parent with zero or more children; |o--o{ optional parent; ||--|{ header with one or more lines. Standard ownership references (tenant, branch, created_by) are omitted from the drawings for legibility. The first diagram is a conceptual overview of core entities; the following diagrams cover each functional area.

### 11.1 Conceptual Overview

Conceptual ERD of core entities

### 11.2 Stores and access control

ERD — Stores and access control

### 11.3 Products and compatibility

ERD — Products and compatibility

### 11.4 Devices and identifiers

ERD — Devices and identifiers

### 11.5 Suppliers and receiving

ERD — Suppliers and receiving

### 11.6 Inventory and transfers

ERD — Inventory and transfers

### 11.7 Prices and bundles

ERD — Prices and bundles

Tables in this area without foreign-key relationships to other tables of the area (they relate only through standard ownership columns such as tenant_id or created_by): bundles, promotions.

### 11.8 Counter sales and invoices

ERD — Counter sales and invoices

### 11.9 Payments and credit balances

ERD — Payments and credit balances

### 11.10 Customers and reservations

ERD — Customers and reservations

### 11.11 Warranty and supplier claims

ERD — Warranty and supplier claims

### 11.12 Returns and exchanges

ERD — Returns and exchanges

### 11.13 Trade-ins and used merchandise

ERD — Trade-ins and used merchandise

### 11.14 Repair desk and parts

ERD — Repair desk and parts

### 11.15 Stocktake and loss review

ERD — Stocktake and loss review

### 11.16 Daily finance and accounting

ERD — Daily finance and accounting

Tables in this area without foreign-key relationships to other tables of the area (they relate only through standard ownership columns such as tenant_id or created_by): journals.

### 11.17 Reporting and governance

ERD — Reporting and governance

Tables in this area without foreign-key relationships to other tables of the area (they relate only through standard ownership columns such as tenant_id or created_by): audit_events, imports, documents.

# 12. System Architecture

Three-tier architecture with modular monolith backend

### 12.1 User interfaces

Next.js, TypeScript, Tailwind CSS and shadcn/ui provide the retail register, inventory console, customer service desk and reporting views. The register explicitly labels tracked devices, count-only goods, claim status and outstanding tender. Mask hardware references except where operational access is required.

### 12.2 Business modules

FastAPI with Pydantic and SQLAlchemy 2 handles commands and database transactions. The inventory module controls current unit positions. The service desk reads original sale evidence without recreating the sale. The pricing module allocates discount and cost before refund eligibility is calculated.

### 12.3 Persistence and delivery

Use PostgreSQL row-level security as a tenant boundary. Redis coordinates short-lived work and cache invalidation. Store customer documents, receipts and photographs in private MinIO or S3-compatible storage. Use the transaction outbox for print requests, provider reconciliation and service messages.

### 12.4 Network interruptions

Terminals query the original operation key after uncertain completion. A paid receipt remains retrievable after printer failure. An external success on a lost claim creates unapplied-funds evidence. Only the approved reconciliation workflow can apply or return those funds.

### 12.5 Deployment

Run the approved Docker Compose service set on premises or in a cloud tenant environment. Gate public traffic at TLS ingress, segment private data services, bind scanner and printer adapters to each outlet and prevent training environments from sending live financial or customer messages.

Docker deployment architecture

Authentication flow. The sequence below shows login, MFA and token use; see the identity and access requirements in Section 7 and Section 19.

Authentication and token sequence

The sale boundary validates the physical handset, claimed accessory quantities, applied tender and policy version together before issuing stock.

Posting

# 13. System Workflows

This section specifies 15 end-to-end business workflows. Each workflow lists actors, preconditions, trigger, main and alternative flows, exceptions, document statuses, approval gates, database changes, accounting impact, related functional requirements, audit requirements and acceptance criteria. Diagrams are provided for the critical workflows; document state machines are in Appendix H.

### 13.1 WF-01 Receive, sell and support a handset

| Element | Specification |
| --- | --- |
| Actors | Buyer, stock controller, cashier, service coordinator |
| Preconditions | Approved supplier, active phone SKU and open PP01 shift |
| Trigger | Two P10 devices and one customer purchase are ready |
| Main flow | (1) Accept the delivery and allocate landed cost (2) Bind both IMEIs to D001 (3) Inspect and release to the display (4) Reserve D001 and one case (5) Apply the USD 21 bundle reduction (6) Verify USD 99 cash and USD 300 electronic tender (7) Commit sale, stock issue and warranty (8) Issue receipt and support later lookup |
| Alternative flows | (A1) A walk-in can use the receipt and authorized device lookup under the selected policy |
| Exceptions | (E1) If a claim expires after external capture, reconcile funds without issuing reassigned stock |
| Document statuses | receipts: draft → posted → reversed; sales: draft → posted; draft → voided; tenders: pending → verified → applied; pending → failed; pending → uncertain; uncertain → verified |
| Approval gates | If a claim expires after external capture, reconcile funds without issuing reassigned stock |
| Database changes | receipts, devices, identifiers, balances, sales, tenders, entitlements |
| Operational and financial effect | One handset and one case sold for USD 399 at USD 318 cost |
| Related functional requirements | FR-017, FR-019, FR-025, FR-026, FR-031, FR-037, FR-043, FR-057, FR-061, FR-062, FR-063, FR-081 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | One handset and one case sold for USD 399 at USD 318 cost. If a claim expires after external capture, reconcile funds without issuing reassigned stock. |

### 13.2 WF-02 Review a duplicate identifier

| Element | Specification |
| --- | --- |
| Actors | Stock controller, supervisor |
| Preconditions | Two cartons are being received |
| Trigger | The second scan matches an active identifier |
| Main flow | (1) Stop release (2) Locate existing unit and history (3) Compare carton and device evidence (4) Resolve a duplicate scan or log an identity discrepancy (5) Retain the decision |
| Alternative flows | (A1) Another IMEI slot on the same device may resolve to the existing unit |
| Exceptions | (E1) A matching identifier cannot create a second active unit |
| Document statuses | Append a dated event and reconcile the source balance. |
| Approval gates | A matching identifier cannot create a second active unit |
| Database changes | identifiers, device_events, condition_checks |
| Operational and financial effect | One physical device contributes at most one on-hand unit |
| Related functional requirements | FR-019, FR-021, FR-023, FR-025, FR-026 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | One physical device contributes at most one on-hand unit. A matching identifier cannot create a second active unit. |

### 13.3 WF-03 Receive a partial purchase

| Element | Specification |
| --- | --- |
| Actors | Buyer, stock controller |
| Preconditions | Order approved for ten handsets |
| Trigger | Seven units arrive |
| Main flow | (1) Match delivery reference (2) Scan accepted units (3) Reconcile physical quantity (4) Allocate actual freight (5) Post approved lines (6) Keep remainder open |
| Alternative flows | (A1) Quarantine damaged or mismatched stock pending decision |
| Exceptions | (E1) A replay of the same delivery reference creates no new stock |
| Document statuses | purchase_orders: draft → submitted → approved → received → closed; receipts: draft → posted → reversed |
| Approval gates | A replay of the same delivery reference creates no new stock |
| Database changes | purchase_orders, receipts, receipt_lines |
| Operational and financial effect | Seven received and three pending if all seven pass inspection |
| Related functional requirements | FR-029, FR-031, FR-033, FR-043 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | Seven received and three pending if all seven pass inspection. A replay of the same delivery reference creates no new stock. |

### 13.4 WF-04 Transfer serialized merchandise

| Element | Specification |
| --- | --- |
| Actors | Sending and receiving controllers |
| Preconditions | Three units are sellable at PP01 |
| Trigger | SR01 requests three phones |
| Main flow | (1) Lock each serial (2) Dispatch to transit (3) Verify destination and scan each arriving unit (4) Accept matching units (5) Investigate the missing serial |
| Alternative flows | (A1) Return a refused unit through a documented movement |
| Exceptions | (E1) A missing device remains in transit or dispute and cannot be sold at either store |
| Document statuses | transfers: draft → dispatched → received; dispatched → disputed; disputed → received |
| Approval gates | A missing device remains in transit or dispute and cannot be sold at either store |
| Database changes | transfers, balances, movements |
| Operational and financial effect | Two acknowledged and one disputed still reconcile to three units |
| Related functional requirements | FR-037, FR-039, FR-041 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | Two acknowledged and one disputed still reconcile to three units. A missing device remains in transit or dispute and cannot be sold at either store. |

### 13.5 WF-05 Redeem a preorder deposit

| Element | Specification |
| --- | --- |
| Actors | Sales associate, cashier |
| Preconditions | A named customer paid USD 50 on an agreed USD 399 basket |
| Trigger | The ordered model arrives |
| Main flow | (1) Confirm variant and customer (2) Assign a specific device (3) Verify held unit (4) Apply the deposit once (5) Receive USD 349 (6) Issue final receipt |
| Alternative flows | (A1) A customer may choose cancellation subject to approved terms |
| Exceptions | (E1) A different variant requires renewed price and customer approval |
| Document statuses | reservations: requested → allocated → converted; requested → cancelled; allocated → cancelled; sales: draft → posted; draft → voided |
| Approval gates | A different variant requires renewed price and customer approval |
| Database changes | reservations, deposits, cart_lines, sales |
| Operational and financial effect | Release USD 50 deposit liability and settle USD 349 balance |
| Related functional requirements | FR-055, FR-057, FR-061, FR-062, FR-075, FR-077 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | Release USD 50 deposit liability and settle USD 349 balance. A different variant requires renewed price and customer approval. |

### 13.6 WF-06 Post a mixed basket

| Element | Specification |
| --- | --- |
| Actors | Cashier, supervisor |
| Preconditions | The display phone and one case are available |
| Trigger | The customer selects the set |
| Main flow | (1) Resolve both hardware identifiers (2) Select case by SKU (3) Verify compatibility (4) Allocate USD 21 proportional discount (5) Lock both stock claims (6) Take split tender (7) Print receipt |
| Alternative flows | (A1) Sell a standalone accessory where allowed |
| Exceptions | (E1) Failure to reserve either required component leaves the bundle unposted |
| Document statuses | tenders: pending → verified → applied; pending → failed; pending → uncertain; uncertain → verified; sales: draft → posted; draft → voided |
| Approval gates | Failure to reserve either required component leaves the bundle unposted |
| Database changes | cart_lines, bundles, tenders, sales |
| Operational and financial effect | USD 380 allocated to phone and USD 19 to case |
| Related functional requirements | FR-047, FR-055, FR-057, FR-061, FR-062, FR-063 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | USD 380 allocated to phone and USD 19 to case. Failure to reserve either required component leaves the bundle unposted. |

### 13.7 WF-07 Recover a payment timeout

| Element | Specification |
| --- | --- |
| Actors | Cashier, finance officer |
| Preconditions | USD 99 cash recorded and USD 300 electronic payment pending |
| Trigger | The cashier loses the provider response |
| Main flow | (1) Hold the original reference (2) Request provider status (3) Match merchant, amount and currency (4) Lock the sale and inventory (5) Apply once or open an unapplied-funds case |
| Alternative flows | (A1) When an earlier commit exists return its receipt |
| Exceptions | (E1) A success after stock reassignment cannot sell the new customer's phone |
| Document statuses | tenders: pending → verified → applied; pending → failed; pending → uncertain; uncertain → verified; sales: draft → posted; draft → voided |
| Approval gates | A success after stock reassignment cannot sell the new customer's phone |
| Database changes | provider_events, tenders, balances, sales |
| Operational and financial effect | One capture and one outcome with no duplicate stock issue |
| Related functional requirements | FR-037, FR-057, FR-061, FR-062, FR-063, FR-065 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | One capture and one outcome with no duplicate stock issue. A success after stock reassignment cannot sell the new customer's phone. |

### 13.8 WF-08 Review a warranty request

| Element | Specification |
| --- | --- |
| Actors | Service coordinator, technician |
| Preconditions | D001 was sold with a twelve-month store policy |
| Trigger | Customer presents the handset and receipt |
| Main flow | (1) Verify disclosed identity and invoice (2) Match either identifier to D001 (3) Read the frozen policy and dates (4) Record issue and evidence (5) Review coverage (6) Communicate the reasoned decision |
| Alternative flows | (A1) Offer a separate paid estimate following denial |
| Exceptions | (E1) A matching model without the same device identity cannot use this entitlement |
| Document statuses | claims: draft → submitted → approved → closed; submitted → denied → closed |
| Approval gates | A matching model without the same device identity cannot use this entitlement |
| Database changes | entitlements, claims, identifiers |
| Operational and financial effect | Opening a claim has no new sale or inventory receivable |
| Related functional requirements | FR-019, FR-025, FR-026, FR-081, FR-083 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | Opening a claim has no new sale or inventory receivable. A matching model without the same device identity cannot use this entitlement. |

### 13.9 WF-09 Replace a device through supplier service

| Element | Specification |
| --- | --- |
| Actors | Service coordinator, stock controller |
| Preconditions | A supplier accepts the warranty case |
| Trigger | Store ships D001 to the supplier |
| Main flow | (1) Record authorization and custody (2) Track dispatch (3) Receive and identify D009 (4) Link D009 to D001 and the supplier outcome (5) Record the confirmed coverage disposition (6) Verify customer handover |
| Alternative flows | (A1) The supplier may return repaired D001 instead |
| Exceptions | (E1) A substitute identity without evidence stays in quarantine |
| Document statuses | supplier_cases: open → dispatched → received → reconciled; claims: draft → submitted → approved → closed; submitted → denied → closed |
| Approval gates | A substitute identity without evidence stays in quarantine |
| Database changes | supplier_cases, claims, entitlements, device_events |
| Operational and financial effect | The original invoice remains linked to D001 and the replacement chain resolves to D009 |
| Related functional requirements | FR-023, FR-081, FR-083, FR-085 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | The original invoice remains linked to D001 and the replacement chain resolves to D009. A substitute identity without evidence stays in quarantine. |

### 13.10 WF-10 Return one bundle component

| Element | Specification |
| --- | --- |
| Actors | Supervisor, finance officer |
| Preconditions | The USD 399 bundle was sold with allocated proceeds |
| Trigger | Customer returns the eligible case |
| Main flow | (1) Identify original line (2) Review the USD 19 allocation (3) Check return condition (4) Approve original tender credit (5) Reconcile provider or drawer (6) Release inspected stock if eligible |
| Alternative flows | (A1) Record a lower permitted amount only with explicit approval and reason |
| Exceptions | (E1) A repeated refund cannot exceed USD 19 for this line |
| Document statuses | returns: requested → approved → inspected → resolved; requested → rejected; refunds: requested → submitted → paid; submitted → uncertain; uncertain → paid; uncertain → failed |
| Approval gates | A repeated refund cannot exceed USD 19 for this line |
| Database changes | returns, inspections, refunds, sale_lines |
| Operational and financial effect | USD 380 remains in sales; eligible case cost of USD 8 returns to stock |
| Related functional requirements | FR-059, FR-089, FR-091, FR-093 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | USD 380 remains in sales; eligible case cost of USD 8 returns to stock. A repeated refund cannot exceed USD 19 for this line. |

### 13.11 WF-11 Exchange a phone

| Element | Specification |
| --- | --- |
| Actors | Supervisor, cashier |
| Preconditions | D001 has eligible USD 380 credit |
| Trigger | Customer selects a USD 420 replacement |
| Main flow | (1) Hold the new device (2) Match the original (3) Confirm inspected credit (4) Collect USD 40 (5) Post linked return and sale (6) Record both policy outcomes |
| Alternative flows | (A1) Offer refund if the customer declines a substitute |
| Exceptions | (E1) An unavailable replacement leaves the existing sale undisturbed |
| Document statuses | returns: requested → approved → inspected → resolved; requested → rejected |
| Approval gates | An unavailable replacement leaves the existing sale undisturbed |
| Database changes | exchanges, returns, balances, entitlements |
| Operational and financial effect | USD 40 difference and independent unit histories |
| Related functional requirements | FR-037, FR-081, FR-089, FR-095 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | USD 40 difference and independent unit histories. An unavailable replacement leaves the existing sale undisturbed. |

### 13.12 WF-12 Buy a used handset

| Element | Specification |
| --- | --- |
| Actors | Buyer, supervisor, cashier |
| Preconditions | The customer has provided the approved ownership declaration |
| Trigger | The store considers U007 |
| Main flow | (1) Acknowledge custody (2) Inspect and grade (3) Obtain reviewed USD 100 offer (4) Record acceptance (5) Acquire once and grant trade credit (6) Verify required data-clearance evidence (7) Release as used stock |
| Alternative flows | (A1) A declined handset is returned with evidence |
| Exceptions | (E1) The unit stays blocked if acquisition or clearance evidence is incomplete |
| Document statuses | trade_offers: draft → accepted → settled; draft → declined; draft → expired |
| Approval gates | The unit stays blocked if acquisition or clearance evidence is incomplete |
| Database changes | intakes, appraisals, trade_offers, acquisitions, store_credits |
| Operational and financial effect | A USD 100 credit applied to a separate USD 399 sale leaves USD 299 due |
| Related functional requirements | FR-069, FR-097, FR-099, FR-101, FR-103 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | A USD 100 credit applied to a separate USD 399 sale leaves USD 299 due. The unit stays blocked if acquisition or clearance evidence is incomplete. |

### 13.13 WF-13 Complete a paid repair

| Element | Specification |
| --- | --- |
| Actors | Service coordinator, technician, cashier |
| Preconditions | Customer handset and charger are recorded |
| Trigger | Customer authorizes a repair |
| Main flow | (1) Document condition and requested work (2) Quote parts and labor (3) Capture approval (4) Issue parts (5) Perform quality check (6) Take payment (7) Verify collection and release |
| Alternative flows | (A1) Request renewed approval for revised work |
| Exceptions | (E1) Missing customer authorization or an unpaid amount blocks ordinary release |
| Document statuses | jobs: received → estimated → approved → working → ready → delivered; estimated → declined |
| Approval gates | Missing customer authorization or an unpaid amount blocks ordinary release |
| Database changes | jobs, estimates, part_issues, job_events |
| Operational and financial effect | USD 30 parts plus USD 15 labor yields USD 45; the device stays customer property |
| Related functional requirements | FR-105, FR-107, FR-109, FR-111 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | USD 30 parts plus USD 15 labor yields USD 45; the device stays customer property. Missing customer authorization or an unpaid amount blocks ordinary release. |

### 13.14 WF-14 Run a blind stocktake

| Element | Specification |
| --- | --- |
| Actors | Inventory auditor, supervisor |
| Preconditions | Store has a frozen snapshot and assigned independent counter |
| Trigger | A location count opens |
| Main flow | (1) Scan each device once (2) Count accessory quantities (3) Reconcile mismatches (4) Perform independent recount (5) Approve linked corrections (6) Reopen location |
| Alternative flows | (A1) A wrong-store device triggers location investigation |
| Exceptions | (E1) One phone scanned using both IMEIs is still one piece |
| Document statuses | counts: planned → frozen → counted → reviewed → closed |
| Approval gates | One phone scanned using both IMEIs is still one piece |
| Database changes | counts, observations, discrepancies, adjustments |
| Operational and financial effect | The final adjustment affects only approved variances |
| Related functional requirements | FR-113, FR-115, FR-117, FR-119 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | The final adjustment affects only approved variances. One phone scanned using both IMEIs is still one piece. |

### 13.15 WF-15 Close and reconcile the drawer

| Element | Specification |
| --- | --- |
| Actors | Cashier, supervisor, finance officer |
| Preconditions | All active electronic tenders have recorded outcomes |
| Trigger | End of trading shift |
| Main flow | (1) Freeze till entry (2) Count currencies separately (3) Compute expected drawer (4) Review discrepancies (5) Approve close (6) Export balanced events |
| Alternative flows | (A1) Carry an uncertain provider amount to a named reconciliation case |
| Exceptions | (E1) Unapproved shortages remain visible and block final sign-off |
| Document statuses | shifts: open → counted → closed |
| Approval gates | Unapproved shortages remain visible and block final sign-off |
| Database changes | shifts, cash_entries, closings, journals |
| Operational and financial effect | USD 139 expected and USD 138 counted give a USD 1 shortage |
| Related functional requirements | FR-121, FR-123, FR-125, FR-127 |
| Audit requirements | Retain the source document, branch, user, decision time and operation key for each transition. |
| Acceptance criteria | USD 139 expected and USD 138 counted give a USD 1 shortage. Unapproved shortages remain visible and block final sign-off. |

# 14. User Interface Requirements

The localized application uses Next.js, TypeScript, Tailwind CSS and shadcn/ui. Every screen in this section maps to authorized backend endpoints (Section 14.4); controls for actions the user is not permitted to perform are hidden, and the backend enforces the same permissions.

### 14.1 Navigation and scan behavior

Show outlet, register, employee, basket, current amount and payment status throughout checkout. A SKU scan selects the model or quantity. An equipment scan resolves the exact unit. When an alternate IMEI identifies a unit already present, highlight that line without appending another item. A service intake opens with a customer-property label and distinct custody number.

- Stores and access control > Outlets: Stores and access control > Outlets (UI-IAM-01)

- Stores and access control > Terminals: Stores and access control > Terminals (UI-IAM-02)

- Stores and access control > Users: Stores and access control > Users (UI-IAM-03)

- Stores and access control > Grants: Stores and access control > Grants (UI-IAM-04)

- Products and compatibility > Models: Products and compatibility > Models (UI-CAT-01)

- Products and compatibility > Skus: Products and compatibility > Skus (UI-CAT-02)

- Products and compatibility > Barcodes: Products and compatibility > Barcodes (UI-CAT-03)

- Products and compatibility > Compatibility: Products and compatibility > Compatibility (UI-CAT-04)

- Devices and identifiers > Devices: Devices and identifiers > Devices (UI-DEV-01)

- Devices and identifiers > Identifiers: Devices and identifiers > Identifiers (UI-DEV-02)

- Devices and identifiers > Condition checks: Devices and identifiers > Condition checks (UI-DEV-03)

- Devices and identifiers > Device events: Devices and identifiers > Device events (UI-DEV-04)

- Suppliers and receiving > Suppliers: Suppliers and receiving > Suppliers (UI-PUR-01)

- Suppliers and receiving > Purchase orders: Suppliers and receiving > Purchase orders (UI-PUR-02)

- Suppliers and receiving > Receipts: Suppliers and receiving > Receipts (UI-PUR-03)

- Suppliers and receiving > Receipt lines: Suppliers and receiving > Receipt lines (UI-PUR-04)

- Inventory and transfers > Locations: Inventory and transfers > Locations (UI-INV-01)

- Inventory and transfers > Balances: Inventory and transfers > Balances (UI-INV-02)

- Inventory and transfers > Movements: Inventory and transfers > Movements (UI-INV-03)

- Inventory and transfers > Transfers: Inventory and transfers > Transfers (UI-INV-04)

- Prices and bundles > Prices: Prices and bundles > Prices (UI-PRC-01)

- Prices and bundles > Bundles: Prices and bundles > Bundles (UI-PRC-02)

- Prices and bundles > Promotions: Prices and bundles > Promotions (UI-PRC-03)

- Prices and bundles > Overrides: Prices and bundles > Overrides (UI-PRC-04)

- Counter sales and invoices > Carts: Counter sales and invoices > Carts (UI-POS-01)

- Counter sales and invoices > Cart lines: Counter sales and invoices > Cart lines (UI-POS-02)

- Counter sales and invoices > Sales: Counter sales and invoices > Sales (UI-POS-03)

- Counter sales and invoices > Sale lines: Counter sales and invoices > Sale lines (UI-POS-04)

- Payments and credit balances > Tenders: Payments and credit balances > Tenders (UI-PAY-01)

- Payments and credit balances > Provider events: Payments and credit balances > Provider events (UI-PAY-02)

- Payments and credit balances > Fx rates: Payments and credit balances > Fx rates (UI-PAY-03)

- Payments and credit balances > Store credits: Payments and credit balances > Store credits (UI-PAY-04)

- Customers and reservations > Customers: Customers and reservations > Customers (UI-CRM-01)

- Customers and reservations > Consents: Customers and reservations > Consents (UI-CRM-02)

- Customers and reservations > Reservations: Customers and reservations > Reservations (UI-CRM-03)

- Customers and reservations > Deposits: Customers and reservations > Deposits (UI-CRM-04)

- Warranty and supplier claims > Policies: Warranty and supplier claims > Policies (UI-WAR-01)

- Warranty and supplier claims > Entitlements: Warranty and supplier claims > Entitlements (UI-WAR-02)

- Warranty and supplier claims > Claims: Warranty and supplier claims > Claims (UI-WAR-03)

- Warranty and supplier claims > Supplier cases: Warranty and supplier claims > Supplier cases (UI-WAR-04)

- Returns and exchanges > Returns: Returns and exchanges > Returns (UI-RET-01)

- Returns and exchanges > Inspections: Returns and exchanges > Inspections (UI-RET-02)

- Returns and exchanges > Refunds: Returns and exchanges > Refunds (UI-RET-03)

- Returns and exchanges > Exchanges: Returns and exchanges > Exchanges (UI-RET-04)

- Trade-ins and used merchandise > Intakes: Trade-ins and used merchandise > Intakes (UI-TRD-01)

- Trade-ins and used merchandise > Appraisals: Trade-ins and used merchandise > Appraisals (UI-TRD-02)

- Trade-ins and used merchandise > Trade offers: Trade-ins and used merchandise > Trade offers (UI-TRD-03)

- Trade-ins and used merchandise > Acquisitions: Trade-ins and used merchandise > Acquisitions (UI-TRD-04)

- Repair desk and parts > Jobs: Repair desk and parts > Jobs (UI-REP-01)

- Repair desk and parts > Estimates: Repair desk and parts > Estimates (UI-REP-02)

- Repair desk and parts > Part issues: Repair desk and parts > Part issues (UI-REP-03)

- Repair desk and parts > Job events: Repair desk and parts > Job events (UI-REP-04)

- Stocktake and loss review > Counts: Stocktake and loss review > Counts (UI-CNT-01)

- Stocktake and loss review > Observations: Stocktake and loss review > Observations (UI-CNT-02)

- Stocktake and loss review > Discrepancies: Stocktake and loss review > Discrepancies (UI-CNT-03)

- Stocktake and loss review > Adjustments: Stocktake and loss review > Adjustments (UI-CNT-04)

- Daily finance and accounting > Shifts: Daily finance and accounting > Shifts (UI-FIN-01)

- Daily finance and accounting > Cash entries: Daily finance and accounting > Cash entries (UI-FIN-02)

- Daily finance and accounting > Closings: Daily finance and accounting > Closings (UI-FIN-03)

- Daily finance and accounting > Journals: Daily finance and accounting > Journals (UI-FIN-04)

- Reporting and governance > Report runs: Reporting and governance > Report runs (UI-RPT-01)

- Reporting and governance > Audit events: Reporting and governance > Audit events (UI-RPT-02)

- Reporting and governance > Imports: Reporting and governance > Imports (UI-RPT-03)

- Reporting and governance > Documents: Reporting and governance > Documents (UI-RPT-04)

- Counter sales and invoices > Counter checkout: Counter sales and invoices > Counter checkout (UI-POS-05)

- Devices and identifiers > Unit history: Devices and identifiers > Unit history (UI-DEV-05)

- Warranty and supplier claims > Coverage review: Warranty and supplier claims > Coverage review (UI-WAR-05)

- Trade-ins and used merchandise > Trade-in settlement: Trade-ins and used merchandise > Trade-in settlement (UI-TRD-05)

- Repair desk and parts > Service collection: Repair desk and parts > Service collection (UI-REP-05)

- Daily finance and accounting > Shift review: Daily finance and accounting > Shift review (UI-FIN-05)

Application navigation map (top-level sidebar groups)

Representative wireframes. The wireframes below are low-fidelity layouts for key screens; final visual design follows the component library and ICT BMC branding.

Wireframe — Device intake (UI-DEV-01)

Wireframe — Find a device (UI-DEV-02)

Wireframe — Receive distributor stock (UI-PUR-03)

Wireframe — Available stock (UI-INV-02)

Wireframe — Counter checkout (UI-POS-03)

Wireframe — Split payment (UI-PAY-01)

Wireframe — Preorder balance (UI-CRM-03)

Wireframe — Warranty lookup (UI-WAR-02)

Wireframe — Supplier return (UI-WAR-04)

Wireframe — Return inspection (UI-RET-01)

Wireframe — Used-device appraisal (UI-TRD-03)

Wireframe — Service desk (UI-REP-01)

Wireframe — Cash reconciliation (UI-FIN-03)

### 14.2 Module-by-Module UI Specifications

#### 14.2.1 M01 Stores and access control

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| UI-IAM-01 | Stores and access control > Outlets | /iam/outlets | Assign each retail outlet a distinct code within its merchant. | List and record detail. Show code, display name, zone, base currency. | Filter, Inspect, activate, retire | iam.outlets: API-IAM-001–007 |
| UI-IAM-02 | Stores and access control > Terminals | /iam/terminals | Bind a register to its authorized store and drawer profile. | List and record detail. Show outlet id, register no, printer profile, active. | Filter, Inspect, pair, revoke | iam.terminals: API-IAM-008–014 |
| UI-IAM-03 | Stores and access control > Users | /iam/users | Revoke active sessions when a staff account is disabled. | List and record detail. Show login name, active, mfa enabled. | Filter, Inspect, disable | iam.users: API-IAM-015–020 |
| UI-IAM-04 | Stores and access control > Grants | /iam/grants | Restrict access by store, duty and effective dates. | List and record detail. Show user id, outlet id, role code, expires at. | Filter, Inspect, assign, revoke | iam.grants: API-IAM-021–027 |

#### 14.2.2 M02 Products and compatibility

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| UI-CAT-01 | Products and compatibility > Models | /cat/models | Maintain one model identity with its manufacturer and product family. | List and record detail. Show brand, model code, category, name en, name km. | Filter, Inspect, publish, retire | cat.models: API-CAT-001–007 |
| UI-CAT-02 | Products and compatibility > Skus | /cat/skus | Configure tracking as IMEI, manufacturer serial or quantity by SKU. | List and record detail. Show model id, sku, storage size, colour, region, tracking mode. | Filter, Inspect, activate | cat.skus: API-CAT-008–013 |
| UI-CAT-03 | Products and compatibility > Barcodes | /cat/barcodes | Resolve a product barcode to one active SKU and pack size. | List and record detail. Show sku id, barcode, package units. | Filter, Inspect, assign, retire | cat.barcodes: API-CAT-014–020 |
| UI-CAT-04 | Products and compatibility > Compatibility | /cat/compatibility | Maintain reviewed accessory-to-device compatibility records. | List and record detail. Show accessory id, model id, fit code, note. | Filter, Inspect, approve | cat.compatibility: API-CAT-021–026 |

#### 14.2.3 M03 Devices and identifiers

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| UI-DEV-01 | Devices and identifiers > Devices | /dev/devices | Assign one immutable internal identity per physical device. | List and record detail. Show sku id, unit code, owner kind, condition grade, cost, status code. | Filter, Inspect, register, quarantine | dev.devices: API-DEV-001–005 |
| UI-DEV-02 | Devices and identifiers > Identifiers | /dev/identifiers | Capture identifier values as text and validate their type-specific format. | List and record detail. Show device id, kind, normalized value, slot no, active, reviewed by. | Filter, Inspect, bind, retire | dev.identifiers: API-DEV-006–012 |
| UI-DEV-03 | Devices and identifiers > Condition checks | /dev/condition-checks | Record physical condition, included accessories and inspection evidence before resale. | List and record detail. Show device id, grade, checklist, inspector id, checked at. | Filter, Inspect, record, approve | dev.condition_checks: API-DEV-013–017 |
| UI-DEV-04 | Devices and identifiers > Device events | /dev/device-events | Trace a physical unit across receipt, movement, sale, return and replacement. | List and record detail. Show device id, event type, source ref, actor id, occurred at, previous state. | Filter, Inspect, record | dev.device_events: API-DEV-018–020 |
| UI-DEV-05 | Devices and identifiers > Unit history | /dev/workspace | Unit history across linked records. | Outlet, employee, source document, amount or quantity, current state and authorized actions. | Review source, confirm action and reconcile result | dev.devices: API-DEV-001–005; dev.identifiers: API-DEV-006–012; dev.device_events: API-DEV-018–020 |

#### 14.2.4 M04 Suppliers and receiving

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| UI-PUR-01 | Suppliers and receiving > Suppliers | /pur/suppliers | Allow purchasing only from approved suppliers. | List and record detail. Show supplier code, trading name, currency, approved. | Filter, Inspect, approve, suspend | pur.suppliers: API-PUR-001–007 |
| UI-PUR-02 | Suppliers and receiving > Purchase orders | /pur/purchase-orders | Approve quantity, SKU and cost before a standard receipt. | List and record detail. Show supplier id, currency, ordered lines, total. | Filter, Inspect, submit, approve, close | pur.purchase_orders: API-PUR-008–015 |
| UI-PUR-03 | Suppliers and receiving > Receipts | /pur/receipts | Deduplicate a supplier delivery by merchant, supplier and source reference. | List and record detail. Show purchase id, delivery ref, received by, received at, supplier id. | Filter, Inspect, post, reverse | pur.receipts: API-PUR-016–022 |
| UI-PUR-04 | Suppliers and receiving > Receipt lines | /pur/receipt-lines | Reconcile unique device count with accepted serialized quantity. | List and record detail. Show receipt id, sku id, device id, quantity, landed cost, supplier serial ref. | Filter, Inspect, inspect | pur.receipt_lines: API-PUR-023–028 |

#### 14.2.5 M05 Inventory and transfers

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| UI-INV-01 | Inventory and transfers > Locations | /inv/locations | Separate display stock, back room, demo units, returns and workshop custody. | List and record detail. Show outlet id, label, purpose, sellable. | Filter, Inspect, activate | inv.locations: API-INV-001–006 |
| UI-INV-02 | Inventory and transfers > Balances | /inv/balances | Reserve specific devices and finite accessory quantities atomically. | List and record detail. Show location id, sku id, device id, on hand, reserved, claim ref. | Filter, Inspect, reserve, release | inv.balances: API-INV-007–011 |
| UI-INV-03 | Inventory and transfers > Movements | /inv/movements | Append linked stock events for every custody change. | List and record detail. Show sku id, device id, from id, to id, quantity, event ref. | Filter, Inspect, reverse | inv.movements: API-INV-012–014 |
| UI-INV-04 | Inventory and transfers > Transfers | /inv/transfers | Retain per-device transit custody between stores. | List and record detail. Show origin id, target id, manifest, dispatched by, received by. | Filter, Inspect, dispatch, receive, dispute | inv.transfers: API-INV-015–022 |

#### 14.2.6 M06 Prices and bundles

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| UI-PRC-01 | Prices and bundles > Prices | /prc/prices | Resolve the active price by variant, channel, currency and store. | List and record detail. Show sku id, outlet id, channel, currency, amount, effective at. | Filter, Inspect, publish | prc.prices: API-PRC-001–006 |
| UI-PRC-02 | Prices and bundles > Bundles | /prc/bundles | Validate component availability before reserving a complete bundle. | List and record detail. Show code, contents, amount, allocation basis, currency. | Filter, Inspect, activate | prc.bundles: API-PRC-007–012 |
| UI-PRC-03 | Prices and bundles > Promotions | /prc/promotions | Apply eligible promotions once under the configured stacking rule. | List and record detail. Show code, criteria, discount, starts at, ends at. | Filter, Inspect, activate, pause | prc.promotions: API-PRC-013–019 |
| UI-PRC-04 | Prices and bundles > Overrides | /prc/overrides | Require independent review for restricted price changes. | List and record detail. Show sku id, requested by, approved by, old amount, new amount, reason. | Filter, Inspect, approve, reject | prc.overrides: API-PRC-020–026 |

#### 14.2.7 M07 Counter sales and invoices

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| UI-POS-01 | Counter sales and invoices > Carts | /pos/carts | Hold a mixed basket with named devices and quantity accessories. | List and record detail. Show terminal id, customer id, channel, expires at, currency, customer ref. | Filter, Inspect, open, hold, resume | pos.carts: API-POS-001–006 |
| UI-POS-02 | Counter sales and invoices > Cart lines | /pos/cart-lines | Resolve an IMEI or serial to its eligible SKU, condition and location. | List and record detail. Show cart id, sku id, device id, quantity, unit price, promotion id. | Filter, Inspect, scan, remove | pos.cart_lines: API-POS-007–011 |
| UI-POS-03 | Counter sales and invoices > Sales | /pos/sales | Commit paid sale, device ownership, inventory cost, warranty and receipt job atomically. | List and record detail. Show cart id, shift id, currency, subtotal, discount, tax. | Filter, Inspect, post, void | pos.sales: API-POS-012–018 |
| UI-POS-04 | Counter sales and invoices > Sale lines | /pos/sale-lines | Freeze sold serial, accessory allocation, coverage and actual historical cost on each line. | List and record detail. Show sale id, sku id, device id, quantity, net, cost. | Filter, Inspect, reprint | pos.sale_lines: API-POS-019–022 |
| UI-POS-05 | Counter sales and invoices > Counter checkout | /pos/workspace | Counter checkout across linked records. | Outlet, employee, source document, amount or quantity, current state and authorized actions. | Review source, confirm action and reconcile result | pos.carts: API-POS-001–006; pos.cart_lines: API-POS-007–011; pos.sales: API-POS-012–018; pay.tenders: API-PAY-001–007 |

#### 14.2.8 M08 Payments and credit balances

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| UI-PAY-01 | Payments and credit balances > Tenders | /pay/tenders | Allow split tender against the exact outstanding balance. | List and record detail. Show sale id, method, currency, received, applied, change amount. | Filter, Inspect, authorize, post | pay.tenders: API-PAY-001–007 |
| UI-PAY-02 | Payments and credit balances > Provider events | /pay/provider-events | Verify merchant, amount, currency and event identity before applying remote funds. | List and record detail. Show tender id, provider ref, event key, currency, amount, outcome. | Filter, Inspect, ingest, reconcile | pay.provider_events: API-PAY-008–011 |
| UI-PAY-03 | Payments and credit balances > Fx rates | /pay/fx-rates | Snapshot conversion direction, date and rate per tender. | List and record detail. Show source currency, target currency, rate, effective at. | Filter, Inspect, publish | pay.fx_rates: API-PAY-012–017 |
| UI-PAY-04 | Payments and credit balances > Store credits | /pay/store-credits | Issue a customer-bound credit only from an authorized business event. | List and record detail. Show customer id, source ref, amount, currency, remaining, operation key. | Filter, Inspect, issue, apply | pay.store_credits: API-PAY-018–024 |

#### 14.2.9 M09 Customers and reservations

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| UI-CRM-01 | Customers and reservations > Customers | /crm/customers | Support identified and walk-in customers under the configured sale policy. | List and record detail. Show customer no, display name, phone, locale. | Filter, Inspect, register, merge | crm.customers: API-CRM-001–005 |
| UI-CRM-02 | Customers and reservations > Consents | /crm/consents | Keep service updates separate from marketing choices. | List and record detail. Show customer id, purpose, channel, allowed, changed at. | Filter, Inspect, withdraw | crm.consents: API-CRM-006–011 |
| UI-CRM-03 | Customers and reservations > Reservations | /crm/reservations | Distinguish a preorder request from a reserved physical unit. | List and record detail. Show customer id, sku id, device id, expires at, promised price, policy snapshot. | Filter, Inspect, activate, convert, cancel | crm.reservations: API-CRM-012–019 |
| UI-CRM-04 | Customers and reservations > Deposits | /crm/deposits | Keep preorder funds as a customer liability until application or return. | List and record detail. Show reservation id, amount, currency, event ref, entry type. | Filter, Inspect, apply, refund | crm.deposits: API-CRM-020–024 |

#### 14.2.10 M10 Warranty and supplier claims

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| UI-WAR-01 | Warranty and supplier claims > Policies | /war/policies | Version manufacturer and store coverage independently. | List and record detail. Show sku id, provider type, duration months, coverage, version. | Filter, Inspect, publish, retire | war.policies: API-WAR-001–007 |
| UI-WAR-02 | Warranty and supplier claims > Entitlements | /war/entitlements | Bind warranty evidence to the actual sold unit and invoice. | List and record detail. Show sale line id, device id, policy id, starts on, ends before, predecessor id. | Filter, Inspect, activate, supersede | war.entitlements: API-WAR-008–014 |
| UI-WAR-03 | Warranty and supplier claims > Claims | /war/claims | Record coverage review separately from automatic date eligibility. | List and record detail. Show entitlement id, symptom text, decision code, reviewer id. | Filter, Inspect, submit, decide, close | war.claims: API-WAR-015–022 |
| UI-WAR-04 | Warranty and supplier claims > Supplier cases | /war/supplier-cases | Track supplier return authorization, custody and outcome by device. | List and record detail. Show claim id, supplier id, case ref, shipped at, outcome code, replacement id. | Filter, Inspect, dispatch, receive, reconcile | war.supplier_cases: API-WAR-023–030 |
| UI-WAR-05 | Warranty and supplier claims > Coverage review | /war/workspace | Coverage review across linked records. | Outlet, employee, source document, amount or quantity, current state and authorized actions. | Review source, confirm action and reconcile result | war.entitlements: API-WAR-008–014; war.claims: API-WAR-015–022; war.supplier_cases: API-WAR-023–030 |

#### 14.2.11 M11 Returns and exchanges

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| UI-RET-01 | Returns and exchanges > Returns | /ret/returns | Check returned device identity against the sold line and entitlement. | List and record detail. Show sale line id, device id, quantity, reason, requested by, approved by. | Filter, Inspect, approve, reject | ret.returns: API-RET-001–007 |
| UI-RET-02 | Returns and exchanges > Inspections | /ret/inspections | Quarantine returned products pending inspection and disposition. | List and record detail. Show return id, grade, accessories, inspected by, disposition. | Filter, Inspect, inspect, release | ret.inspections: API-RET-008–014 |
| UI-RET-03 | Returns and exchanges > Refunds | /ret/refunds | Cap a component refund at the approved original allocation less prior credits. | List and record detail. Show return id, tender id, amount, currency, operation key, approved by. | Filter, Inspect, submit, reconcile | ret.refunds: API-RET-015–021 |
| UI-RET-04 | Returns and exchanges > Exchanges | /ret/exchanges | Secure the replacement unit before releasing a customer entitlement. | List and record detail. Show return id, replacement id, new sale id, difference. | Filter, Inspect, commit, abort | ret.exchanges: API-RET-022–028 |

#### 14.2.12 M12 Trade-ins and used merchandise

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| UI-TRD-01 | Trade-ins and used merchandise > Intakes | /trd/intakes | Record temporary custody and customer authorization before appraisal. | List and record detail. Show customer id, device id, owner statement ref, intake note. | Filter, Inspect, acknowledge, release | trd.intakes: API-TRD-001–007 |
| UI-TRD-02 | Trade-ins and used merchandise > Appraisals | /trd/appraisals | Require recorded condition and ownership-review outcomes before an offer. | List and record detail. Show intake id, examiner id, condition grade, checklist, proposed value. | Filter, Inspect, record, approve | trd.appraisals: API-TRD-008–012 |
| UI-TRD-03 | Trade-ins and used merchandise > Trade offers | /trd/trade-offers | Require customer acceptance of the exact offer and its validity period. | List and record detail. Show appraisal id, amount, currency, expires at, decision ref, approved by. | Filter, Inspect, accept, decline | trd.trade_offers: API-TRD-013–019 |
| UI-TRD-04 | Trade-ins and used merchandise > Acquisitions | /trd/acquisitions | Acquire the accepted used unit once with its own carrying cost. | List and record detail. Show offer id, device id, settlement ref, release evidence, cost, release approved by. | Filter, Inspect, post, release | trd.acquisitions: API-TRD-020–026 |
| UI-TRD-05 | Trade-ins and used merchandise > Trade-in settlement | /trd/workspace | Trade-in settlement across linked records. | Outlet, employee, source document, amount or quantity, current state and authorized actions. | Review source, confirm action and reconcile result | trd.intakes: API-TRD-001–007; trd.appraisals: API-TRD-008–012; trd.trade_offers: API-TRD-013–019; trd.acquisitions: API-TRD-020–026 |

#### 14.2.13 M13 Repair desk and parts

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| UI-REP-01 | Repair desk and parts > Jobs | /rep/jobs | Issue a repair acknowledgment naming the correct device and accessories. | List and record detail. Show customer id, device id, fault note, accessories, due at, custody list. | Filter, Inspect, receive, deliver | rep.jobs: API-REP-001–007 |
| UI-REP-02 | Repair desk and parts > Estimates | /rep/estimates | Preserve customer acceptance against a particular estimate revision. | List and record detail. Show job id, revision, parts, labor, decision ref. | Filter, Inspect, approve, revise | rep.estimates: API-REP-008–014 |
| UI-REP-03 | Repair desk and parts > Part issues | /rep/part-issues | Issue components from available shop stock to an authorized service job. | List and record detail. Show job id, sku id, quantity, cost, source ref. | Filter, Inspect, issue, return | rep.part_issues: API-REP-015–019 |
| UI-REP-04 | Repair desk and parts > Job events | /rep/job-events | Track each intake, technician assignment, quality review and release. | List and record detail. Show job id, actor id, event code, occurred at, recipient ref, handover proof. | Filter, Inspect, record | rep.job_events: API-REP-020–022 |
| UI-REP-05 | Repair desk and parts > Service collection | /rep/workspace | Service collection across linked records. | Outlet, employee, source document, amount or quantity, current state and authorized actions. | Review source, confirm action and reconcile result | rep.jobs: API-REP-001–007; rep.estimates: API-REP-008–014; rep.job_events: API-REP-020–022 |

#### 14.2.14 M14 Stocktake and loss review

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| UI-CNT-01 | Stocktake and loss review > Counts | /cnt/counts | Freeze a selected location or reconcile movements to an explicit cutoff. | List and record detail. Show location id, cutoff at, scope type, owner id. | Filter, Inspect, freeze, close | cnt.counts: API-CNT-001–007 |
| UI-CNT-02 | Stocktake and loss review > Observations | /cnt/observations | Count a device once per pass regardless of identifier used. | List and record detail. Show count id, device id, sku id, quantity, pass no, observer id. | Filter, Inspect, scan, recount | cnt.observations: API-CNT-008–012 |
| UI-CNT-03 | Stocktake and loss review > Discrepancies | /cnt/discrepancies | Distinguish wrong location, missing stock, unidentified units and quantity differences. | List and record detail. Show count id, source ref, discrepancy type, expected, observed. | Filter, Inspect, investigate | cnt.discrepancies: API-CNT-013–018 |
| UI-CNT-04 | Stocktake and loss review > Adjustments | /cnt/adjustments | Require independent approval for inventory loss and corrections. | List and record detail. Show discrepancy id, requested by, approved by, reason, value delta. | Filter, Inspect, approve, post | cnt.adjustments: API-CNT-019–025 |

#### 14.2.15 M15 Daily finance and accounting

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| UI-FIN-01 | Daily finance and accounting > Shifts | /fin/shifts | Enforce one open drawer per register and currency. | List and record detail. Show terminal id, cashier id, currency, opening, opened at. | Filter, Inspect, start, close | fin.shifts: API-FIN-001–005 |
| UI-FIN-02 | Daily finance and accounting > Cash entries | /fin/cash-entries | Post cash receipts and authorized payouts as signed entries. | List and record detail. Show shift id, tender id, signed amount, reason code, event ref, reversal id. | Filter, Inspect, record, reverse | fin.cash_entries: API-FIN-006–009 |
| UI-FIN-03 | Daily finance and accounting > Closings | /fin/closings | Calculate variance as counted cash less expected cash. | List and record detail. Show shift id, counted, expected, variance, reviewed by. | Filter, Inspect, review | fin.closings: API-FIN-010–015 |
| UI-FIN-04 | Daily finance and accounting > Journals | /fin/journals | Export balanced sale and cost entries per event and currency. | List and record detail. Show source ref, account code, debit, credit, currency, posting date. | Filter, Inspect, export | fin.journals: API-FIN-016–018 |
| UI-FIN-05 | Daily finance and accounting > Shift review | /fin/workspace | Shift review across linked records. | Outlet, employee, source document, amount or quantity, current state and authorized actions. | Review source, confirm action and reconcile result | fin.shifts: API-FIN-001–005; fin.cash_entries: API-FIN-006–009; fin.closings: API-FIN-010–015 |

#### 14.2.16 M16 Reporting and governance

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| UI-RPT-01 | Reporting and governance > Report runs | /rpt/report-runs | Restrict reports to authorized outlets and field permissions. | List and record detail. Show requested by, report code, filters, cutoff at, output ref. | Filter, Inspect, run | rpt.report_runs: API-RPT-001–004 |
| UI-RPT-02 | Reporting and governance > Audit events | /rpt/audit-events | Record identity corrections, cost changes, approvals and warranty decisions. | List and record detail. Show actor ref, source ref, event type, occurred at, reason, before after. | Filter, Inspect, review | rpt.audit_events: API-RPT-005–007 |
| UI-RPT-03 | Reporting and governance > Imports | /rpt/imports | Validate phone identities, serials and accessory counts before legacy import. | List and record detail. Show source digest, batch type, row count, errors, mapping. | Filter, Inspect, validate, commit | rpt.imports: API-RPT-008–014 |
| UI-RPT-04 | Reporting and governance > Documents | /rpt/documents | Produce authorized receipts, warranty slips and repair acknowledgments from snapshots. | List and record detail. Show source ref, document type, locale, object key, digest, template revision. | Filter, Inspect, generate, download | rpt.documents: API-RPT-015–019 |

#### 14.2.17 Authentication

| Screen ID | Sidebar Screen | URL Route | Page Purpose | Layout, Table Columns and Forms | Search, Filters and Actions | API Mapping |
| --- | --- | --- | --- | --- | --- | --- |
| UI-AUT-01 | Login | /login | Authenticate staff and select an authorized branch. | Login, verification challenge, branch and register. | Sign in, verify, sign out | iam.auth: API-IAM-028–031 |

### 14.3 Screen Inventory and Application Sitemap

The application has 71 screens. Routes are prefixed by the locale (/en, /km). Detail routes follow /<list route>/[id] and creation routes /<list route>/new.

| Screen ID | Module | Sidebar path | Route |
| --- | --- | --- | --- |
| UI-IAM-01 | M01 Stores and access control | Stores and access control > Outlets | /iam/outlets |
| UI-IAM-02 | M01 Stores and access control | Stores and access control > Terminals | /iam/terminals |
| UI-IAM-03 | M01 Stores and access control | Stores and access control > Users | /iam/users |
| UI-IAM-04 | M01 Stores and access control | Stores and access control > Grants | /iam/grants |
| UI-CAT-01 | M02 Products and compatibility | Products and compatibility > Models | /cat/models |
| UI-CAT-02 | M02 Products and compatibility | Products and compatibility > Skus | /cat/skus |
| UI-CAT-03 | M02 Products and compatibility | Products and compatibility > Barcodes | /cat/barcodes |
| UI-CAT-04 | M02 Products and compatibility | Products and compatibility > Compatibility | /cat/compatibility |
| UI-DEV-01 | M03 Devices and identifiers | Devices and identifiers > Devices | /dev/devices |
| UI-DEV-02 | M03 Devices and identifiers | Devices and identifiers > Identifiers | /dev/identifiers |
| UI-DEV-03 | M03 Devices and identifiers | Devices and identifiers > Condition checks | /dev/condition-checks |

14.3 Screen Inventory and Application Sitemap

| Screen ID | Module | Sidebar path | Route |
| --- | --- | --- | --- |
| UI-DEV-04 | M03 Devices and identifiers | Devices and identifiers > Device events | /dev/device-events |
| UI-PUR-01 | M04 Suppliers and receiving | Suppliers and receiving > Suppliers | /pur/suppliers |
| UI-PUR-02 | M04 Suppliers and receiving | Suppliers and receiving > Purchase orders | /pur/purchase-orders |
| UI-PUR-03 | M04 Suppliers and receiving | Suppliers and receiving > Receipts | /pur/receipts |
| UI-PUR-04 | M04 Suppliers and receiving | Suppliers and receiving > Receipt lines | /pur/receipt-lines |
| UI-INV-01 | M05 Inventory and transfers | Inventory and transfers > Locations | /inv/locations |
| UI-INV-02 | M05 Inventory and transfers | Inventory and transfers > Balances | /inv/balances |
| UI-INV-03 | M05 Inventory and transfers | Inventory and transfers > Movements | /inv/movements |
| UI-INV-04 | M05 Inventory and transfers | Inventory and transfers > Transfers | /inv/transfers |
| UI-PRC-01 | M06 Prices and bundles | Prices and bundles > Prices | /prc/prices |
| UI-PRC-02 | M06 Prices and bundles | Prices and bundles > Bundles | /prc/bundles |
| UI-PRC-03 | M06 Prices and bundles | Prices and bundles > Promotions | /prc/promotions |
| UI-PRC-04 | M06 Prices and bundles | Prices and bundles > Overrides | /prc/overrides |
| UI-POS-01 | M07 Counter sales and invoices | Counter sales and invoices > Carts | /pos/carts |
| UI-POS-02 | M07 Counter sales and invoices | Counter sales and invoices > Cart lines | /pos/cart-lines |
| UI-POS-03 | M07 Counter sales and invoices | Counter sales and invoices > Sales | /pos/sales |
| UI-POS-04 | M07 Counter sales and invoices | Counter sales and invoices > Sale lines | /pos/sale-lines |

14.3 Screen Inventory and Application Sitemap

| Screen ID | Module | Sidebar path | Route |
| --- | --- | --- | --- |
| UI-PAY-01 | M08 Payments and credit balances | Payments and credit balances > Tenders | /pay/tenders |
| UI-PAY-02 | M08 Payments and credit balances | Payments and credit balances > Provider events | /pay/provider-events |
| UI-PAY-03 | M08 Payments and credit balances | Payments and credit balances > Fx rates | /pay/fx-rates |
| UI-PAY-04 | M08 Payments and credit balances | Payments and credit balances > Store credits | /pay/store-credits |
| UI-CRM-01 | M09 Customers and reservations | Customers and reservations > Customers | /crm/customers |
| UI-CRM-02 | M09 Customers and reservations | Customers and reservations > Consents | /crm/consents |
| UI-CRM-03 | M09 Customers and reservations | Customers and reservations > Reservations | /crm/reservations |
| UI-CRM-04 | M09 Customers and reservations | Customers and reservations > Deposits | /crm/deposits |
| UI-WAR-01 | M10 Warranty and supplier claims | Warranty and supplier claims > Policies | /war/policies |
| UI-WAR-02 | M10 Warranty and supplier claims | Warranty and supplier claims > Entitlements | /war/entitlements |
| UI-WAR-03 | M10 Warranty and supplier claims | Warranty and supplier claims > Claims | /war/claims |
| UI-WAR-04 | M10 Warranty and supplier claims | Warranty and supplier claims > Supplier cases | /war/supplier-cases |
| UI-RET-01 | M11 Returns and exchanges | Returns and exchanges > Returns | /ret/returns |
| UI-RET-02 | M11 Returns and exchanges | Returns and exchanges > Inspections | /ret/inspections |
| UI-RET-03 | M11 Returns and exchanges | Returns and exchanges > Refunds | /ret/refunds |
| UI-RET-04 | M11 Returns and exchanges | Returns and exchanges > Exchanges | /ret/exchanges |
| UI-TRD-01 | M12 Trade-ins and used merchandise | Trade-ins and used merchandise > Intakes | /trd/intakes |

14.3 Screen Inventory and Application Sitemap

| Screen ID | Module | Sidebar path | Route |
| --- | --- | --- | --- |
| UI-TRD-02 | M12 Trade-ins and used merchandise | Trade-ins and used merchandise > Appraisals | /trd/appraisals |
| UI-TRD-03 | M12 Trade-ins and used merchandise | Trade-ins and used merchandise > Trade offers | /trd/trade-offers |
| UI-TRD-04 | M12 Trade-ins and used merchandise | Trade-ins and used merchandise > Acquisitions | /trd/acquisitions |
| UI-REP-01 | M13 Repair desk and parts | Repair desk and parts > Jobs | /rep/jobs |
| UI-REP-02 | M13 Repair desk and parts | Repair desk and parts > Estimates | /rep/estimates |
| UI-REP-03 | M13 Repair desk and parts | Repair desk and parts > Part issues | /rep/part-issues |
| UI-REP-04 | M13 Repair desk and parts | Repair desk and parts > Job events | /rep/job-events |
| UI-CNT-01 | M14 Stocktake and loss review | Stocktake and loss review > Counts | /cnt/counts |
| UI-CNT-02 | M14 Stocktake and loss review | Stocktake and loss review > Observations | /cnt/observations |
| UI-CNT-03 | M14 Stocktake and loss review | Stocktake and loss review > Discrepancies | /cnt/discrepancies |
| UI-CNT-04 | M14 Stocktake and loss review | Stocktake and loss review > Adjustments | /cnt/adjustments |
| UI-FIN-01 | M15 Daily finance and accounting | Daily finance and accounting > Shifts | /fin/shifts |
| UI-FIN-02 | M15 Daily finance and accounting | Daily finance and accounting > Cash entries | /fin/cash-entries |
| UI-FIN-03 | M15 Daily finance and accounting | Daily finance and accounting > Closings | /fin/closings |
| UI-FIN-04 | M15 Daily finance and accounting | Daily finance and accounting > Journals | /fin/journals |
| UI-RPT-01 | M16 Reporting and governance | Reporting and governance > Report runs | /rpt/report-runs |
| UI-RPT-02 | M16 Reporting and governance | Reporting and governance > Audit events | /rpt/audit-events |

14.3 Screen Inventory and Application Sitemap

| Screen ID | Module | Sidebar path | Route |
| --- | --- | --- | --- |
| UI-RPT-03 | M16 Reporting and governance | Reporting and governance > Imports | /rpt/imports |
| UI-RPT-04 | M16 Reporting and governance | Reporting and governance > Documents | /rpt/documents |
| UI-AUT-01 | M01 Stores and access control | Login | /login |
| UI-POS-05 | M07 Counter sales and invoices | Counter sales and invoices > Counter checkout | /pos/workspace |
| UI-DEV-05 | M03 Devices and identifiers | Devices and identifiers > Unit history | /dev/workspace |
| UI-WAR-05 | M10 Warranty and supplier claims | Warranty and supplier claims > Coverage review | /war/workspace |
| UI-TRD-05 | M12 Trade-ins and used merchandise | Trade-ins and used merchandise > Trade-in settlement | /trd/workspace |
| UI-REP-05 | M13 Repair desk and parts | Repair desk and parts > Service collection | /rep/workspace |
| UI-FIN-05 | M15 Daily finance and accounting | Daily finance and accounting > Shift review | /fin/workspace |

### 14.4 UI and API Mapping

Every functional requirement that has a user interface is mapped to its screens; requirements without a screen are backend-only behaviours (listed in Appendix N). Each screen action invokes the endpoints listed for that screen in Section 14.2, and each endpoint carries the permission code shown in Section 15.

| Screen ID | Functional requirements implemented | Endpoints (count) |
| --- | --- | --- |
| UI-IAM-01 | FR-001, FR-002 | 7 |
| UI-IAM-02 | FR-003, FR-004 | 7 |
| UI-IAM-03 | FR-005, FR-006 | 6 |
| UI-IAM-04 | FR-007, FR-008 | 7 |

14.4 UI and API Mapping

| Screen ID | Functional requirements implemented | Endpoints (count) |
| --- | --- | --- |
| UI-CAT-01 | FR-009, FR-010 | 7 |
| UI-CAT-02 | FR-011, FR-012 | 6 |
| UI-CAT-03 | FR-013, FR-014 | 7 |
| UI-CAT-04 | FR-015, FR-016 | 6 |
| UI-DEV-01 | FR-017, FR-018, FR-025, FR-026 | 5 |
| UI-DEV-02 | FR-019, FR-020, FR-025, FR-026, FR-088 | 7 |
| UI-DEV-03 | FR-021, FR-022 | 5 |
| UI-DEV-04 | FR-023, FR-024 | 3 |
| UI-PUR-01 | FR-027, FR-028 | 7 |
| UI-PUR-02 | FR-029, FR-030 | 8 |
| UI-PUR-03 | FR-031, FR-032, FR-043 | 7 |
| UI-PUR-04 | FR-033, FR-034 | 6 |
| UI-INV-01 | FR-035, FR-036 | 6 |
| UI-INV-02 | FR-037, FR-038, FR-043, FR-044 | 5 |
| UI-INV-03 | FR-039, FR-040 | 3 |
| UI-INV-04 | FR-041, FR-042 | 8 |
| UI-PRC-01 | FR-045, FR-046 | 6 |

14.4 UI and API Mapping

| Screen ID | Functional requirements implemented | Endpoints (count) |
| --- | --- | --- |
| UI-PRC-02 | FR-047, FR-048 | 6 |
| UI-PRC-03 | FR-049, FR-050 | 7 |
| UI-PRC-04 | FR-051, FR-052 | 7 |
| UI-POS-01 | FR-053, FR-054 | 6 |
| UI-POS-02 | FR-055, FR-056 | 5 |
| UI-POS-03 | FR-057, FR-058, FR-061, FR-062 | 7 |
| UI-POS-04 | FR-059, FR-060, FR-061 | 4 |
| UI-PAY-01 | FR-063, FR-064 | 7 |
| UI-PAY-02 | FR-065, FR-066 | 4 |
| UI-PAY-03 | FR-067, FR-068 | 6 |
| UI-PAY-04 | FR-069, FR-070 | 7 |
| UI-CRM-01 | FR-071, FR-072 | 5 |
| UI-CRM-02 | FR-073, FR-074 | 6 |
| UI-CRM-03 | FR-075, FR-076 | 8 |
| UI-CRM-04 | FR-077, FR-078 | 5 |
| UI-WAR-01 | FR-079, FR-080 | 7 |
| UI-WAR-02 | FR-081, FR-082, FR-087 | 7 |

14.4 UI and API Mapping

| Screen ID | Functional requirements implemented | Endpoints (count) |
| --- | --- | --- |
| UI-WAR-03 | FR-083, FR-084, FR-088 | 8 |
| UI-WAR-04 | FR-085, FR-086, FR-087 | 8 |
| UI-RET-01 | FR-089, FR-090 | 7 |
| UI-RET-02 | FR-091, FR-092 | 7 |
| UI-RET-03 | FR-093, FR-094 | 7 |
| UI-RET-04 | FR-095, FR-096 | 7 |
| UI-TRD-01 | FR-097, FR-098 | 7 |
| UI-TRD-02 | FR-099, FR-100 | 5 |
| UI-TRD-03 | FR-101, FR-102 | 7 |
| UI-TRD-04 | FR-103, FR-104 | 7 |
| UI-REP-01 | FR-105, FR-106 | 7 |
| UI-REP-02 | FR-107, FR-108 | 7 |
| UI-REP-03 | FR-109, FR-110 | 5 |
| UI-REP-04 | FR-111, FR-112 | 3 |
| UI-CNT-01 | FR-113, FR-114 | 7 |
| UI-CNT-02 | FR-115, FR-116 | 5 |
| UI-CNT-03 | FR-117, FR-118 | 6 |

14.4 UI and API Mapping

| Screen ID | Functional requirements implemented | Endpoints (count) |
| --- | --- | --- |
| UI-CNT-04 | FR-119, FR-120 | 7 |
| UI-FIN-01 | FR-121, FR-122 | 5 |
| UI-FIN-02 | FR-123, FR-124 | 4 |
| UI-FIN-03 | FR-125, FR-126 | 6 |
| UI-FIN-04 | FR-127, FR-128 | 3 |
| UI-RPT-01 | FR-044, FR-129, FR-130 | 4 |
| UI-RPT-02 | FR-131, FR-132 | 3 |
| UI-RPT-03 | FR-133, FR-134 | 7 |
| UI-RPT-04 | FR-135, FR-136 | 5 |
| UI-AUT-01 | — | 4 |
| UI-POS-05 | FR-053, FR-054, FR-055, FR-056, FR-057, FR-058, FR-061, FR-062, FR-063, FR-064 | 25 |
| UI-DEV-05 | FR-017, FR-018, FR-019, FR-020, FR-023, FR-024, FR-025, FR-026, FR-088 | 15 |
| UI-WAR-05 | FR-081, FR-082, FR-083, FR-084, FR-085, FR-086, FR-087, FR-088 | 23 |
| UI-TRD-05 | FR-097, FR-098, FR-099, FR-100, FR-101, FR-102, FR-103, FR-104 | 26 |
| UI-REP-05 | FR-105, FR-106, FR-107, FR-108, FR-111, FR-112 | 17 |
| UI-FIN-05 | FR-121, FR-122, FR-123, FR-124, FR-125, FR-126 | 15 |

# 15. API Specifications

### 15.1 Contract conventions

All actions use scoped JSON resources beneath /api/v1. Require row_version for mutable records and a stable Idempotency-Key on financial, inventory and custody operations. Identical retries return the first result. A changed payload using that key returns 409. List responses use bounded pagination and enforce the same cost and identity masking as detail views.

### 15.1.1 Device lookup

Resolve scanned text under the authorized tenant and appropriate identifier namespace. Preserve source formatting separately from the comparison key. Return the internal unit ID, SKU, sale state, authorized custody detail and masked alternate references. If conflicting records exist, return a review state without reserving the item. An internal ID or barcode alone never authorizes a warranty release.

### 15.2 M01 Stores and access control Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-IAM-001 | GET | /api/v1/outlets | List outlets (paged, filtered, sorted, scoped). | iam.outlets:V | Query: page, page_size, sort, filter, q → 200 Page[OutletListItem]; 401/403/422. |
| API-IAM-002 | POST | /api/v1/outlets | Create outlets (draft for documents). | iam.outlets:C | OutletCreate → 201 OutletRead; 409 DUPLICATE_*, 422. |
| API-IAM-003 | GET | /api/v1/outlets/{id} | Get one outlets with lines and links. | iam.outlets:V | → 200 OutletRead; 404. |
| API-IAM-004 | PATCH | /api/v1/outlets/{id} | Update outlets (draft/editable fields only). | iam.outlets:U | OutletUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-IAM-005 | POST | /api/v1/outlets/{id}/activate | Activate action on outlets. | iam.outlets:M | ActivateRequest (source ID, version where applicable, parameters) → 200 OutletRead; 409 INVALID_STATE, 422. |
| API-IAM-006 | POST | /api/v1/outlets/{id}/retire | Retire action on outlets. | iam.outlets:M | RetireRequest (source ID, version where applicable, parameters) → 200 OutletRead; 409 INVALID_STATE, 422. |
| API-IAM-007 | GET | /api/v1/outlets/{id}/history | Read-only view "history" of outlets. | iam.outlets:V | Query parameters → 200 HistoryResponse. |
| API-IAM-008 | GET | /api/v1/terminals | List terminals (paged, filtered, sorted, scoped). | iam.terminals:V | Query: page, page_size, sort, filter, q → 200 Page[TerminalListItem]; 401/403/422. |
| API-IAM-009 | POST | /api/v1/terminals | Create terminals (draft for documents). | iam.terminals:C | TerminalCreate → 201 TerminalRead; 409 DUPLICATE_*, 422. |
| API-IAM-010 | GET | /api/v1/terminals/{id} | Get one terminals with lines and links. | iam.terminals:V | → 200 TerminalRead; 404. |
| API-IAM-011 | PATCH | /api/v1/terminals/{id} | Update terminals (draft/editable fields only). | iam.terminals:U | TerminalUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-IAM-012 | POST | /api/v1/terminals/{id}/pair | Pair action on terminals. | iam.terminals:M | PairRequest (source ID, version where applicable, parameters) → 200 TerminalRead; 409 INVALID_STATE, 422. |
| API-IAM-013 | POST | /api/v1/terminals/{id}/revoke | Revoke action on terminals. | iam.terminals:M | RevokeRequest (source ID, version where applicable, reason) → 200 TerminalRead; 409 INVALID_STATE, 422. |

15.2 M01 Stores and access control Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-IAM-014 | GET | /api/v1/terminals/{id}/history | Read-only view "history" of terminals. | iam.terminals:V | Query parameters → 200 HistoryResponse. |
| API-IAM-015 | GET | /api/v1/users | List users (paged, filtered, sorted, scoped). | iam.users:V | Query: page, page_size, sort, filter, q → 200 Page[UserListItem]; 401/403/422. |
| API-IAM-016 | POST | /api/v1/users | Create users (draft for documents). | iam.users:C | UserCreate → 201 UserRead; 409 DUPLICATE_*, 422. |
| API-IAM-017 | GET | /api/v1/users/{id} | Get one users with lines and links. | iam.users:V | → 200 UserRead; 404. |
| API-IAM-018 | PATCH | /api/v1/users/{id} | Update users (draft/editable fields only). | iam.users:U | UserUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-IAM-019 | POST | /api/v1/users/{id}/disable | Disable action on users. | iam.users:M | DisableRequest (source ID, version where applicable, reason) → 200 UserRead; 409 INVALID_STATE, 422. |
| API-IAM-020 | GET | /api/v1/users/{id}/history | Read-only view "history" of users. | iam.users:V | Query parameters → 200 HistoryResponse. |
| API-IAM-021 | GET | /api/v1/grants | List grants (paged, filtered, sorted, scoped). | iam.grants:V | Query: page, page_size, sort, filter, q → 200 Page[GrantListItem]; 401/403/422. |
| API-IAM-022 | POST | /api/v1/grants | Create grants (draft for documents). | iam.grants:C | GrantCreate → 201 GrantRead; 409 DUPLICATE_*, 422. |
| API-IAM-023 | GET | /api/v1/grants/{id} | Get one grants with lines and links. | iam.grants:V | → 200 GrantRead; 404. |
| API-IAM-024 | PATCH | /api/v1/grants/{id} | Update grants (draft/editable fields only). | iam.grants:U | GrantUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-IAM-025 | POST | /api/v1/grants/{id}/assign | Assign action on grants. | iam.grants:M | AssignRequest (source ID, version where applicable, parameters) → 200 GrantRead; 409 INVALID_STATE, 422. |
| API-IAM-026 | POST | /api/v1/grants/{id}/revoke | Revoke action on grants. | iam.grants:M | RevokeRequest (source ID, version where applicable, reason) → 200 GrantRead; 409 INVALID_STATE, 422. |

15.2 M01 Stores and access control Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-IAM-027 | GET | /api/v1/grants/{id}/history | Read-only view "history" of grants. | iam.grants:V | Query parameters → 200 HistoryResponse. |
| API-IAM-028 | POST | /api/v1/auth/login | Login action on staff session. | Public (credential challenge) | LoginRequest (source ID, version where applicable, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |
| API-IAM-029 | POST | /api/v1/auth/challenge | Challenge action on staff session. | Public (credential challenge) | ChallengeRequest (source ID, version where applicable, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |
| API-IAM-030 | POST | /api/v1/auth/refresh | Refresh action on staff session. | Public (credential challenge) | RefreshRequest (source ID, version where applicable, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |
| API-IAM-031 | POST | /api/v1/auth/logout | Logout action on staff session. | Authenticated user (own data) | LogoutRequest (source ID, version where applicable, parameters) → 200 AuthRead; 409 INVALID_STATE, 422. |

### 15.3 M02 Products and compatibility Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-CAT-001 | GET | /api/v1/models | List models (paged, filtered, sorted, scoped). | cat.models:V | Query: page, page_size, sort, filter, q → 200 Page[ModelListItem]; 401/403/422. |
| API-CAT-002 | POST | /api/v1/models | Create models (draft for documents). | cat.models:C | ModelCreate → 201 ModelRead; 409 DUPLICATE_*, 422. |
| API-CAT-003 | GET | /api/v1/models/{id} | Get one models with lines and links. | cat.models:V | → 200 ModelRead; 404. |
| API-CAT-004 | PATCH | /api/v1/models/{id} | Update models (draft/editable fields only). | cat.models:U | ModelUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-CAT-005 | POST | /api/v1/models/{id}/publish | Publish action on models. | cat.models:M | PublishRequest (source ID, version where applicable, parameters) → 200 ModelRead; 409 INVALID_STATE, 422. |
| API-CAT-006 | POST | /api/v1/models/{id}/retire | Retire action on models. | cat.models:M | RetireRequest (source ID, version where applicable, parameters) → 200 ModelRead; 409 INVALID_STATE, 422. |
| API-CAT-007 | GET | /api/v1/models/{id}/history | Read-only view "history" of models. | cat.models:V | Query parameters → 200 HistoryResponse. |
| API-CAT-008 | GET | /api/v1/skus | List skus (paged, filtered, sorted, scoped). | cat.skus:V | Query: page, page_size, sort, filter, q → 200 Page[SkuListItem]; 401/403/422. |
| API-CAT-009 | POST | /api/v1/skus | Create skus (draft for documents). | cat.skus:C | SkuCreate → 201 SkuRead; 409 DUPLICATE_*, 422. |
| API-CAT-010 | GET | /api/v1/skus/{id} | Get one skus with lines and links. | cat.skus:V | → 200 SkuRead; 404. |
| API-CAT-011 | PATCH | /api/v1/skus/{id} | Update skus (draft/editable fields only). | cat.skus:U | SkuUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-CAT-012 | POST | /api/v1/skus/{id}/activate | Activate action on skus. | cat.skus:M | ActivateRequest (source ID, version where applicable, parameters) → 200 SkuRead; 409 INVALID_STATE, 422. |
| API-CAT-013 | GET | /api/v1/skus/{id}/history | Read-only view "history" of skus. | cat.skus:V | Query parameters → 200 HistoryResponse. |

15.3 M02 Products and compatibility Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-CAT-014 | GET | /api/v1/barcodes | List barcodes (paged, filtered, sorted, scoped). | cat.barcodes:V | Query: page, page_size, sort, filter, q → 200 Page[BarcodeListItem]; 401/403/422. |
| API-CAT-015 | POST | /api/v1/barcodes | Create barcodes (draft for documents). | cat.barcodes:C | BarcodeCreate → 201 BarcodeRead; 409 DUPLICATE_*, 422. |
| API-CAT-016 | GET | /api/v1/barcodes/{id} | Get one barcodes with lines and links. | cat.barcodes:V | → 200 BarcodeRead; 404. |
| API-CAT-017 | PATCH | /api/v1/barcodes/{id} | Update barcodes (draft/editable fields only). | cat.barcodes:U | BarcodeUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-CAT-018 | POST | /api/v1/barcodes/{id}/assign | Assign action on barcodes. | cat.barcodes:M | AssignRequest (source ID, version where applicable, parameters) → 200 BarcodeRead; 409 INVALID_STATE, 422. |
| API-CAT-019 | POST | /api/v1/barcodes/{id}/retire | Retire action on barcodes. | cat.barcodes:M | RetireRequest (source ID, version where applicable, parameters) → 200 BarcodeRead; 409 INVALID_STATE, 422. |
| API-CAT-020 | GET | /api/v1/barcodes/{id}/history | Read-only view "history" of barcodes. | cat.barcodes:V | Query parameters → 200 HistoryResponse. |
| API-CAT-021 | GET | /api/v1/compatibility | List compatibility (paged, filtered, sorted, scoped). | cat.compatibility:V | Query: page, page_size, sort, filter, q → 200 Page[CompatibilityListItem]; 401/403/422. |
| API-CAT-022 | POST | /api/v1/compatibility | Create compatibility (draft for documents). | cat.compatibility:C | CompatibilityCreate → 201 CompatibilityRead; 409 DUPLICATE_*, 422. |
| API-CAT-023 | GET | /api/v1/compatibility/{id} | Get one compatibility with lines and links. | cat.compatibility:V | → 200 CompatibilityRead; 404. |
| API-CAT-024 | PATCH | /api/v1/compatibility/{id} | Update compatibility (draft/editable fields only). | cat.compatibility:U | CompatibilityUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-CAT-025 | POST | /api/v1/compatibility/{id}/approve | Check approval limit and separation of duties before recording the decision. | cat.compatibility:M | ApproveRequest (source ID, version where applicable, parameters) → 200 CompatibilityRead; 409 INVALID_STATE, 422. Idempotency-Key. |

15.3 M02 Products and compatibility Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-CAT-026 | GET | /api/v1/compatibility/{id}/history | Read-only view "history" of compatibility. | cat.compatibility:V | Query parameters → 200 HistoryResponse. |

### 15.4 M03 Devices and identifiers Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-DEV-001 | GET | /api/v1/devices | List devices (paged, filtered, sorted, scoped). | dev.devices:V | Query: page, page_size, sort, filter, q → 200 Page[DeviceListItem]; 401/403/422. |
| API-DEV-002 | GET | /api/v1/devices/{id} | Get one devices with lines and links. | dev.devices:V | → 200 DeviceRead; 404. |
| API-DEV-003 | POST | /api/v1/devices/{id}/quarantine | Quarantine action on devices. | dev.devices:M | QuarantineRequest (source ID, version where applicable, parameters) → 200 DeviceRead; 409 INVALID_STATE, 422. |
| API-DEV-004 | POST | /api/v1/devices/register | Register action on devices. | dev.devices:M | RegisterRequest (source ID, version where applicable, parameters) → 200 DeviceRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-DEV-005 | GET | /api/v1/devices/{id}/history | Read-only view "history" of devices. | dev.devices:V | Query parameters → 200 HistoryResponse. |
| API-DEV-006 | GET | /api/v1/identifiers | List identifiers (paged, filtered, sorted, scoped). | dev.identifiers:V | Query: page, page_size, sort, filter, q → 200 Page[IdentifierListItem]; 401/403/422. |
| API-DEV-007 | POST | /api/v1/identifiers | Create identifiers (draft for documents). | dev.identifiers:C | IdentifierCreate → 201 IdentifierRead; 409 DUPLICATE_*, 422. |
| API-DEV-008 | GET | /api/v1/identifiers/{id} | Get one identifiers with lines and links. | dev.identifiers:V | → 200 IdentifierRead; 404. |
| API-DEV-009 | PATCH | /api/v1/identifiers/{id} | Update identifiers (draft/editable fields only). | dev.identifiers:U | IdentifierUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-DEV-010 | POST | /api/v1/identifiers/{id}/bind | Bind action on identifiers. | dev.identifiers:M | BindRequest (source ID, version where applicable, parameters) → 200 IdentifierRead; 409 INVALID_STATE, 422. |
| API-DEV-011 | POST | /api/v1/identifiers/{id}/retire | Retire action on identifiers. | dev.identifiers:M | RetireRequest (source ID, version where applicable, parameters) → 200 IdentifierRead; 409 INVALID_STATE, 422. |
| API-DEV-012 | GET | /api/v1/identifiers/{id}/history | Read-only view "history" of identifiers. | dev.identifiers:V | Query parameters → 200 HistoryResponse. |

15.4 M03 Devices and identifiers Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-DEV-013 | GET | /api/v1/condition-checks | List condition checks (paged, filtered, sorted, scoped). | dev.condition_checks:V | Query: page, page_size, sort, filter, q → 200 Page[ConditionCheckListItem]; 401/403/422. |
| API-DEV-014 | GET | /api/v1/condition-checks/{id} | Get one condition checks with lines and links. | dev.condition_checks:V | → 200 ConditionCheckRead; 404. |
| API-DEV-015 | POST | /api/v1/condition-checks/{id}/approve | Check approval limit and separation of duties before recording the decision. | dev.condition_checks:M | ApproveRequest (source ID, version where applicable, parameters) → 200 ConditionCheckRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-DEV-016 | POST | /api/v1/condition-checks/record | Record action on condition checks. | dev.condition_checks:M | RecordRequest (source ID, version where applicable, parameters) → 200 ConditionCheckRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-DEV-017 | GET | /api/v1/condition-checks/{id}/history | Read-only view "history" of condition checks. | dev.condition_checks:V | Query parameters → 200 HistoryResponse. |
| API-DEV-018 | GET | /api/v1/device-events | List device events (paged, filtered, sorted, scoped). | dev.device_events:V | Query: page, page_size, sort, filter, q → 200 Page[DeviceEventListItem]; 401/403/422. |
| API-DEV-019 | GET | /api/v1/device-events/{id} | Get one device events with lines and links. | dev.device_events:V | → 200 DeviceEventRead; 404. |
| API-DEV-020 | POST | /api/v1/device-events/record | Record action on device events. | dev.device_events:M | RecordRequest (source ID, version where applicable, parameters) → 200 DeviceEventRead; 409 INVALID_STATE, 422. Idempotency-Key. |

### 15.5 M04 Suppliers and receiving Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-PUR-001 | GET | /api/v1/suppliers | List suppliers (paged, filtered, sorted, scoped). | pur.suppliers:V | Query: page, page_size, sort, filter, q → 200 Page[SupplierListItem]; 401/403/422. |
| API-PUR-002 | POST | /api/v1/suppliers | Create suppliers (draft for documents). | pur.suppliers:C | SupplierCreate → 201 SupplierRead; 409 DUPLICATE_*, 422. |
| API-PUR-003 | GET | /api/v1/suppliers/{id} | Get one suppliers with lines and links. | pur.suppliers:V | → 200 SupplierRead; 404. |
| API-PUR-004 | PATCH | /api/v1/suppliers/{id} | Update suppliers (draft/editable fields only). | pur.suppliers:U | SupplierUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-PUR-005 | POST | /api/v1/suppliers/{id}/approve | Check approval limit and separation of duties before recording the decision. | pur.suppliers:M | ApproveRequest (source ID, version where applicable, parameters) → 200 SupplierRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-PUR-006 | POST | /api/v1/suppliers/{id}/suspend | Suspend action on suppliers. | pur.suppliers:M | SuspendRequest (source ID, version where applicable, parameters) → 200 SupplierRead; 409 INVALID_STATE, 422. |
| API-PUR-007 | GET | /api/v1/suppliers/{id}/history | Read-only view "history" of suppliers. | pur.suppliers:V | Query parameters → 200 HistoryResponse. |
| API-PUR-008 | GET | /api/v1/purchase-orders | List purchase orders (paged, filtered, sorted, scoped). | pur.purchase_orders:V | Query: page, page_size, sort, filter, q → 200 Page[PurchaseOrderListItem]; 401/403/422. |
| API-PUR-009 | POST | /api/v1/purchase-orders | Create purchase orders (draft for documents). | pur.purchase_orders:C | PurchaseOrderCreate → 201 PurchaseOrderRead; 409 DUPLICATE_*, 422. |
| API-PUR-010 | GET | /api/v1/purchase-orders/{id} | Get one purchase orders with lines and links. | pur.purchase_orders:V | → 200 PurchaseOrderRead; 404. |
| API-PUR-011 | PATCH | /api/v1/purchase-orders/{id} | Update purchase orders (draft/editable fields only). | pur.purchase_orders:U | PurchaseOrderUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |

15.5 M04 Suppliers and receiving Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-PUR-012 | POST | /api/v1/purchase-orders/{id}/submit | Submit action on purchase orders. | pur.purchase_orders:M | SubmitRequest (source ID, version where applicable, parameters) → 200 PurchaseOrderRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-PUR-013 | POST | /api/v1/purchase-orders/{id}/approve | Check approval limit and separation of duties before recording the decision. | pur.purchase_orders:M | ApproveRequest (source ID, version where applicable, parameters) → 200 PurchaseOrderRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-PUR-014 | POST | /api/v1/purchase-orders/{id}/close | Close action on purchase orders. | pur.purchase_orders:M | CloseRequest (source ID, version where applicable, parameters) → 200 PurchaseOrderRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-PUR-015 | GET | /api/v1/purchase-orders/{id}/history | Read-only view "history" of purchase orders. | pur.purchase_orders:V | Query parameters → 200 HistoryResponse. |
| API-PUR-016 | GET | /api/v1/receipts | List receipts (paged, filtered, sorted, scoped). | pur.receipts:V | Query: page, page_size, sort, filter, q → 200 Page[ReceiptListItem]; 401/403/422. |
| API-PUR-017 | POST | /api/v1/receipts | Create receipts (draft for documents). | pur.receipts:C | ReceiptCreate → 201 ReceiptRead; 409 DUPLICATE_*, 422. |
| API-PUR-018 | GET | /api/v1/receipts/{id} | Get one receipts with lines and links. | pur.receipts:V | → 200 ReceiptRead; 404. |
| API-PUR-019 | PATCH | /api/v1/receipts/{id} | Update receipts (draft/editable fields only). | pur.receipts:U | ReceiptUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-PUR-020 | POST | /api/v1/receipts/{id}/post | Validate source version, commit once and return the durable posting reference. | pur.receipts:M | PostRequest (source ID, version where applicable, parameters) → 200 ReceiptRead; 409 INVALID_STATE / APPROVAL_REQUIRED, 422. Idempotency-Key. |
| API-PUR-021 | POST | /api/v1/receipts/{id}/reverse | Append a compensating event with the original reference and reason. | pur.receipts:M | ReverseRequest (source ID, version where applicable, reason) → 200 ReceiptRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-PUR-022 | GET | /api/v1/receipts/{id}/history | Read-only view "history" of receipts. | pur.receipts:V | Query parameters → 200 HistoryResponse. |

15.5 M04 Suppliers and receiving Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-PUR-023 | GET | /api/v1/receipt-lines | List receipt lines (paged, filtered, sorted, scoped). | pur.receipt_lines:V | Query: page, page_size, sort, filter, q → 200 Page[ReceiptLineListItem]; 401/403/422. |
| API-PUR-024 | POST | /api/v1/receipt-lines | Create receipt lines (draft for documents). | pur.receipt_lines:C | ReceiptLineCreate → 201 ReceiptLineRead; 409 DUPLICATE_*, 422. |
| API-PUR-025 | GET | /api/v1/receipt-lines/{id} | Get one receipt lines with lines and links. | pur.receipt_lines:V | → 200 ReceiptLineRead; 404. |
| API-PUR-026 | PATCH | /api/v1/receipt-lines/{id} | Update receipt lines (draft/editable fields only). | pur.receipt_lines:U | ReceiptLineUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-PUR-027 | POST | /api/v1/receipt-lines/{id}/inspect | Inspect action on receipt lines. | pur.receipt_lines:M | InspectRequest (source ID, version where applicable, parameters) → 200 ReceiptLineRead; 409 INVALID_STATE, 422. |
| API-PUR-028 | GET | /api/v1/receipt-lines/{id}/history | Read-only view "history" of receipt lines. | pur.receipt_lines:V | Query parameters → 200 HistoryResponse. |

### 15.6 M05 Inventory and transfers Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-INV-001 | GET | /api/v1/locations | List locations (paged, filtered, sorted, scoped). | inv.locations:V | Query: page, page_size, sort, filter, q → 200 Page[LocationListItem]; 401/403/422. |
| API-INV-002 | POST | /api/v1/locations | Create locations (draft for documents). | inv.locations:C | LocationCreate → 201 LocationRead; 409 DUPLICATE_*, 422. |
| API-INV-003 | GET | /api/v1/locations/{id} | Get one locations with lines and links. | inv.locations:V | → 200 LocationRead; 404. |
| API-INV-004 | PATCH | /api/v1/locations/{id} | Update locations (draft/editable fields only). | inv.locations:U | LocationUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-INV-005 | POST | /api/v1/locations/{id}/activate | Activate action on locations. | inv.locations:M | ActivateRequest (source ID, version where applicable, parameters) → 200 LocationRead; 409 INVALID_STATE, 422. |
| API-INV-006 | GET | /api/v1/locations/{id}/history | Read-only view "history" of locations. | inv.locations:V | Query parameters → 200 HistoryResponse. |
| API-INV-007 | GET | /api/v1/balances | List balances (paged, filtered, sorted, scoped). | inv.balances:V | Query: page, page_size, sort, filter, q → 200 Page[BalanceListItem]; 401/403/422. |
| API-INV-008 | GET | /api/v1/balances/{id} | Get one balances with lines and links. | inv.balances:V | → 200 BalanceRead; 404. |
| API-INV-009 | POST | /api/v1/balances/{id}/reserve | Reserve action on balances. | inv.balances:M | ReserveRequest (source ID, version where applicable, parameters) → 200 BalanceRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INV-010 | POST | /api/v1/balances/{id}/release | Release action on balances. | inv.balances:M | ReleaseRequest (source ID, version where applicable, parameters) → 200 BalanceRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INV-011 | GET | /api/v1/balances/{id}/history | Read-only view "history" of balances. | inv.balances:V | Query parameters → 200 HistoryResponse. |
| API-INV-012 | GET | /api/v1/movements | List movements (paged, filtered, sorted, scoped). | inv.movements:V | Query: page, page_size, sort, filter, q → 200 Page[MovementListItem]; 401/403/422. |

15.6 M05 Inventory and transfers Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-INV-013 | GET | /api/v1/movements/{id} | Get one movements with lines and links. | inv.movements:V | → 200 MovementRead; 404. |
| API-INV-014 | POST | /api/v1/movements/{id}/reverse | Append a compensating event with the original reference and reason. | inv.movements:M | ReverseRequest (source ID, version where applicable, reason) → 200 MovementRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INV-015 | GET | /api/v1/transfers | List transfers (paged, filtered, sorted, scoped). | inv.transfers:V | Query: page, page_size, sort, filter, q → 200 Page[TransferListItem]; 401/403/422. |
| API-INV-016 | POST | /api/v1/transfers | Create transfers (draft for documents). | inv.transfers:C | TransferCreate → 201 TransferRead; 409 DUPLICATE_*, 422. |
| API-INV-017 | GET | /api/v1/transfers/{id} | Get one transfers with lines and links. | inv.transfers:V | → 200 TransferRead; 404. |
| API-INV-018 | PATCH | /api/v1/transfers/{id} | Update transfers (draft/editable fields only). | inv.transfers:U | TransferUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-INV-019 | POST | /api/v1/transfers/{id}/dispatch | Dispatch action on transfers. | inv.transfers:M | DispatchRequest (source ID, version where applicable, parameters) → 200 TransferRead; 409 INVALID_STATE / APPROVAL_REQUIRED, 422. Idempotency-Key. |
| API-INV-020 | POST | /api/v1/transfers/{id}/receive | Receive action on transfers. | inv.transfers:M | ReceiveRequest (source ID, version where applicable, parameters) → 200 TransferRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-INV-021 | POST | /api/v1/transfers/{id}/dispute | Dispute action on transfers. | inv.transfers:M | DisputeRequest (source ID, version where applicable, reason) → 200 TransferRead; 409 INVALID_STATE, 422. |
| API-INV-022 | GET | /api/v1/transfers/{id}/history | Read-only view "history" of transfers. | inv.transfers:V | Query parameters → 200 HistoryResponse. |

### 15.7 M06 Prices and bundles Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-PRC-001 | GET | /api/v1/prices | List prices (paged, filtered, sorted, scoped). | prc.prices:V | Query: page, page_size, sort, filter, q → 200 Page[PriceListItem]; 401/403/422. |
| API-PRC-002 | POST | /api/v1/prices | Create prices (draft for documents). | prc.prices:C | PriceCreate → 201 PriceRead; 409 DUPLICATE_*, 422. |
| API-PRC-003 | GET | /api/v1/prices/{id} | Get one prices with lines and links. | prc.prices:V | → 200 PriceRead; 404. |
| API-PRC-004 | PATCH | /api/v1/prices/{id} | Update prices (draft/editable fields only). | prc.prices:U | PriceUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-PRC-005 | POST | /api/v1/prices/{id}/publish | Publish action on prices. | prc.prices:M | PublishRequest (source ID, version where applicable, parameters) → 200 PriceRead; 409 INVALID_STATE, 422. |
| API-PRC-006 | GET | /api/v1/prices/{id}/history | Read-only view "history" of prices. | prc.prices:V | Query parameters → 200 HistoryResponse. |
| API-PRC-007 | GET | /api/v1/bundles | List bundles (paged, filtered, sorted, scoped). | prc.bundles:V | Query: page, page_size, sort, filter, q → 200 Page[BundleListItem]; 401/403/422. |
| API-PRC-008 | POST | /api/v1/bundles | Create bundles (draft for documents). | prc.bundles:C | BundleCreate → 201 BundleRead; 409 DUPLICATE_*, 422. |
| API-PRC-009 | GET | /api/v1/bundles/{id} | Get one bundles with lines and links. | prc.bundles:V | → 200 BundleRead; 404. |
| API-PRC-010 | PATCH | /api/v1/bundles/{id} | Update bundles (draft/editable fields only). | prc.bundles:U | BundleUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-PRC-011 | POST | /api/v1/bundles/{id}/activate | Activate action on bundles. | prc.bundles:M | ActivateRequest (source ID, version where applicable, parameters) → 200 BundleRead; 409 INVALID_STATE, 422. |
| API-PRC-012 | GET | /api/v1/bundles/{id}/history | Read-only view "history" of bundles. | prc.bundles:V | Query parameters → 200 HistoryResponse. |
| API-PRC-013 | GET | /api/v1/promotions | List promotions (paged, filtered, sorted, scoped). | prc.promotions:V | Query: page, page_size, sort, filter, q → 200 Page[PromotionListItem]; 401/403/422. |

15.7 M06 Prices and bundles Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-PRC-014 | POST | /api/v1/promotions | Create promotions (draft for documents). | prc.promotions:C | PromotionCreate → 201 PromotionRead; 409 DUPLICATE_*, 422. |
| API-PRC-015 | GET | /api/v1/promotions/{id} | Get one promotions with lines and links. | prc.promotions:V | → 200 PromotionRead; 404. |
| API-PRC-016 | PATCH | /api/v1/promotions/{id} | Update promotions (draft/editable fields only). | prc.promotions:U | PromotionUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-PRC-017 | POST | /api/v1/promotions/{id}/activate | Activate action on promotions. | prc.promotions:M | ActivateRequest (source ID, version where applicable, parameters) → 200 PromotionRead; 409 INVALID_STATE, 422. |
| API-PRC-018 | POST | /api/v1/promotions/{id}/pause | Pause action on promotions. | prc.promotions:M | PauseRequest (source ID, version where applicable, parameters) → 200 PromotionRead; 409 INVALID_STATE, 422. |
| API-PRC-019 | GET | /api/v1/promotions/{id}/history | Read-only view "history" of promotions. | prc.promotions:V | Query parameters → 200 HistoryResponse. |
| API-PRC-020 | GET | /api/v1/overrides | List overrides (paged, filtered, sorted, scoped). | prc.overrides:V | Query: page, page_size, sort, filter, q → 200 Page[OverrideListItem]; 401/403/422. |
| API-PRC-021 | POST | /api/v1/overrides | Create overrides (draft for documents). | prc.overrides:C | OverrideCreate → 201 OverrideRead; 409 DUPLICATE_*, 422. |
| API-PRC-022 | GET | /api/v1/overrides/{id} | Get one overrides with lines and links. | prc.overrides:V | → 200 OverrideRead; 404. |
| API-PRC-023 | PATCH | /api/v1/overrides/{id} | Update overrides (draft/editable fields only). | prc.overrides:U | OverrideUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-PRC-024 | POST | /api/v1/overrides/{id}/approve | Check approval limit and separation of duties before recording the decision. | prc.overrides:M | ApproveRequest (source ID, version where applicable, parameters) → 200 OverrideRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-PRC-025 | POST | /api/v1/overrides/{id}/reject | Reject action on overrides. | prc.overrides:M | RejectRequest (source ID, version where applicable, reason) → 200 OverrideRead; 409 INVALID_STATE, 422. |

15.7 M06 Prices and bundles Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-PRC-026 | GET | /api/v1/overrides/{id}/history | Read-only view "history" of overrides. | prc.overrides:V | Query parameters → 200 HistoryResponse. |

### 15.8 M07 Counter sales and invoices Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-POS-001 | GET | /api/v1/carts | List carts (paged, filtered, sorted, scoped). | pos.carts:V | Query: page, page_size, sort, filter, q → 200 Page[CartListItem]; 401/403/422. |
| API-POS-002 | GET | /api/v1/carts/{id} | Get one carts with lines and links. | pos.carts:V | → 200 CartRead; 404. |
| API-POS-003 | POST | /api/v1/carts/{id}/hold | Hold action on carts. | pos.carts:M | HoldRequest (source ID, version where applicable, parameters) → 200 CartRead; 409 INVALID_STATE, 422. |
| API-POS-004 | POST | /api/v1/carts/{id}/resume | Resume action on carts. | pos.carts:M | ResumeRequest (source ID, version where applicable, parameters) → 200 CartRead; 409 INVALID_STATE, 422. |
| API-POS-005 | POST | /api/v1/carts/open | Open action on carts. | pos.carts:M | OpenRequest (source ID, version where applicable, parameters) → 200 CartRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-POS-006 | GET | /api/v1/carts/{id}/history | Read-only view "history" of carts. | pos.carts:V | Query parameters → 200 HistoryResponse. |
| API-POS-007 | GET | /api/v1/cart-lines | List cart lines (paged, filtered, sorted, scoped). | pos.cart_lines:V | Query: page, page_size, sort, filter, q → 200 Page[CartLineListItem]; 401/403/422. |
| API-POS-008 | GET | /api/v1/cart-lines/{id} | Get one cart lines with lines and links. | pos.cart_lines:V | → 200 CartLineRead; 404. |
| API-POS-009 | POST | /api/v1/cart-lines/{id}/remove | Remove action on cart lines. | pos.cart_lines:M | RemoveRequest (source ID, version where applicable, parameters) → 200 CartLineRead; 409 INVALID_STATE, 422. |
| API-POS-010 | POST | /api/v1/cart-lines/scan | Scan action on cart lines. | pos.cart_lines:M | ScanRequest (source ID, version where applicable, parameters) → 200 CartLineRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-POS-011 | GET | /api/v1/cart-lines/{id}/history | Read-only view "history" of cart lines. | pos.cart_lines:V | Query parameters → 200 HistoryResponse. |
| API-POS-012 | GET | /api/v1/sales | List sales (paged, filtered, sorted, scoped). | pos.sales:V | Query: page, page_size, sort, filter, q → 200 Page[SaleListItem]; 401/403/422. |

15.8 M07 Counter sales and invoices Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-POS-013 | POST | /api/v1/sales | Create sales (draft for documents). | pos.sales:C | SaleCreate → 201 SaleRead; 409 DUPLICATE_*, 422. |
| API-POS-014 | GET | /api/v1/sales/{id} | Get one sales with lines and links. | pos.sales:V | → 200 SaleRead; 404. |
| API-POS-015 | PATCH | /api/v1/sales/{id} | Update sales (draft/editable fields only). | pos.sales:U | SaleUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-POS-016 | POST | /api/v1/sales/{id}/post | Validate source version, commit once and return the durable posting reference. | pos.sales:M | PostRequest (source ID, version where applicable, parameters) → 200 SaleRead; 409 INVALID_STATE / APPROVAL_REQUIRED, 422. Idempotency-Key. |
| API-POS-017 | POST | /api/v1/sales/{id}/void | Void action on sales. | pos.sales:M | VoidRequest (source ID, version where applicable, reason) → 200 SaleRead; 409 INVALID_STATE, 422. |
| API-POS-018 | GET | /api/v1/sales/{id}/history | Read-only view "history" of sales. | pos.sales:V | Query parameters → 200 HistoryResponse. |
| API-POS-019 | GET | /api/v1/sale-lines | List sale lines (paged, filtered, sorted, scoped). | pos.sale_lines:V | Query: page, page_size, sort, filter, q → 200 Page[SaleLineListItem]; 401/403/422. |
| API-POS-020 | GET | /api/v1/sale-lines/{id} | Get one sale lines with lines and links. | pos.sale_lines:V | → 200 SaleLineRead; 404. |
| API-POS-021 | POST | /api/v1/sale-lines/{id}/reprint | Reprint action on sale lines. | pos.sale_lines:M | ReprintRequest (source ID, version where applicable, parameters) → 200 SaleLineRead; 409 INVALID_STATE, 422. |
| API-POS-022 | GET | /api/v1/sale-lines/{id}/history | Read-only view "history" of sale lines. | pos.sale_lines:V | Query parameters → 200 HistoryResponse. |

### 15.9 M08 Payments and credit balances Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-PAY-001 | GET | /api/v1/tenders | List tenders (paged, filtered, sorted, scoped). | pay.tenders:V | Query: page, page_size, sort, filter, q → 200 Page[TenderListItem]; 401/403/422. |
| API-PAY-002 | POST | /api/v1/tenders | Create tenders (draft for documents). | pay.tenders:C | TenderCreate → 201 TenderRead; 409 DUPLICATE_*, 422. |
| API-PAY-003 | GET | /api/v1/tenders/{id} | Get one tenders with lines and links. | pay.tenders:V | → 200 TenderRead; 404. |
| API-PAY-004 | PATCH | /api/v1/tenders/{id} | Update tenders (draft/editable fields only). | pay.tenders:U | TenderUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-PAY-005 | POST | /api/v1/tenders/{id}/authorize | Authorize action on tenders. | pay.tenders:M | AuthorizeRequest (source ID, version where applicable, parameters) → 200 TenderRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-PAY-006 | POST | /api/v1/tenders/{id}/post | Validate source version, commit once and return the durable posting reference. | pay.tenders:M | PostRequest (source ID, version where applicable, parameters) → 200 TenderRead; 409 INVALID_STATE / APPROVAL_REQUIRED, 422. Idempotency-Key. |
| API-PAY-007 | GET | /api/v1/tenders/{id}/history | Read-only view "history" of tenders. | pay.tenders:V | Query parameters → 200 HistoryResponse. |
| API-PAY-008 | GET | /api/v1/provider-events | List provider events (paged, filtered, sorted, scoped). | pay.provider_events:V | Query: page, page_size, sort, filter, q → 200 Page[ProviderEventListItem]; 401/403/422. |
| API-PAY-009 | GET | /api/v1/provider-events/{id} | Get one provider events with lines and links. | pay.provider_events:V | → 200 ProviderEventRead; 404. |
| API-PAY-010 | POST | /api/v1/provider-events/{id}/reconcile | Reconcile action on provider events. | pay.provider_events:M | ReconcileRequest (source ID, version where applicable, parameters) → 200 ProviderEventRead; 409 INVALID_STATE, 422. |
| API-PAY-011 | POST | /api/v1/provider-events/ingest | Authenticate and deduplicate the provider event before assigning a settlement. | pay.provider_events:M | IngestRequest (source ID, version where applicable, parameters) → 200 ProviderEventRead; 409 INVALID_STATE, 422. Idempotency-Key. |

15.9 M08 Payments and credit balances Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-PAY-012 | GET | /api/v1/fx-rates | List fx rates (paged, filtered, sorted, scoped). | pay.fx_rates:V | Query: page, page_size, sort, filter, q → 200 Page[FxRateListItem]; 401/403/422. |
| API-PAY-013 | POST | /api/v1/fx-rates | Create fx rates (draft for documents). | pay.fx_rates:C | FxRateCreate → 201 FxRateRead; 409 DUPLICATE_*, 422. |
| API-PAY-014 | GET | /api/v1/fx-rates/{id} | Get one fx rates with lines and links. | pay.fx_rates:V | → 200 FxRateRead; 404. |
| API-PAY-015 | PATCH | /api/v1/fx-rates/{id} | Update fx rates (draft/editable fields only). | pay.fx_rates:U | FxRateUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-PAY-016 | POST | /api/v1/fx-rates/{id}/publish | Publish action on fx rates. | pay.fx_rates:M | PublishRequest (source ID, version where applicable, parameters) → 200 FxRateRead; 409 INVALID_STATE, 422. |
| API-PAY-017 | GET | /api/v1/fx-rates/{id}/history | Read-only view "history" of fx rates. | pay.fx_rates:V | Query parameters → 200 HistoryResponse. |
| API-PAY-018 | GET | /api/v1/store-credits | List store credits (paged, filtered, sorted, scoped). | pay.store_credits:V | Query: page, page_size, sort, filter, q → 200 Page[StoreCreditListItem]; 401/403/422. |
| API-PAY-019 | POST | /api/v1/store-credits | Create store credits (draft for documents). | pay.store_credits:C | StoreCreditCreate → 201 StoreCreditRead; 409 DUPLICATE_*, 422. |
| API-PAY-020 | GET | /api/v1/store-credits/{id} | Get one store credits with lines and links. | pay.store_credits:V | → 200 StoreCreditRead; 404. |
| API-PAY-021 | PATCH | /api/v1/store-credits/{id} | Update store credits (draft/editable fields only). | pay.store_credits:U | StoreCreditUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-PAY-022 | POST | /api/v1/store-credits/{id}/issue | Issue action on store credits. | pay.store_credits:M | IssueRequest (source ID, version where applicable, parameters) → 200 StoreCreditRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-PAY-023 | POST | /api/v1/store-credits/{id}/apply | Apply action on store credits. | pay.store_credits:M | ApplyRequest (source ID, version where applicable, parameters) → 200 StoreCreditRead; 409 INVALID_STATE, 422. |

15.9 M08 Payments and credit balances Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-PAY-024 | GET | /api/v1/store-credits/{id}/history | Read-only view "history" of store credits. | pay.store_credits:V | Query parameters → 200 HistoryResponse. |

### 15.10 M09 Customers and reservations Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-CRM-001 | GET | /api/v1/customers | List customers (paged, filtered, sorted, scoped). | crm.customers:V | Query: page, page_size, sort, filter, q → 200 Page[CustomerListItem]; 401/403/422. |
| API-CRM-002 | GET | /api/v1/customers/{id} | Get one customers with lines and links. | crm.customers:V | → 200 CustomerRead; 404. |
| API-CRM-003 | POST | /api/v1/customers/{id}/merge | Merge action on customers. | crm.customers:M | MergeRequest (source ID, version where applicable, parameters) → 200 CustomerRead; 409 INVALID_STATE, 422. |
| API-CRM-004 | POST | /api/v1/customers/register | Register action on customers. | crm.customers:M | RegisterRequest (source ID, version where applicable, parameters) → 200 CustomerRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CRM-005 | GET | /api/v1/customers/{id}/history | Read-only view "history" of customers. | crm.customers:V | Query parameters → 200 HistoryResponse. |
| API-CRM-006 | GET | /api/v1/consents | List consents (paged, filtered, sorted, scoped). | crm.consents:V | Query: page, page_size, sort, filter, q → 200 Page[ConsentListItem]; 401/403/422. |
| API-CRM-007 | POST | /api/v1/consents | Create consents (draft for documents). | crm.consents:C | ConsentCreate → 201 ConsentRead; 409 DUPLICATE_*, 422. |
| API-CRM-008 | GET | /api/v1/consents/{id} | Get one consents with lines and links. | crm.consents:V | → 200 ConsentRead; 404. |
| API-CRM-009 | PATCH | /api/v1/consents/{id} | Update consents (draft/editable fields only). | crm.consents:U | ConsentUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-CRM-010 | POST | /api/v1/consents/{id}/withdraw | Withdraw action on consents. | crm.consents:M | WithdrawRequest (source ID, version where applicable, parameters) → 200 ConsentRead; 409 INVALID_STATE, 422. |
| API-CRM-011 | GET | /api/v1/consents/{id}/history | Read-only view "history" of consents. | crm.consents:V | Query parameters → 200 HistoryResponse. |
| API-CRM-012 | GET | /api/v1/reservations | List reservations (paged, filtered, sorted, scoped). | crm.reservations:V | Query: page, page_size, sort, filter, q → 200 Page[ReservationListItem]; 401/403/422. |

15.10 M09 Customers and reservations Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-CRM-013 | POST | /api/v1/reservations | Create reservations (draft for documents). | crm.reservations:C | ReservationCreate → 201 ReservationRead; 409 DUPLICATE_*, 422. |
| API-CRM-014 | GET | /api/v1/reservations/{id} | Get one reservations with lines and links. | crm.reservations:V | → 200 ReservationRead; 404. |
| API-CRM-015 | PATCH | /api/v1/reservations/{id} | Update reservations (draft/editable fields only). | crm.reservations:U | ReservationUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-CRM-016 | POST | /api/v1/reservations/{id}/activate | Activate action on reservations. | crm.reservations:M | ActivateRequest (source ID, version where applicable, parameters) → 200 ReservationRead; 409 INVALID_STATE, 422. |
| API-CRM-017 | POST | /api/v1/reservations/{id}/convert | Convert action on reservations. | crm.reservations:M | ConvertRequest (source ID, version where applicable, parameters) → 200 ReservationRead; 409 INVALID_STATE, 422. |
| API-CRM-018 | POST | /api/v1/reservations/{id}/cancel | Cancel action on reservations. | crm.reservations:M | CancelRequest (source ID, version where applicable, reason) → 200 ReservationRead; 409 INVALID_STATE, 422. |
| API-CRM-019 | GET | /api/v1/reservations/{id}/history | Read-only view "history" of reservations. | crm.reservations:V | Query parameters → 200 HistoryResponse. |
| API-CRM-020 | GET | /api/v1/deposits | List deposits (paged, filtered, sorted, scoped). | crm.deposits:V | Query: page, page_size, sort, filter, q → 200 Page[DepositListItem]; 401/403/422. |
| API-CRM-021 | POST | /api/v1/deposits | Create deposits (draft for documents). | crm.deposits:C | DepositCreate → 201 DepositRead; 409 DUPLICATE_*, 422. |
| API-CRM-022 | GET | /api/v1/deposits/{id} | Get one deposits with lines and links. | crm.deposits:V | → 200 DepositRead; 404. |
| API-CRM-023 | POST | /api/v1/deposits/{id}/apply | Apply action on deposits. | crm.deposits:M | ApplyRequest (source ID, version where applicable, parameters) → 200 DepositRead; 409 INVALID_STATE, 422. |
| API-CRM-024 | POST | /api/v1/deposits/{id}/refund | Refund action on deposits. | crm.deposits:M | RefundRequest (source ID, version where applicable, parameters) → 200 DepositRead; 409 INVALID_STATE, 422. Idempotency-Key. |

### 15.11 M10 Warranty and supplier claims Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-WAR-001 | GET | /api/v1/policies | List policies (paged, filtered, sorted, scoped). | war.policies:V | Query: page, page_size, sort, filter, q → 200 Page[PolicieListItem]; 401/403/422. |
| API-WAR-002 | POST | /api/v1/policies | Create policies (draft for documents). | war.policies:C | PolicieCreate → 201 PolicieRead; 409 DUPLICATE_*, 422. |
| API-WAR-003 | GET | /api/v1/policies/{id} | Get one policies with lines and links. | war.policies:V | → 200 PolicieRead; 404. |
| API-WAR-004 | PATCH | /api/v1/policies/{id} | Update policies (draft/editable fields only). | war.policies:U | PolicieUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-WAR-005 | POST | /api/v1/policies/{id}/publish | Publish action on policies. | war.policies:M | PublishRequest (source ID, version where applicable, parameters) → 200 PolicieRead; 409 INVALID_STATE, 422. |
| API-WAR-006 | POST | /api/v1/policies/{id}/retire | Retire action on policies. | war.policies:M | RetireRequest (source ID, version where applicable, parameters) → 200 PolicieRead; 409 INVALID_STATE, 422. |
| API-WAR-007 | GET | /api/v1/policies/{id}/history | Read-only view "history" of policies. | war.policies:V | Query parameters → 200 HistoryResponse. |
| API-WAR-008 | GET | /api/v1/entitlements | List entitlements (paged, filtered, sorted, scoped). | war.entitlements:V | Query: page, page_size, sort, filter, q → 200 Page[EntitlementListItem]; 401/403/422. |
| API-WAR-009 | POST | /api/v1/entitlements | Create entitlements (draft for documents). | war.entitlements:C | EntitlementCreate → 201 EntitlementRead; 409 DUPLICATE_*, 422. |
| API-WAR-010 | GET | /api/v1/entitlements/{id} | Get one entitlements with lines and links. | war.entitlements:V | → 200 EntitlementRead; 404. |
| API-WAR-011 | PATCH | /api/v1/entitlements/{id} | Update entitlements (draft/editable fields only). | war.entitlements:U | EntitlementUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-WAR-012 | POST | /api/v1/entitlements/{id}/activate | Activate action on entitlements. | war.entitlements:M | ActivateRequest (source ID, version where applicable, parameters) → 200 EntitlementRead; 409 INVALID_STATE, 422. |

15.11 M10 Warranty and supplier claims Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-WAR-013 | POST | /api/v1/entitlements/{id}/supersede | Supersede action on entitlements. | war.entitlements:M | SupersedeRequest (source ID, version where applicable, parameters) → 200 EntitlementRead; 409 INVALID_STATE, 422. |
| API-WAR-014 | GET | /api/v1/entitlements/{id}/history | Read-only view "history" of entitlements. | war.entitlements:V | Query parameters → 200 HistoryResponse. |
| API-WAR-015 | GET | /api/v1/claims | List claims (paged, filtered, sorted, scoped). | war.claims:V | Query: page, page_size, sort, filter, q → 200 Page[ClaimListItem]; 401/403/422. |
| API-WAR-016 | POST | /api/v1/claims | Create claims (draft for documents). | war.claims:C | ClaimCreate → 201 ClaimRead; 409 DUPLICATE_*, 422. |
| API-WAR-017 | GET | /api/v1/claims/{id} | Get one claims with lines and links. | war.claims:V | → 200 ClaimRead; 404. |
| API-WAR-018 | PATCH | /api/v1/claims/{id} | Update claims (draft/editable fields only). | war.claims:U | ClaimUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-WAR-019 | POST | /api/v1/claims/{id}/submit | Submit action on claims. | war.claims:M | SubmitRequest (source ID, version where applicable, parameters) → 200 ClaimRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-WAR-020 | POST | /api/v1/claims/{id}/decide | Decide action on claims. | war.claims:M | DecideRequest (source ID, version where applicable, parameters) → 200 ClaimRead; 409 INVALID_STATE, 422. |
| API-WAR-021 | POST | /api/v1/claims/{id}/close | Close action on claims. | war.claims:M | CloseRequest (source ID, version where applicable, parameters) → 200 ClaimRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-WAR-022 | GET | /api/v1/claims/{id}/history | Read-only view "history" of claims. | war.claims:V | Query parameters → 200 HistoryResponse. |
| API-WAR-023 | GET | /api/v1/supplier-cases | List supplier cases (paged, filtered, sorted, scoped). | war.supplier_cases:V | Query: page, page_size, sort, filter, q → 200 Page[SupplierCaseListItem]; 401/403/422. |
| API-WAR-024 | POST | /api/v1/supplier-cases | Create supplier cases (draft for documents). | war.supplier_cases:C | SupplierCaseCreate → 201 SupplierCaseRead; 409 DUPLICATE_*, 422. |

15.11 M10 Warranty and supplier claims Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-WAR-025 | GET | /api/v1/supplier-cases/{id} | Get one supplier cases with lines and links. | war.supplier_cases:V | → 200 SupplierCaseRead; 404. |
| API-WAR-026 | PATCH | /api/v1/supplier-cases/{id} | Update supplier cases (draft/editable fields only). | war.supplier_cases:U | SupplierCaseUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-WAR-027 | POST | /api/v1/supplier-cases/{id}/dispatch | Dispatch action on supplier cases. | war.supplier_cases:M | DispatchRequest (source ID, version where applicable, parameters) → 200 SupplierCaseRead; 409 INVALID_STATE / APPROVAL_REQUIRED, 422. Idempotency-Key. |
| API-WAR-028 | POST | /api/v1/supplier-cases/{id}/receive | Receive action on supplier cases. | war.supplier_cases:M | ReceiveRequest (source ID, version where applicable, parameters) → 200 SupplierCaseRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-WAR-029 | POST | /api/v1/supplier-cases/{id}/reconcile | Reconcile action on supplier cases. | war.supplier_cases:M | ReconcileRequest (source ID, version where applicable, parameters) → 200 SupplierCaseRead; 409 INVALID_STATE, 422. |
| API-WAR-030 | GET | /api/v1/supplier-cases/{id}/history | Read-only view "history" of supplier cases. | war.supplier_cases:V | Query parameters → 200 HistoryResponse. |

### 15.12 M11 Returns and exchanges Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-RET-001 | GET | /api/v1/returns | List returns (paged, filtered, sorted, scoped). | ret.returns:V | Query: page, page_size, sort, filter, q → 200 Page[ReturnListItem]; 401/403/422. |
| API-RET-002 | POST | /api/v1/returns | Create returns (draft for documents). | ret.returns:C | ReturnCreate → 201 ReturnRead; 409 DUPLICATE_*, 422. |
| API-RET-003 | GET | /api/v1/returns/{id} | Get one returns with lines and links. | ret.returns:V | → 200 ReturnRead; 404. |
| API-RET-004 | PATCH | /api/v1/returns/{id} | Update returns (draft/editable fields only). | ret.returns:U | ReturnUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-RET-005 | POST | /api/v1/returns/{id}/approve | Check approval limit and separation of duties before recording the decision. | ret.returns:M | ApproveRequest (source ID, version where applicable, parameters) → 200 ReturnRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-RET-006 | POST | /api/v1/returns/{id}/reject | Reject action on returns. | ret.returns:M | RejectRequest (source ID, version where applicable, reason) → 200 ReturnRead; 409 INVALID_STATE, 422. |
| API-RET-007 | GET | /api/v1/returns/{id}/history | Read-only view "history" of returns. | ret.returns:V | Query parameters → 200 HistoryResponse. |
| API-RET-008 | GET | /api/v1/inspections | List inspections (paged, filtered, sorted, scoped). | ret.inspections:V | Query: page, page_size, sort, filter, q → 200 Page[InspectionListItem]; 401/403/422. |
| API-RET-009 | POST | /api/v1/inspections | Create inspections (draft for documents). | ret.inspections:C | InspectionCreate → 201 InspectionRead; 409 DUPLICATE_*, 422. |
| API-RET-010 | GET | /api/v1/inspections/{id} | Get one inspections with lines and links. | ret.inspections:V | → 200 InspectionRead; 404. |
| API-RET-011 | PATCH | /api/v1/inspections/{id} | Update inspections (draft/editable fields only). | ret.inspections:U | InspectionUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-RET-012 | POST | /api/v1/inspections/{id}/inspect | Inspect action on inspections. | ret.inspections:M | InspectRequest (source ID, version where applicable, parameters) → 200 InspectionRead; 409 INVALID_STATE, 422. |

15.12 M11 Returns and exchanges Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-RET-013 | POST | /api/v1/inspections/{id}/release | Release action on inspections. | ret.inspections:M | ReleaseRequest (source ID, version where applicable, parameters) → 200 InspectionRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-RET-014 | GET | /api/v1/inspections/{id}/history | Read-only view "history" of inspections. | ret.inspections:V | Query parameters → 200 HistoryResponse. |
| API-RET-015 | GET | /api/v1/refunds | List refunds (paged, filtered, sorted, scoped). | ret.refunds:V | Query: page, page_size, sort, filter, q → 200 Page[RefundListItem]; 401/403/422. |
| API-RET-016 | POST | /api/v1/refunds | Create refunds (draft for documents). | ret.refunds:C | RefundCreate → 201 RefundRead; 409 DUPLICATE_*, 422. |
| API-RET-017 | GET | /api/v1/refunds/{id} | Get one refunds with lines and links. | ret.refunds:V | → 200 RefundRead; 404. |
| API-RET-018 | PATCH | /api/v1/refunds/{id} | Update refunds (draft/editable fields only). | ret.refunds:U | RefundUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-RET-019 | POST | /api/v1/refunds/{id}/submit | Submit action on refunds. | ret.refunds:M | SubmitRequest (source ID, version where applicable, parameters) → 200 RefundRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-RET-020 | POST | /api/v1/refunds/{id}/reconcile | Reconcile action on refunds. | ret.refunds:M | ReconcileRequest (source ID, version where applicable, parameters) → 200 RefundRead; 409 INVALID_STATE, 422. |
| API-RET-021 | GET | /api/v1/refunds/{id}/history | Read-only view "history" of refunds. | ret.refunds:V | Query parameters → 200 HistoryResponse. |
| API-RET-022 | GET | /api/v1/exchanges | List exchanges (paged, filtered, sorted, scoped). | ret.exchanges:V | Query: page, page_size, sort, filter, q → 200 Page[ExchangeListItem]; 401/403/422. |
| API-RET-023 | POST | /api/v1/exchanges | Create exchanges (draft for documents). | ret.exchanges:C | ExchangeCreate → 201 ExchangeRead; 409 DUPLICATE_*, 422. |
| API-RET-024 | GET | /api/v1/exchanges/{id} | Get one exchanges with lines and links. | ret.exchanges:V | → 200 ExchangeRead; 404. |

15.12 M11 Returns and exchanges Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-RET-025 | PATCH | /api/v1/exchanges/{id} | Update exchanges (draft/editable fields only). | ret.exchanges:U | ExchangeUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-RET-026 | POST | /api/v1/exchanges/{id}/commit | Commit action on exchanges. | ret.exchanges:M | CommitRequest (source ID, version where applicable, parameters) → 200 ExchangeRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-RET-027 | POST | /api/v1/exchanges/{id}/abort | Abort action on exchanges. | ret.exchanges:M | AbortRequest (source ID, version where applicable, parameters) → 200 ExchangeRead; 409 INVALID_STATE, 422. |
| API-RET-028 | GET | /api/v1/exchanges/{id}/history | Read-only view "history" of exchanges. | ret.exchanges:V | Query parameters → 200 HistoryResponse. |

### 15.13 M12 Trade-ins and used merchandise Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-TRD-001 | GET | /api/v1/intakes | List intakes (paged, filtered, sorted, scoped). | trd.intakes:V | Query: page, page_size, sort, filter, q → 200 Page[IntakeListItem]; 401/403/422. |
| API-TRD-002 | POST | /api/v1/intakes | Create intakes (draft for documents). | trd.intakes:C | IntakeCreate → 201 IntakeRead; 409 DUPLICATE_*, 422. |
| API-TRD-003 | GET | /api/v1/intakes/{id} | Get one intakes with lines and links. | trd.intakes:V | → 200 IntakeRead; 404. |
| API-TRD-004 | PATCH | /api/v1/intakes/{id} | Update intakes (draft/editable fields only). | trd.intakes:U | IntakeUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-TRD-005 | POST | /api/v1/intakes/{id}/acknowledge | Acknowledge action on intakes. | trd.intakes:M | AcknowledgeRequest (source ID, version where applicable, parameters) → 200 IntakeRead; 409 INVALID_STATE, 422. |
| API-TRD-006 | POST | /api/v1/intakes/{id}/release | Release action on intakes. | trd.intakes:M | ReleaseRequest (source ID, version where applicable, parameters) → 200 IntakeRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-TRD-007 | GET | /api/v1/intakes/{id}/history | Read-only view "history" of intakes. | trd.intakes:V | Query parameters → 200 HistoryResponse. |
| API-TRD-008 | GET | /api/v1/appraisals | List appraisals (paged, filtered, sorted, scoped). | trd.appraisals:V | Query: page, page_size, sort, filter, q → 200 Page[AppraisalListItem]; 401/403/422. |
| API-TRD-009 | GET | /api/v1/appraisals/{id} | Get one appraisals with lines and links. | trd.appraisals:V | → 200 AppraisalRead; 404. |
| API-TRD-010 | POST | /api/v1/appraisals/{id}/approve | Check approval limit and separation of duties before recording the decision. | trd.appraisals:M | ApproveRequest (source ID, version where applicable, parameters) → 200 AppraisalRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-TRD-011 | POST | /api/v1/appraisals/record | Record action on appraisals. | trd.appraisals:M | RecordRequest (source ID, version where applicable, parameters) → 200 AppraisalRead; 409 INVALID_STATE, 422. Idempotency-Key. |

15.13 M12 Trade-ins and used merchandise Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-TRD-012 | GET | /api/v1/appraisals/{id}/history | Read-only view "history" of appraisals. | trd.appraisals:V | Query parameters → 200 HistoryResponse. |
| API-TRD-013 | GET | /api/v1/trade-offers | List trade offers (paged, filtered, sorted, scoped). | trd.trade_offers:V | Query: page, page_size, sort, filter, q → 200 Page[TradeOfferListItem]; 401/403/422. |
| API-TRD-014 | POST | /api/v1/trade-offers | Create trade offers (draft for documents). | trd.trade_offers:C | TradeOfferCreate → 201 TradeOfferRead; 409 DUPLICATE_*, 422. |
| API-TRD-015 | GET | /api/v1/trade-offers/{id} | Get one trade offers with lines and links. | trd.trade_offers:V | → 200 TradeOfferRead; 404. |
| API-TRD-016 | PATCH | /api/v1/trade-offers/{id} | Update trade offers (draft/editable fields only). | trd.trade_offers:U | TradeOfferUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-TRD-017 | POST | /api/v1/trade-offers/{id}/accept | Accept action on trade offers. | trd.trade_offers:M | AcceptRequest (source ID, version where applicable, parameters) → 200 TradeOfferRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-TRD-018 | POST | /api/v1/trade-offers/{id}/decline | Decline action on trade offers. | trd.trade_offers:M | DeclineRequest (source ID, version where applicable, parameters) → 200 TradeOfferRead; 409 INVALID_STATE, 422. |
| API-TRD-019 | GET | /api/v1/trade-offers/{id}/history | Read-only view "history" of trade offers. | trd.trade_offers:V | Query parameters → 200 HistoryResponse. |
| API-TRD-020 | GET | /api/v1/acquisitions | List acquisitions (paged, filtered, sorted, scoped). | trd.acquisitions:V | Query: page, page_size, sort, filter, q → 200 Page[AcquisitionListItem]; 401/403/422. |
| API-TRD-021 | POST | /api/v1/acquisitions | Create acquisitions (draft for documents). | trd.acquisitions:C | AcquisitionCreate → 201 AcquisitionRead; 409 DUPLICATE_*, 422. |
| API-TRD-022 | GET | /api/v1/acquisitions/{id} | Get one acquisitions with lines and links. | trd.acquisitions:V | → 200 AcquisitionRead; 404. |
| API-TRD-023 | PATCH | /api/v1/acquisitions/{id} | Update acquisitions (draft/editable fields only). | trd.acquisitions:U | AcquisitionUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |

15.13 M12 Trade-ins and used merchandise Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-TRD-024 | POST | /api/v1/acquisitions/{id}/post | Validate source version, commit once and return the durable posting reference. | trd.acquisitions:M | PostRequest (source ID, version where applicable, parameters) → 200 AcquisitionRead; 409 INVALID_STATE / APPROVAL_REQUIRED, 422. Idempotency-Key. |
| API-TRD-025 | POST | /api/v1/acquisitions/{id}/release | Release action on acquisitions. | trd.acquisitions:M | ReleaseRequest (source ID, version where applicable, parameters) → 200 AcquisitionRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-TRD-026 | GET | /api/v1/acquisitions/{id}/history | Read-only view "history" of acquisitions. | trd.acquisitions:V | Query parameters → 200 HistoryResponse. |

### 15.14 M13 Repair desk and parts Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-REP-001 | GET | /api/v1/jobs | List jobs (paged, filtered, sorted, scoped). | rep.jobs:V | Query: page, page_size, sort, filter, q → 200 Page[JobListItem]; 401/403/422. |
| API-REP-002 | POST | /api/v1/jobs | Create jobs (draft for documents). | rep.jobs:C | JobCreate → 201 JobRead; 409 DUPLICATE_*, 422. |
| API-REP-003 | GET | /api/v1/jobs/{id} | Get one jobs with lines and links. | rep.jobs:V | → 200 JobRead; 404. |
| API-REP-004 | PATCH | /api/v1/jobs/{id} | Update jobs (draft/editable fields only). | rep.jobs:U | JobUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-REP-005 | POST | /api/v1/jobs/{id}/receive | Receive action on jobs. | rep.jobs:M | ReceiveRequest (source ID, version where applicable, parameters) → 200 JobRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-REP-006 | POST | /api/v1/jobs/{id}/deliver | Deliver action on jobs. | rep.jobs:M | DeliverRequest (source ID, version where applicable, parameters) → 200 JobRead; 409 INVALID_STATE, 422. |
| API-REP-007 | GET | /api/v1/jobs/{id}/history | Read-only view "history" of jobs. | rep.jobs:V | Query parameters → 200 HistoryResponse. |
| API-REP-008 | GET | /api/v1/estimates | List estimates (paged, filtered, sorted, scoped). | rep.estimates:V | Query: page, page_size, sort, filter, q → 200 Page[EstimateListItem]; 401/403/422. |
| API-REP-009 | POST | /api/v1/estimates | Create estimates (draft for documents). | rep.estimates:C | EstimateCreate → 201 EstimateRead; 409 DUPLICATE_*, 422. |
| API-REP-010 | GET | /api/v1/estimates/{id} | Get one estimates with lines and links. | rep.estimates:V | → 200 EstimateRead; 404. |
| API-REP-011 | PATCH | /api/v1/estimates/{id} | Update estimates (draft/editable fields only). | rep.estimates:U | EstimateUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-REP-012 | POST | /api/v1/estimates/{id}/approve | Check approval limit and separation of duties before recording the decision. | rep.estimates:M | ApproveRequest (source ID, version where applicable, parameters) → 200 EstimateRead; 409 INVALID_STATE, 422. Idempotency-Key. |

15.14 M13 Repair desk and parts Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-REP-013 | POST | /api/v1/estimates/{id}/revise | Revise action on estimates. | rep.estimates:M | ReviseRequest (source ID, version where applicable, parameters) → 200 EstimateRead; 409 INVALID_STATE, 422. |
| API-REP-014 | GET | /api/v1/estimates/{id}/history | Read-only view "history" of estimates. | rep.estimates:V | Query parameters → 200 HistoryResponse. |
| API-REP-015 | GET | /api/v1/part-issues | List part issues (paged, filtered, sorted, scoped). | rep.part_issues:V | Query: page, page_size, sort, filter, q → 200 Page[PartIssueListItem]; 401/403/422. |
| API-REP-016 | POST | /api/v1/part-issues | Create part issues (draft for documents). | rep.part_issues:C | PartIssueCreate → 201 PartIssueRead; 409 DUPLICATE_*, 422. |
| API-REP-017 | GET | /api/v1/part-issues/{id} | Get one part issues with lines and links. | rep.part_issues:V | → 200 PartIssueRead; 404. |
| API-REP-018 | POST | /api/v1/part-issues/{id}/issue | Issue action on part issues. | rep.part_issues:M | IssueRequest (source ID, version where applicable, parameters) → 200 PartIssueRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-REP-019 | POST | /api/v1/part-issues/{id}/return | Return action on part issues. | rep.part_issues:M | ReturnRequest (source ID, version where applicable, parameters) → 200 PartIssueRead; 409 INVALID_STATE, 422. |
| API-REP-020 | GET | /api/v1/job-events | List job events (paged, filtered, sorted, scoped). | rep.job_events:V | Query: page, page_size, sort, filter, q → 200 Page[JobEventListItem]; 401/403/422. |
| API-REP-021 | GET | /api/v1/job-events/{id} | Get one job events with lines and links. | rep.job_events:V | → 200 JobEventRead; 404. |
| API-REP-022 | POST | /api/v1/job-events/record | Record action on job events. | rep.job_events:M | RecordRequest (source ID, version where applicable, parameters) → 200 JobEventRead; 409 INVALID_STATE, 422. Idempotency-Key. |

### 15.15 M14 Stocktake and loss review Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-CNT-001 | GET | /api/v1/counts | List counts (paged, filtered, sorted, scoped). | cnt.counts:V | Query: page, page_size, sort, filter, q → 200 Page[CountListItem]; 401/403/422. |
| API-CNT-002 | POST | /api/v1/counts | Create counts (draft for documents). | cnt.counts:C | CountCreate → 201 CountRead; 409 DUPLICATE_*, 422. |
| API-CNT-003 | GET | /api/v1/counts/{id} | Get one counts with lines and links. | cnt.counts:V | → 200 CountRead; 404. |
| API-CNT-004 | PATCH | /api/v1/counts/{id} | Update counts (draft/editable fields only). | cnt.counts:U | CountUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-CNT-005 | POST | /api/v1/counts/{id}/freeze | Freeze action on counts. | cnt.counts:M | FreezeRequest (source ID, version where applicable, parameters) → 200 CountRead; 409 INVALID_STATE, 422. |
| API-CNT-006 | POST | /api/v1/counts/{id}/close | Close action on counts. | cnt.counts:M | CloseRequest (source ID, version where applicable, parameters) → 200 CountRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CNT-007 | GET | /api/v1/counts/{id}/history | Read-only view "history" of counts. | cnt.counts:V | Query parameters → 200 HistoryResponse. |
| API-CNT-008 | GET | /api/v1/observations | List observations (paged, filtered, sorted, scoped). | cnt.observations:V | Query: page, page_size, sort, filter, q → 200 Page[ObservationListItem]; 401/403/422. |
| API-CNT-009 | GET | /api/v1/observations/{id} | Get one observations with lines and links. | cnt.observations:V | → 200 ObservationRead; 404. |
| API-CNT-010 | POST | /api/v1/observations/{id}/recount | Recount action on observations. | cnt.observations:M | RecountRequest (source ID, version where applicable, parameters) → 200 ObservationRead; 409 INVALID_STATE, 422. |
| API-CNT-011 | POST | /api/v1/observations/scan | Scan action on observations. | cnt.observations:M | ScanRequest (source ID, version where applicable, parameters) → 200 ObservationRead; 409 INVALID_STATE, 422. Idempotency-Key. |

15.15 M14 Stocktake and loss review Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-CNT-012 | GET | /api/v1/observations/{id}/history | Read-only view "history" of observations. | cnt.observations:V | Query parameters → 200 HistoryResponse. |
| API-CNT-013 | GET | /api/v1/discrepancies | List discrepancies (paged, filtered, sorted, scoped). | cnt.discrepancies:V | Query: page, page_size, sort, filter, q → 200 Page[DiscrepancieListItem]; 401/403/422. |
| API-CNT-014 | POST | /api/v1/discrepancies | Create discrepancies (draft for documents). | cnt.discrepancies:C | DiscrepancieCreate → 201 DiscrepancieRead; 409 DUPLICATE_*, 422. |
| API-CNT-015 | GET | /api/v1/discrepancies/{id} | Get one discrepancies with lines and links. | cnt.discrepancies:V | → 200 DiscrepancieRead; 404. |
| API-CNT-016 | PATCH | /api/v1/discrepancies/{id} | Update discrepancies (draft/editable fields only). | cnt.discrepancies:U | DiscrepancieUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-CNT-017 | POST | /api/v1/discrepancies/{id}/investigate | Investigate action on discrepancies. | cnt.discrepancies:M | InvestigateRequest (source ID, version where applicable, parameters) → 200 DiscrepancieRead; 409 INVALID_STATE, 422. |
| API-CNT-018 | GET | /api/v1/discrepancies/{id}/history | Read-only view "history" of discrepancies. | cnt.discrepancies:V | Query parameters → 200 HistoryResponse. |
| API-CNT-019 | GET | /api/v1/adjustments | List adjustments (paged, filtered, sorted, scoped). | cnt.adjustments:V | Query: page, page_size, sort, filter, q → 200 Page[AdjustmentListItem]; 401/403/422. |
| API-CNT-020 | POST | /api/v1/adjustments | Create adjustments (draft for documents). | cnt.adjustments:C | AdjustmentCreate → 201 AdjustmentRead; 409 DUPLICATE_*, 422. |
| API-CNT-021 | GET | /api/v1/adjustments/{id} | Get one adjustments with lines and links. | cnt.adjustments:V | → 200 AdjustmentRead; 404. |
| API-CNT-022 | PATCH | /api/v1/adjustments/{id} | Update adjustments (draft/editable fields only). | cnt.adjustments:U | AdjustmentUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |

15.15 M14 Stocktake and loss review Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-CNT-023 | POST | /api/v1/adjustments/{id}/approve | Check approval limit and separation of duties before recording the decision. | cnt.adjustments:M | ApproveRequest (source ID, version where applicable, parameters) → 200 AdjustmentRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-CNT-024 | POST | /api/v1/adjustments/{id}/post | Validate source version, commit once and return the durable posting reference. | cnt.adjustments:M | PostRequest (source ID, version where applicable, parameters) → 200 AdjustmentRead; 409 INVALID_STATE / APPROVAL_REQUIRED, 422. Idempotency-Key. |
| API-CNT-025 | GET | /api/v1/adjustments/{id}/history | Read-only view "history" of adjustments. | cnt.adjustments:V | Query parameters → 200 HistoryResponse. |

### 15.16 M15 Daily finance and accounting Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-FIN-001 | GET | /api/v1/shifts | List shifts (paged, filtered, sorted, scoped). | fin.shifts:V | Query: page, page_size, sort, filter, q → 200 Page[ShiftListItem]; 401/403/422. |
| API-FIN-002 | GET | /api/v1/shifts/{id} | Get one shifts with lines and links. | fin.shifts:V | → 200 ShiftRead; 404. |
| API-FIN-003 | POST | /api/v1/shifts/{id}/close | Close action on shifts. | fin.shifts:M | CloseRequest (source ID, version where applicable, parameters) → 200 ShiftRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-FIN-004 | POST | /api/v1/shifts/start | Start action on shifts. | fin.shifts:M | StartRequest (source ID, version where applicable, parameters) → 200 ShiftRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-FIN-005 | GET | /api/v1/shifts/{id}/history | Read-only view "history" of shifts. | fin.shifts:V | Query parameters → 200 HistoryResponse. |
| API-FIN-006 | GET | /api/v1/cash-entries | List cash entries (paged, filtered, sorted, scoped). | fin.cash_entries:V | Query: page, page_size, sort, filter, q → 200 Page[CashEntrieListItem]; 401/403/422. |
| API-FIN-007 | GET | /api/v1/cash-entries/{id} | Get one cash entries with lines and links. | fin.cash_entries:V | → 200 CashEntrieRead; 404. |
| API-FIN-008 | POST | /api/v1/cash-entries/{id}/reverse | Append a compensating event with the original reference and reason. | fin.cash_entries:M | ReverseRequest (source ID, version where applicable, reason) → 200 CashEntrieRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-FIN-009 | POST | /api/v1/cash-entries/record | Record action on cash entries. | fin.cash_entries:M | RecordRequest (source ID, version where applicable, parameters) → 200 CashEntrieRead; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-FIN-010 | GET | /api/v1/closings | List closings (paged, filtered, sorted, scoped). | fin.closings:V | Query: page, page_size, sort, filter, q → 200 Page[ClosingListItem]; 401/403/422. |
| API-FIN-011 | POST | /api/v1/closings | Create closings (draft for documents). | fin.closings:C | ClosingCreate → 201 ClosingRead; 409 DUPLICATE_*, 422. |
| API-FIN-012 | GET | /api/v1/closings/{id} | Get one closings with lines and links. | fin.closings:V | → 200 ClosingRead; 404. |

15.16 M15 Daily finance and accounting Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-FIN-013 | PATCH | /api/v1/closings/{id} | Update closings (draft/editable fields only). | fin.closings:U | ClosingUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-FIN-014 | POST | /api/v1/closings/{id}/review | Review action on closings. | fin.closings:M | ReviewRequest (source ID, version where applicable, parameters) → 200 ClosingRead; 409 INVALID_STATE, 422. |
| API-FIN-015 | GET | /api/v1/closings/{id}/history | Read-only view "history" of closings. | fin.closings:V | Query parameters → 200 HistoryResponse. |
| API-FIN-016 | GET | /api/v1/journals | List journals (paged, filtered, sorted, scoped). | fin.journals:V | Query: page, page_size, sort, filter, q → 200 Page[JournalListItem]; 401/403/422. |
| API-FIN-017 | GET | /api/v1/journals/{id} | Get one journals with lines and links. | fin.journals:V | → 200 JournalRead; 404. |
| API-FIN-018 | POST | /api/v1/journals/{id}/export | Export action on journals. | fin.journals:M | ExportRequest (source ID, version where applicable, parameters) → 200 JournalRead / 202 job; 409 INVALID_STATE, 422. |

### 15.17 M16 Reporting and governance Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-RPT-001 | GET | /api/v1/report-runs | List report runs (paged, filtered, sorted, scoped). | rpt.report_runs:V | Query: page, page_size, sort, filter, q → 200 Page[ReportRunListItem]; 401/403/422. |
| API-RPT-002 | GET | /api/v1/report-runs/{id} | Get one report runs with lines and links. | rpt.report_runs:V | → 200 ReportRunRead; 404. |
| API-RPT-003 | POST | /api/v1/report-runs/run | Run action on report runs. | rpt.report_runs:M | RunRequest (source ID, version where applicable, parameters) → 200 ReportRunRead / 202 job; 409 INVALID_STATE, 422. |
| API-RPT-004 | GET | /api/v1/report-runs/{id}/history | Read-only view "history" of report runs. | rpt.report_runs:V | Query parameters → 200 HistoryResponse. |
| API-RPT-005 | GET | /api/v1/audit-events | List audit events (paged, filtered, sorted, scoped). | rpt.audit_events:V | Query: page, page_size, sort, filter, q → 200 Page[AuditEventListItem]; 401/403/422. |
| API-RPT-006 | GET | /api/v1/audit-events/{id} | Get one audit events with lines and links. | rpt.audit_events:V | → 200 AuditEventRead; 404. |
| API-RPT-007 | POST | /api/v1/audit-events/{id}/review | Review action on audit events. | rpt.audit_events:M | ReviewRequest (source ID, version where applicable, parameters) → 200 AuditEventRead; 409 INVALID_STATE, 422. |
| API-RPT-008 | GET | /api/v1/imports | List imports (paged, filtered, sorted, scoped). | rpt.imports:V | Query: page, page_size, sort, filter, q → 200 Page[ImportListItem]; 401/403/422. |
| API-RPT-009 | POST | /api/v1/imports | Create imports (draft for documents). | rpt.imports:C | ImportCreate → 201 ImportRead; 409 DUPLICATE_*, 422. |
| API-RPT-010 | GET | /api/v1/imports/{id} | Get one imports with lines and links. | rpt.imports:V | → 200 ImportRead; 404. |
| API-RPT-011 | PATCH | /api/v1/imports/{id} | Update imports (draft/editable fields only). | rpt.imports:U | ImportUpdate + row_version → 200; 409 STALE_VERSION/INVALID_STATE, 422. |
| API-RPT-012 | POST | /api/v1/imports/{id}/validate | Validate action on imports. | rpt.imports:M | ValidateRequest (source ID, version where applicable, parameters) → 200 ImportRead; 409 INVALID_STATE, 422. |

15.17 M16 Reporting and governance Endpoints

| API ID | Method | Endpoint URL | Description | Permission | Request / Response and Status Codes |
| --- | --- | --- | --- | --- | --- |
| API-RPT-013 | POST | /api/v1/imports/{id}/commit | Commit action on imports. | rpt.imports:M | CommitRequest (source ID, version where applicable, parameters) → 200 ImportRead; 409 INVALID_STATE / STALE_VERSION, 422. Idempotency-Key. |
| API-RPT-014 | GET | /api/v1/imports/{id}/history | Read-only view "history" of imports. | rpt.imports:V | Query parameters → 200 HistoryResponse. |
| API-RPT-015 | GET | /api/v1/documents | List documents (paged, filtered, sorted, scoped). | rpt.documents:V | Query: page, page_size, sort, filter, q → 200 Page[DocumentListItem]; 401/403/422. |
| API-RPT-016 | GET | /api/v1/documents/{id} | Get one documents with lines and links. | rpt.documents:V | → 200 DocumentRead; 404. |
| API-RPT-017 | POST | /api/v1/documents/{id}/download | Download action on documents. | rpt.documents:V | DownloadRequest (source ID, version where applicable, parameters) → 200 DocumentRead; 409 INVALID_STATE, 422. |
| API-RPT-018 | POST | /api/v1/documents/generate | Generate action on documents. | rpt.documents:M | GenerateRequest (source ID, version where applicable, parameters) → 200 DocumentRead / 202 job; 409 INVALID_STATE, 422. Idempotency-Key. |
| API-RPT-019 | GET | /api/v1/documents/{id}/history | Read-only view "history" of documents. | rpt.documents:V | Query parameters → 200 HistoryResponse. |

### 15.18 Mixed-basket checkout example

Internal references use short aliases for clarity. The customer buys P10 handset D001 and case C01 at PP01. A bundle discount of USD 21 is distributed to the two items. Each row describes a distinct operation.

| Command | Input evidence | Durable result |
| --- | --- | --- |
| POST /api/v1/carts/open | Register, shift and currency | One open basket. |
| POST /api/v1/cart-lines/scan | Cart key and approved reference for D001, then barcode C01 | One identified handset and one count-based accessory. An alternate handset reference resolves to the first line. |
| POST /api/v1/balances/{id}/reserve | Outlet, version, stock reference, requested quantity and cart | One exclusive claim per unit, with count checks for accessories. |
| POST /api/v1/tenders/{id}/post | USD 99 cash and original shift | USD 300 balance remains against the USD 399 total. |
| POST /api/v1/provider-events/ingest | Verified USD 300 success with unique merchant event | One electronic tender outcome. |
| POST /api/v1/sales/{id}/post | Draft version, approved allocation and settlement references | One receipt, two inventory issues, one handset entitlement and USD 318 cost. |
| POST /api/v1/sale-lines/{id}/reprint | Authorized source line and locale | A copy of the original invoice without new stock or payment entries. |

# 16. Role and Permission Matrix

Module grants set upper limits. Outlet, shift, ownership, approval limits and resource rules in Section 16 further restrict commands.

### 16.1 Roles

| Code | Role | Description |
| --- | --- | --- |
| ADM | System administrator | Assigned duties in stores and access control. |
| CAT | Catalogue manager | Assigned duties in products and compatibility, prices and bundles. |
| STOCK | Stock controller | Assigned duties in devices and identifiers, inventory and transfers, suppliers and receiving, stocktake and loss review, products and compatibility. |
| BUY | Purchasing officer | Assigned duties in suppliers and receiving, trade-ins and used merchandise, devices and identifiers, products and compatibility, payments and credit balances, inventory and transfers. |
| CASH | Cashier | Assigned duties in counter sales and invoices, products and compatibility, devices and identifiers, inventory and transfers, prices and bundles, payments and credit balances, customers and reservations, daily finance and accounting, reporting and governance, returns and exchanges. |
| FIN | Finance officer | Assigned duties in payments and credit balances, daily finance and accounting, returns and exchanges, trade-ins and used merchandise, counter sales and invoices, reporting and governance. |
| SALES | Sales associate | Assigned duties in customers and reservations, products and compatibility, devices and identifiers, prices and bundles, counter sales and invoices, inventory and transfers. |
| SERVICE | Service coordinator | Assigned duties in warranty and supplier claims, devices and identifiers, repair desk and parts, counter sales and invoices, reporting and governance. |
| SUP | Store supervisor | Assigned duties in returns and exchanges, stores and access control, prices and bundles, devices and identifiers, inventory and transfers, counter sales and invoices, payments and credit balances, customers and reservations, warranty and supplier claims, trade-ins and used merchandise, repair desk and parts, stocktake and loss review, daily finance and accounting, suppliers and receiving, reporting and governance. |
| TECH | Repair technician | Assigned duties in repair desk and parts, devices and identifiers, warranty and supplier claims, inventory and transfers. |
| AUD | Inventory auditor | Assigned duties in stocktake and loss review, reporting and governance, inventory and transfers, daily finance and accounting, counter sales and invoices, devices and identifiers, payments and credit balances. |
| SYS | Service worker | Assigned duties in stores and access control, products and compatibility, devices and identifiers, suppliers and receiving, inventory and transfers, prices and bundles, counter sales and invoices, payments and credit balances, customers and reservations, warranty and supplier claims, returns and exchanges, trade-ins and used merchandise, repair desk and parts, stocktake and loss review, daily finance and accounting, reporting and governance. |

### 16.2 Role-by-Module Permission Matrix

| Role | IAM | CAT | DEV | PUR | INV | PRC | POS | PAY | CRM | WAR | RET | TRD | REP | CNT | FIN | RPT |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| System administrator | VCUM | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| Catalogue manager | — | VCUM | — | — | — | VCUM | — | — | — | — | — | — | — | — | — | — |
| Stock controller | — | V | VCUM | VM | VCUM | — | — | — | — | — | — | — | — | VCM | — | — |
| Purchasing officer | — | V | VCM | VCUM | V | — | — | V | — | — | — | VCUM | — | — | — | — |
| Cashier | — | V | V | — | VM | V | VCUM | VCM | VCM | — | VC | — | — | — | VM | VM |
| Finance officer | — | — | — | — | — | — | V | VCUM | — | — | VM | VM | — | — | VCUM | VM |
| Sales associate | — | V | V | — | VM | V | VCM | — | VCUM | — | — | — | — | — | — | — |
| Service coordinator | — | — | V | — | — | — | V | — | — | VCUM | — | — | VCM | — | — | VM |
| Store supervisor | V | — | VM | VM | VM | VM | VM | VM | VM | VM | VCUM | VM | VM | VM | VM | VM |
| Repair technician | — | — | V | — | VM | — | — | — | — | V | — | — | VCUM | — | — | — |
| Inventory auditor | — | — | V | — | V | — | V | V | — | — | — | — | — | VCUM | V | VCUM |
| Service worker | V | V | V | V | VM | V | VM | VM | V | VM | V | V | V | V | V | VM |

Permission catalogue. The backend defines 216 permission codes (one per resource and action letter used by an endpoint). Examples: cat.barcodes:C, cat.barcodes:M, cat.barcodes:U, cat.barcodes:V, cat.compatibility:C, cat.compatibility:M. The full list is generated from the API inventory (Appendix D) and seeded by migration.

### 16.3 Record and field scope

V allows permitted viewing, C creation, U editable changes and M named commands. Every request must also satisfy outlet, role, register, state and purpose requirements. Cashiers can validate a sales scan and settle an assigned drawer without supplier cost access. Service agents can review customer-authorized warranty records. Technicians receive the assigned job and available parts, with no general access to customer transactions.

### 16.4 Independent actions

Require a reviewer different from the initiating user for a restricted discount, inventory adjustment, large trade offer, identity correction or exceptional refund. A repair technician cannot self-certify an unrelated cash transaction. Transfer dispatch and receipt require distinct attributed acknowledgments.

### 16.5 Service and device grants

The payment adapter may accept authenticated provider events. A print agent may retrieve approved store jobs. The reconciliation worker can propose a matched outcome with evidence. A service identity cannot initiate an independent discretionary override or access unrelated personal content.

# 17. Data Validation Rules

Validate hardware identifiers as text using a configured namespace, expected characters and length, plus any approved check digit requirement. Preserve leading zeros. Distinguish a second valid slot from a duplicate device scan. Reject non-integer accessory sales, a serial from another branch, a stale custody revision, or a unit without confirmed sale eligibility. For an accepted credit require matching currency, source event, authorized owner and sufficient balance.

# 18. Error Handling

| Situation | Response | Staff recovery |
| --- | --- | --- |
| Duplicate active identifier | 409, identity review required | Inspect existing device and source evidence before changing any record. |
| Unit already held or sold | 409, current availability | Refresh stock and offer an eligible alternative. |
| Wrong device for warranty | Review required | Match actual unit, sale and original entitlement before opening the claim. |
| Uncertain payment | Pending reference | Reconcile with the provider before taking new funds. |
| Price or variant changed | 409, stale version | Refresh the offer, show the difference and obtain confirmation. |
| Receipt output failed | Posted number preserved | Retry the print job by its original reference. |
| Service release blocked | Missing required evidence | Resolve collection authority, payment or property records and retry. |

# 19. Security Requirements

Use two merchants, two outlets and independent staff profiles for access tests. Check protected customer evidence, full identifiers and supplier costs across search, API, receipt, report, export and diagnostic log surfaces.

| SEC ID | Category | Attribute | Measurable Requirement Specification |
| --- | --- | --- | --- |
| SEC-01 | Authorization | Merchant isolation | Enforce tenant checks and PostgreSQL row policies on merchandise, customer, repair and finance data. |
| SEC-02 | Authorization | Store boundary | Re-evaluate membership and register assignment before each protected store command. |
| SEC-03 | Authorization | Field scope | Restrict full device identifiers, landed cost, margin and repair evidence to explicitly authorized purposes. |
| SEC-04 | Authorization | Cash separation | Bind the cashier, open shift and terminal to every cash movement. |
| SEC-05 | Authorization | Approval separation | Deny self-approval of restricted discounts, trade exceptions, stock write-offs and discretionary refunds. |
| SEC-06 | Authorization | Service scope | Restrict technicians to assigned job details and authorized part movements. |
| SEC-07 | Authorization | Machine principals | Allow provider ingestion and print dispatch only under the appropriate restricted service context. |
| SEC-08 | Authentication | Staff identity | Require each employee to act under an individual identity at shared registers. |
| SEC-09 | Authentication | Privileged changes | Require second-factor evidence for role administration, restricted export and approval-limit changes. |
| SEC-10 | Authentication | Termination | Revoke active credentials after staff suspension or register revocation. |
| SEC-11 | Authentication | Session age | Lock unattended terminal sessions after the approved idle period while preserving server-side work. |
| SEC-12 | Integrity | Normalized identifiers | Validate identifier type and normalization before checking merchant-wide uniqueness. |
| SEC-13 | Integrity | Ownership | Block all retail sales of customer custody, disputed transfers and unreleased returns even if the caller submits a known ID. |
| SEC-14 | Integrity | Signed events | Preserve posted custody evidence and append separately authorized compensating entries for corrections. |
| SEC-15 | Integrity | Replay keys | Reject a previously used operation key with a changed basket, store, tender or currency. |
| SEC-16 | Integrity | Price authority | Resolve item values, allocations, taxes and approval status on the server before commitment. |
| SEC-17 | Payment | Provider integrity | Authenticate provider notifications and reconcile the expected merchant, reference, amount and currency. |

19. Security Requirements

| SEC ID | Category | Attribute | Measurable Requirement Specification |
| --- | --- | --- | --- |
| SEC-18 | Payment | Hosted tender | Collect payment secrets through the chosen provider and store permitted references only. |
| SEC-19 | Payment | Refund scope | Validate the eligible line and remaining tender balance under lock before each refund request. |
| SEC-20 | Payment | Uncertain outcome | Keep pending attempts in reconciliation and require provider inquiry before resubmission. |
| SEC-21 | Privacy | Customer equipment | Record controlled service observations and evidence references. Exclude unlock credentials and copies of private customer content. |
| SEC-22 | Privacy | Notifications | Check current contact purpose and permission before sending offers or service messages. |
| SEC-23 | Privacy | Exports | Require explicit authorization for full-identifier datasets and record the requesting person and purpose. |
| SEC-24 | Storage | Private attachments | Authorize every retrieval of repair photographs, ownership declarations and warranty evidence. |
| SEC-25 | Storage | Retention | Apply approved record-specific retention periods and preserve evidence on active dispute hold. |
| SEC-26 | Operations | Transport | Use authenticated encrypted transport for applications, remote stores and external callbacks. |
| SEC-27 | Operations | Key rotation | Store provider credentials outside application source and rehearse controlled rotation before go-live. |
| SEC-28 | Operations | Logs | Exclude passwords, payment secrets, unmasked identifiers and customer documents from ordinary diagnostic logs. |
| SEC-29 | Operations | Audit evidence | Retain actor, store, source, timestamp and reason for privileged changes and evidence releases. |
| SEC-30 | Operations | Recovery | Keep trial restores isolated from live payment adapters, printers, messaging and normal point-of-sale traffic. |

# 20. Reporting Requirements

Display merchant, store, local interval, cutoff, currency, filters and permission scope. Keep gross merchandise value, historical cost, realized proceeds, refunds and customer liabilities separately reconcilable. Aggregate unit IDs before joining identifier and claim history.

### 20.1 Report Catalogue

| Report ID | Report Title | Domain | Mandatory Parameters | Output Columns and Aggregations |
| --- | --- | --- | --- | --- |
| RPT-01 | Net sales by store | Counter sales and invoices | Authorized branches, local date interval and cutoff | store, category, currency, sold units, net proceeds |
| RPT-02 | Realized margin | Counter sales and invoices | Authorized branches, local date interval and cutoff | model, net proceeds, cost, gross profit, margin percent |
| RPT-03 | Unit lifecycle | Devices and identifiers | Authorized branches, local date interval and cutoff | unit, model, stage, custody, last event |
| RPT-04 | Inventory value | Inventory and transfers | Authorized branches, local date interval and cutoff | store, condition, category, units, carrying value |
| RPT-05 | Accessory attachment | Counter sales and invoices | Authorized branches, local date interval and cutoff | store, associate, phone invoices, attached invoices, percentage |
| RPT-06 | Reorder list | Inventory and transfers | Authorized branches, local date interval and cutoff | SKU, available, reserved, threshold, pending |
| RPT-07 | Transit exceptions | Inventory and transfers | Authorized branches, local date interval and cutoff | origin, destination, unit, elapsed hours, dispute |
| RPT-08 | Tender settlement | Payments and credit balances | Authorized branches, local date interval and cutoff | tender, applied, refund, provider amount, difference |
| RPT-09 | Deposit and credit liability | Customers and reservations | Authorized branches, local date interval and cutoff | customer, currency, deposits, unused credits |
| RPT-10 | Warranty workload | Warranty and supplier claims | Authorized branches, local date interval and cutoff | provider, model, open, approved, declined, age |
| RPT-11 | Distributor service aging | Warranty and supplier claims | Authorized branches, local date interval and cutoff | supplier, case, original unit, replacement, days |
| RPT-12 | Returns by reason | Returns and exchanges | Authorized branches, local date interval and cutoff | model, reason, disposition, refund, currency |
| RPT-13 | Trade-in pipeline | Trade-ins and used merchandise | Authorized branches, local date interval and cutoff | grade, accepted value, release state, age |
| RPT-14 | Repair desk backlog | Repair desk and parts | Authorized branches, local date interval and cutoff | job, custodian, promised date, outstanding amount |
| RPT-15 | Parts consumption | Repair desk and parts | Authorized branches, local date interval and cutoff | job, SKU, issued, returned, net cost |

20.1 Report Catalogue

| Report ID | Report Title | Domain | Mandatory Parameters | Output Columns and Aggregations |
| --- | --- | --- | --- | --- |
| RPT-16 | Count results | Stocktake and loss review | Authorized branches, local date interval and cutoff | location, expected, counted, variance, disposition |
| RPT-17 | Drawer close | Daily finance and accounting | Authorized branches, local date interval and cutoff | register, cashier, currency, expected, counted, variance |
| RPT-18 | Override history | Reporting and governance | Authorized branches, local date interval and cutoff | store, actor, action, reason, approver, outcome |

### 20.2 Report Logic, Sources, Permissions and Currency Treatment

| Report ID | Formulas and logic | Source tables | Permission | Grouping and totals | Currency treatment |
| --- | --- | --- | --- | --- | --- |
| RPT-01 | Sum posted line proceeds less approved confirmed credits at cutoff. Deduplicate refunds per original line. | sales, sale_lines, returns, refunds | pos.sales:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-02 | Net proceeds excluding tax less historical cost of retained sales. Show unavailable margin for zero proceeds. | sale_lines, sales, returns | pos.sale_lines:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-03 | Resolve hardware references to distinct device IDs before sorting lifecycle events. Mask identifiers by default. | devices, identifiers, device_events | dev.devices:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-04 | Value unique owned units at specific cost and count-only goods at approved moving average. Exclude customer property. | balances, devices, receipt_lines | inv.balances:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-05 | Divide phone invoices including an accessory by distinct phone invoices. Count each invoice once. | sales, sale_lines, skus | pos.sales:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-06 | Compare available base units to approved store minimums and show open purchase quantities separately. | balances, skus, purchase_orders | inv.balances:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-07 | Show dispatched units without destination acceptance or documented return at cutoff. | transfers, movements | inv.transfers:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-08 | Compare matched provider amounts and cash movements with applied amounts by currency and reference. | tenders, provider_events, refunds | pay.tenders:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-09 | Aggregate unapplied deposits and remaining store credit independently before grouping by customer. | reservations, deposits, store_credits | crm.reservations:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |

20.2 Report Logic, Sources, Permissions and Currency Treatment

| Report ID | Formulas and logic | Source tables | Permission | Grouping and totals | Currency treatment |
| --- | --- | --- | --- | --- | --- |
| RPT-10 | Group submitted cases by policy and latest decision; count a claim only once. | claims, entitlements, policies | war.claims:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-11 | Compute days since dispatch for unresolved cases. Identify replacements awaiting handover. | supplier_cases, claims | war.supplier_cases:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-12 | Count accepted return quantities separately from confirmed financial settlements. | returns, inspections, refunds | ret.returns:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-13 | Report acquired, declined and blocked units by custody state. Sum accepted acquisition costs once. | intakes, trade_offers, acquisitions | trd.intakes:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-14 | Use latest accepted estimate per job and latest attributable handoff to calculate open age. | jobs, job_events, estimates | rep.jobs:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-15 | Sum issued quantity less returned quantity and apply the original issue cost. | part_issues, jobs | rep.part_issues:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-16 | Compare final reviewed pass with snapshot by unit and quantity SKU. Report unapplied decisions separately. | counts, observations, discrepancies, adjustments | cnt.counts:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-17 | Opening amount plus signed movements equals expected. Counted less expected equals variance. | shifts, cash_entries, closings | fin.shifts:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |
| RPT-18 | Group approved and rejected exceptions by original object and unique decision event. | audit_events, overrides | rpt.audit_events:V | By branch and listed dimensions | Separate monetary columns by currency; display quantities in their base units. |

# 21. Integration Requirements

| ID | Interface | Contract and recovery |
| --- | --- | --- |
| INT-01 | Scan and label adapters | Preserve text, identify barcode namespace and ignore duplicate input events. Offer reviewed manual entry. |
| INT-02 | Hosted payment and QR provider | Authenticate callbacks, compare merchant amount and currency, support original reference lookup and idempotent refund tracking. |
| INT-03 | Receipt and warranty printers | Reuse original source snapshots with protected full identifier policy and authorized copy markers. |
| INT-04 | Distributor service | Match supplier case, source device, replacement unit and approved disposition. Support controlled manual entry when no API exists. |
| INT-05 | Service notifications | Use approved channel and recipient scope with minimal order details and tracked send outcome. |
| INT-06 | Accounting export | Supply currency-balanced rows with original receipt, credit and adjustment references. |
| INT-07 | Private evidence storage | Store checksums and enforce permissions on every retrieval of trade, service and warranty documents. |

# 22. Acceptance Criteria

For each criterion record the actor, starting state, submitted key, expected result and observed effect on both the physical unit and financial records. Use independent approvers and synthetic customer data.

### 22.1 Functional Acceptance Criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
| --- | --- | --- | --- |
| AC-001 | Assign each retail outlet a distinct code within its merchant | FR-001; BR-IAM-01 | Two merchants may use PP01 while one merchant cannot register PP01 twice. |
| AC-002 | Preserve source store details on historical invoices | FR-002; BR-IAM-01 | Renaming a branch does not alter an issued invoice. |
| AC-003 | Bind a register to its authorized store and drawer profile | FR-003; BR-IAM-02 | A terminal paired at PP01 cannot open an SR01 drawer. |
| AC-004 | Revoke posting access on a retired register | FR-004; BR-IAM-02 | A revoked terminal cannot submit the next payment. |
| AC-005 | Revoke active sessions when a staff account is disabled | FR-005 | The disabled user's next request is denied at both stores. |
| AC-006 | Require step-up authentication for privileged administration | FR-006 | A password-only session cannot alter supervisor permissions. |
| AC-007 | Restrict access by store, duty and effective dates | FR-007 | An assigned SR01 technician cannot access PP01 cash reports. |
| AC-008 | Expire temporary access on the recorded boundary | FR-008 | An assignment ending at 17:00 no longer grants access at 17:00. |
| AC-009 | Maintain one model identity with its manufacturer and product family | FR-009; BR-CAT-01 | Two color variants of P10 share the same model record. |
| AC-010 | Retain invoice descriptions after catalogue retirement | FR-010; BR-CAT-01 | Retiring P10 keeps the former description on the original receipt. |
| AC-011 | Configure tracking as IMEI, manufacturer serial or quantity by SKU | FR-011; BR-CAT-02 | A serialized laptop needs a serial while a cable can sell by count. |
| AC-012 | Keep regional and storage variants distinct | FR-012; BR-CAT-02 | 128 GB and 256 GB versions have independent quantities and retail prices. |
| AC-013 | Resolve a product barcode to one active SKU and pack size | FR-013 | Scanning a five-cable pack resolves five base units. |
| AC-014 | Require a unique device scan for serialized merchandise | FR-014 | A model barcode alone cannot complete a phone sale. |
| AC-015 | Maintain reviewed accessory-to-device compatibility records | FR-015 | A case marked for P10 is offered alongside P10 in the basket. |
| AC-016 | Warn about incompatible selections without inventing compatibility | FR-016 | A case explicitly incompatible with P11 prompts a recorded decision. |

22.1 Functional Acceptance Criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
| --- | --- | --- | --- |
| AC-017 | Assign one immutable internal identity per physical device | FR-017; BR-DEV-01 | A dual-SIM phone with two IMEIs contributes exactly one stock unit. |
| AC-018 | Separate customer property, consigned units and merchant inventory | FR-018; BR-DEV-01 | A repair customer's handset cannot be listed as retail stock. |
| AC-019 | Capture identifier values as text and validate their type-specific format | FR-019; BR-DEV-02 | A numeric IMEI fixture with a leading zero retains all 15 digits. |
| AC-020 | Prevent one active hardware identifier from representing multiple device records | FR-020; BR-DEV-02 | A second device attempting to claim the same normalized IMEI is blocked for review. |
| AC-021 | Record physical condition, included accessories and inspection evidence before resale | FR-021 | A used unit missing a required inspection stays unavailable. |
| AC-022 | Keep prior inspections when a later grade is approved | FR-022 | Two dated inspections remain visible after regrading. |
| AC-023 | Trace a physical unit across receipt, movement, sale, return and replacement | FR-023 | A lookup by either linked IMEI returns the same ordered timeline. |
| AC-024 | Restrict identity corrections to reviewed, attributable evidence | FR-024 | A corrected scan preserves the original recorded value, approver and reason. |
| AC-025 | Serial-only products | FR-025 | A noncellular laptop with one approved serial appears as one sellable unit and requires no IMEI. |
| AC-026 | Identity conflict review | FR-026 | Two cartons submitted under one active identifier cannot create two saleable units. The conflict retains both receiving references. |
| AC-027 | Allow purchasing only from approved suppliers | FR-027; BR-PUR-01 | A suspended distributor cannot receive a new order. |
| AC-028 | Preserve historic purchase and supplier warranty references | FR-028; BR-PUR-01 | Changing a supplier name leaves the original receiving document unchanged. |
| AC-029 | Approve quantity, SKU and cost before a standard receipt | FR-029; BR-PUR-02 | An unapproved PO cannot post a delivery. |
| AC-030 | Track the remaining quantity on a partial shipment | FR-030; BR-PUR-02 | Receiving seven of ten phones leaves three outstanding. |
| AC-031 | Deduplicate a supplier delivery by merchant, supplier and source reference | FR-031 | Two submissions of DN17 create one posted receipt. |
| AC-032 | Separate inspection holds from sellable on-hand | FR-032 | A delivery of five with one mismatch yields four sellable and one held device. |
| AC-033 | Reconcile unique device count with accepted serialized quantity | FR-033; BR-PUR-04 | Three IMEI values across two dual-capable phones cannot count as three devices. |
| AC-034 | Allocate landed cost using the selected purchase basis | FR-034; BR-PUR-04 | USD 600 for two equal-cost phones plus USD 20 freight yields USD 310 per unit. |

22.1 Functional Acceptance Criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
| --- | --- | --- | --- |
| AC-035 | Separate display stock, back room, demo units, returns and workshop custody | FR-035; BR-INV-01 | A demo cabinet item remains physically present but excluded from normal selling. |
| AC-036 | Block location retirement while units or quantities remain | FR-036; BR-INV-01 | One cable remaining prevents closure of its bin. |
| AC-037 | Reserve specific devices and finite accessory quantities atomically | FR-037; BR-INV-02 | Two tills reserving the same phone produce one successful claim. |
| AC-038 | Protect a newer reservation from stale release requests | FR-038; BR-INV-02 | Expiry of an earlier hold cannot release a phone now claimed by another cart. |
| AC-039 | Append linked stock events for every custody change | FR-039 | A transfer and sale retain distinct origin, destination, user and source references. |
| AC-040 | Correct committed movements through compensating entries | FR-040 | One reversed cable receipt retains both events and restores the earlier quantity. |
| AC-041 | Retain per-device transit custody between stores | FR-041 | A dispatched phone becomes unavailable to both retail counters until accepted. |
| AC-042 | Identify the exact missing unit in a partial transfer | FR-042 | Accepting two of three phones leaves the third serial in dispute. |
| AC-043 | Accessory valuation | FR-043 | Ten cables at USD 2 plus ten at USD 3 produce 20 units at USD 2.50 each and USD 50 total carrying value. |
| AC-044 | Reorder threshold | FR-044 | Twelve cases with four reserved leave eight available and trigger a threshold of ten. Incoming stock remains separate. |
| AC-045 | Resolve the active price by variant, channel, currency and store | FR-045; BR-PRC-01 | At PP01 the 128 GB fixture phone sells for USD 400 regardless of its 256 GB sibling's price. |
| AC-046 | Keep prior sale prices unchanged after a catalogue update | FR-046; BR-PRC-01 | Increasing tomorrow's price to USD 420 leaves today's USD 400 line intact. |
| AC-047 | Validate component availability before reserving a complete bundle | FR-047; BR-PRC-02 | A missing required case prevents a complete phone-and-case bundle from being posted. |
| AC-048 | Preserve each component's allocated value for later returns | FR-048; BR-PRC-02 | A USD 420 basket reduced by USD 21 allocates USD 380 to the phone and USD 19 to the case. |
| AC-049 | Apply eligible promotions once under the configured stacking rule | FR-049 | A USD 21 promotion on a USD 420 eligible basket yields USD 399. |
| AC-050 | Exclude a promotion at its end instant | FR-050 | A promotion ending at 12:00 is unavailable at 12:00. |
| AC-051 | Require independent review for restricted price changes | FR-051 | A cashier cannot approve their own below-floor sale. |
| AC-052 | Hide procurement cost from unauthorized users during review | FR-052 | A cashier sees the approval result without seeing the supplier cost. |

22.1 Functional Acceptance Criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
| --- | --- | --- | --- |
| AC-053 | Hold a mixed basket with named devices and quantity accessories | FR-053; BR-POS-01 | One handset and two cables claim one exact unit and two available cable units. |
| AC-054 | Refresh expired or changed claims before taking payment | FR-054; BR-POS-01 | An expired phone reservation requires a fresh availability check. |
| AC-055 | Resolve an IMEI or serial to its eligible SKU, condition and location | FR-055; BR-POS-02 | Scanning the second IMEI of the same phone leaves one handset in the basket. |
| AC-056 | Enforce integer base quantities for count-only accessories | FR-056; BR-POS-02 | An attempted sale of 1.5 cases fails before tender. |
| AC-057 | Commit paid sale, device ownership, inventory cost, warranty and receipt job atomically | FR-057 | A USD 399 payment posts one sale, two component issues and one handset warranty under the fixture policy. |
| AC-058 | Protect a posted invoice from direct amount edits | FR-058 | Changing a finalized USD 399 invoice requires an authorized linked correction. |
| AC-059 | Freeze sold serial, accessory allocation, coverage and actual historical cost on each line | FR-059; BR-POS-04 | A USD 380 phone line retains its USD 310 cost after a supplier price increase. |
| AC-060 | Generate a receipt copy without issuing stock again | FR-060; BR-POS-04 | Three reprints preserve the original number and one device sale. |
| AC-061 | Historical cost and margin | FR-061 | A USD 399 basket with USD 310 and USD 8 costs yields USD 81 gross profit and 20.30 percent gross margin. |
| AC-062 | Recover an uncertain checkout | FR-062 | Replaying a completed sale prints the existing invoice and preserves the one unit issue. Changing the device returns a conflict. |
| AC-063 | Allow split tender against the exact outstanding balance | FR-063; BR-PAY-01 | USD 99 cash plus USD 300 verified QR settles USD 399. |
| AC-064 | Show cash received, applied amount and change separately | FR-064; BR-PAY-01 | USD 400 cash against USD 399 yields USD 1 change. |
| AC-065 | Verify merchant, amount, currency and event identity before applying remote funds | FR-065; BR-PAY-02 | A USD 299 callback cannot complete a USD 300 intent. |
| AC-066 | Reconcile a capture received after stock reservation expiry | FR-066; BR-PAY-02 | The provider amount remains traceable without issuing a device now owned by another sale. |
| AC-067 | Snapshot conversion direction, date and rate per tender | FR-067 | At illustrative KHR 4000 per USD the USD 399 sale equals KHR 1596000. |
| AC-068 | Reject missing or nonpositive conversion rates | FR-068 | No converted tender can post with a zero rate. |
| AC-069 | Issue a customer-bound credit only from an authorized business event | FR-069; BR-PAY-04 | An approved USD 100 trade credit lowers USD 399 due to USD 299. |

22.1 Functional Acceptance Criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
| --- | --- | --- | --- |
| AC-070 | Serialize competing credit redemptions | FR-070; BR-PAY-04 | Two USD 80 attempts against USD 100 cannot both succeed. |
| AC-071 | Support identified and walk-in customers under the configured sale policy | FR-071; BR-CRM-01 | A cable cash sale is permitted without a named account. |
| AC-072 | Review possible duplicates without merging solely on phone number | FR-072; BR-CRM-01 | Two family members sharing a phone retain distinct histories. |
| AC-073 | Keep service updates separate from marketing choices | FR-073; BR-CRM-02 | Withdrawing promotions leaves an independently requested repair update eligible. |
| AC-074 | Recheck consent at send time | FR-074; BR-CRM-02 | A queued advertisement is suppressed after withdrawal. |
| AC-075 | Distinguish a preorder request from a reserved physical unit | FR-075 | An unallocated preorder claims zero identified stock until a unit is assigned. |
| AC-076 | Block another sale once a specific device is committed | FR-076 | A different store cashier cannot sell the identified reserved handset. |
| AC-077 | Keep preorder funds as a customer liability until application or return | FR-077 | A USD 50 deposit against USD 399 leaves USD 349 at collection. |
| AC-078 | Prevent repeated application of the original deposit | FR-078 | A second application attempt cannot reduce the USD 349 remainder again. |
| AC-079 | Version manufacturer and store coverage independently | FR-079; BR-WAR-01 | A twelve-month supplier policy can coexist with a distinct store policy. |
| AC-080 | Preserve terms in effect at the original sale | FR-080; BR-WAR-01 | Editing coverage for new stock leaves prior entitlements unchanged. |
| AC-081 | Bind warranty evidence to the actual sold unit and invoice | FR-081; BR-WAR-02 | Either linked IMEI retrieves the same handset entitlement after staff authorization. |
| AC-082 | Apply the approved inclusive-start and exclusive-end check | FR-082; BR-WAR-02 | An entitlement ending before 2027-12-12 is eligible on 2027-12-11 and expired on 2027-12-12. |
| AC-083 | Record coverage review separately from automatic date eligibility | FR-083 | An in-period complaint remains pending until the authorized reviewer records a decision. |
| AC-084 | Retain the rejection reason and customer disposition | FR-084 | A rejected claim can link to an independently approved paid-service quotation. |
| AC-085 | Track supplier return authorization, custody and outcome by device | FR-085 | Dispatch to a distributor shows the original unit as supplier-held. |
| AC-086 | Link a manufacturer replacement without rewriting the original sale | FR-086 | The replacement identifier resolves to its predecessor and the documented coverage decision. |
| AC-087 | Replacement coverage decision | FR-087 | D009 remains pending when coverage is undecided. A confirmed carry-forward preserves D001's prior end date. |

22.1 Functional Acceptance Criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
| --- | --- | --- | --- |
| AC-088 | Service lookup visibility | FR-088 | An ordinary result shows the last four digits only, and the authorized detail access records the actor and purpose. |
| AC-089 | Check returned device identity against the sold line and entitlement | FR-089; BR-RET-01 | A different phone of the same model cannot satisfy the return. |
| AC-090 | Limit quantity accessory returns to the unreturned balance | FR-090; BR-RET-01 | Two previously returned cables against a three-unit line leave one eligible. |
| AC-091 | Quarantine returned products pending inspection and disposition | FR-091; BR-RET-02 | An accepted phone return cannot immediately appear as factory-new stock. |
| AC-092 | Record missing bundled accessories before authorizing resale | FR-092; BR-RET-02 | A missing charger remains visible in the accepted open-box checklist. |
| AC-093 | Cap a component refund at the approved original allocation less prior credits | FR-093; BR-RET-03 | A case allocated USD 19 cannot automatically refund its USD 20 shelf price. |
| AC-094 | Recover uncertain refunds by original provider reference | FR-094; BR-RET-03 | A provider timeout followed by success posts one refund only. |
| AC-095 | Secure the replacement unit before releasing a customer entitlement | FR-095 | An unavailable replacement leaves the original transaction intact. |
| AC-096 | Settle an approved price difference and link both device histories | FR-096 | A USD 420 replacement less a USD 380 handset credit requires USD 40. |
| AC-097 | Record temporary custody and customer authorization before appraisal | FR-097; BR-TRD-01 | An intake acknowledgment produces zero merchant-owned stock. |
| AC-098 | Retain evidence of customer collection after a declined offer | FR-098; BR-TRD-01 | A declined unit leaves custody with one recorded release. |
| AC-099 | Require recorded condition and ownership-review outcomes before an offer | FR-099; BR-TRD-02 | An incomplete checklist cannot produce an approved acquisition. |
| AC-100 | Keep personal content outside the condition checklist | FR-100; BR-TRD-02 | The approved fixture includes condition and accessories without private files or account credentials. |
| AC-101 | Require customer acceptance of the exact offer and its validity period | FR-101 | An expired USD 100 offer requires renewed customer confirmation. |
| AC-102 | Prevent payment or inventory acquisition after decline | FR-102 | A declined offer produces no credit or supplier payable. |
| AC-103 | Acquire the accepted used unit once with its own carrying cost | FR-103; BR-TRD-04 | A USD 100 trade accepted twice by retry yields one USD 100 stock event and one settlement. |
| AC-104 | Gate resale on completed custody, data-clearance evidence and condition approval | FR-104; BR-TRD-04 | An acquired unit lacking required clearance remains unavailable to the POS. |

22.1 Functional Acceptance Criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
| --- | --- | --- | --- |
| AC-105 | Issue a repair acknowledgment naming the correct device and accessories | FR-105; BR-REP-01 | The intake record identifies one device, one charger and its documented condition. |
| AC-106 | Verify collection authority and approved settlement before handover | FR-106; BR-REP-01 | An unsigned release with an outstanding charge remains pending. |
| AC-107 | Preserve customer acceptance against a particular estimate revision | FR-107; BR-REP-02 | Acceptance of revision 1 cannot authorize additional work in revision 2. |
| AC-108 | Separate parts and labor in the customer estimate | FR-108; BR-REP-02 | USD 30 parts plus USD 15 labor yields USD 45 total before tax. |
| AC-109 | Issue components from available shop stock to an authorized service job | FR-109; BR-REP-03 | Issuing one part against quantity five leaves four available. |
| AC-110 | Return unused parts through a linked stock event | FR-110; BR-REP-03 | One accepted unused part restores the balance to five without deleting its issue. |
| AC-111 | Track each intake, technician assignment, quality review and release | FR-111 | A collection record identifies the releasing employee and authorized collector. |
| AC-112 | Prevent duplicate delivery and duplicate charging | FR-112 | A repeated completion event retains one handover and one service charge. |
| AC-113 | Freeze a selected location or reconcile movements to an explicit cutoff | FR-113; BR-CNT-01 | A transfer after cutoff is not mistaken for a missing device at cutoff. |
| AC-114 | Keep expected quantities hidden during the first pass | FR-114; BR-CNT-01 | A blind count screen omits book values and expected quantities. |
| AC-115 | Count a device once per pass regardless of identifier used | FR-115; BR-CNT-02 | Scanning both IMEIs of the same unit produces one observation and one duplicate warning. |
| AC-116 | Record quantity accessories independently of identified units | FR-116; BR-CNT-02 | A count of 30 cables does not add 30 serialized device records. |
| AC-117 | Distinguish wrong location, missing stock, unidentified units and quantity differences | FR-117 | A phone found at the wrong store creates a location investigation. |
| AC-118 | Preserve unresolved ownership questions outside saleable stock | FR-118 | An unrecognized handset cannot enter available inventory through a blind count alone. |
| AC-119 | Require independent approval for inventory loss and corrections | FR-119 | The original counter cannot approve their own device shortage. |
| AC-120 | Issue a single compensating movement after authorization | FR-120 | Retrying the same approved two-cable shortage posts one minus-two adjustment. |
| AC-121 | Enforce one open drawer per register and currency | FR-121; BR-FIN-01 | Two simultaneous requests to open the same USD drawer create one shift. |
| AC-122 | Maintain separate currency totals for a dual-currency till | FR-122; BR-FIN-01 | KHR receipts never inflate physical USD counts. |

22.1 Functional Acceptance Criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
| --- | --- | --- | --- |
| AC-123 | Post cash receipts and authorized payouts as signed entries | FR-123; BR-FIN-02 | A USD 99 cash portion adds exactly USD 99 to expected drawer cash. |
| AC-124 | Exclude QR clearing from the cash count | FR-124; BR-FIN-02 | The USD 300 electronic portion has zero effect on physical cash. |
| AC-125 | Calculate variance as counted cash less expected cash | FR-125; BR-FIN-03 | USD 50 float plus USD 99 cash less USD 10 payout gives USD 139 expected and USD 138 counted gives minus USD 1. |
| AC-126 | Require supervisor disposition for an unexplained difference | FR-126; BR-FIN-03 | An unresolved shortage stays pending review. |
| AC-127 | Export balanced sale and cost entries per event and currency | FR-127 | USD 399 sales and USD 318 historical cost produce USD 717 debits and credits each. |
| AC-128 | Preserve stable source references across exports | FR-128 | Re-exporting an unchanged day creates no additional journal IDs. |
| AC-129 | Restrict reports to authorized outlets and field permissions | FR-129; BR-RPT-01 | A cashier cannot export supplier costs or chain-wide gross margins. |
| AC-130 | Retain the cutoff and filter snapshot for each run | FR-130; BR-RPT-01 | A later refund leaves the earlier report reproducible. |
| AC-131 | Record identity corrections, cost changes, approvals and warranty decisions | FR-131; BR-RPT-02 | A stock identity correction retains the original reference and independent approver. |
| AC-132 | Mask customer details and full hardware identifiers outside authorized detail views | FR-132; BR-RPT-02 | A general management log exposes only the last four identifier digits. |
| AC-133 | Validate phone identities, serials and accessory counts before legacy import | FR-133 | A conflicting active identifier blocks its affected batch. |
| AC-134 | Replay an accepted batch using stable source keys | FR-134 | Reimporting ten accepted devices adds zero duplicates. |
| AC-135 | Produce authorized receipts, warranty slips and repair acknowledgments from snapshots | FR-135 | The Khmer and English copies refer to the same original sale and device. |
| AC-136 | Recheck permissions before private evidence downloads | FR-136 | A former store employee cannot download a customer repair receipt. |

### 22.2 Non-Functional and Security Acceptance Criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
| --- | --- | --- | --- |
| AC-NFR-01 | Performance: Concurrent users | NFR-01 | Proposed pilot load is 40 tills, 15 service users and ten reporting users across five stores for 30 minutes. Server errors remain below 1%. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |

22.2 Non-Functional and Security Acceptance Criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
| --- | --- | --- | --- |
| AC-NFR-02 | Performance: Large dataset handling | NFR-02 | On 200,000 devices, 500,000 invoices and 3 million movement events, exact scoped identifier search completes within 1 second at p95. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-03 | Performance: Basket scan | NFR-03 | Resolve a valid unit to its price, store and sale state within 800 ms at p95 under reference load. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-04 | Performance: Cash posting | NFR-04 | Commit ten mixed items within 2 seconds at p95 excluding local printer delays. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-05 | Performance: Warranty retrieval | NFR-05 | Retrieve the linked sale and entitlement summary within 2 seconds at p95 for 100 sampled lookups. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-06 | Performance: Count uploads | NFR-06 | Validate a batch of 5,000 count observations within 60 seconds in the pilot environment. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-07 | Performance: Inventory report | NFR-07 | A 50,000-row private report acknowledges within 2 seconds and completes within five minutes under reference load. Verified by: Load test (k6/Locust) on the reference dataset; results recorded per endpoint. |
| AC-NFR-08 | Availability: Store trading | NFR-08 | Proposed monthly availability for sale and lookup endpoints is 99.5% during agreed operating hours. Verified by: Monitoring report over a 30-day pilot. |
| AC-NFR-09 | Availability: Printer outage | NFR-09 | A 30-minute output outage preserves all committed receipts for later retrieval. Verified by: Monitoring report over a 30-day pilot. |
| AC-NFR-10 | Reliability: Double sale | NFR-10 | For 100 attempts at one unit through multiple identifiers, at most one active claim commits. Verified by: Fault-injection and restore tests. |
| AC-NFR-11 | Reliability: Bundle rollback | NFR-11 | Twenty interrupted mixed-basket postings leave no unowned partial allocations. Verified by: Fault-injection and restore tests. |
| AC-NFR-12 | Reliability: Provider replay | NFR-12 | One hundred repeated success notifications produce a single settled tender against the intended sale. Verified by: Fault-injection and restore tests. |
| AC-NFR-13 | Reliability: Unknown capture | NFR-13 | Every simulated uncertain capture retains the original reference and a visible reconciliation state. Verified by: Fault-injection and restore tests. |
| AC-NFR-14 | Reliability: Repair handover | NFR-14 | Five simultaneous completion requests produce one release record for an eligible job. Verified by: Fault-injection and restore tests. |
| AC-NFR-15 | Reliability: Transfer recovery | NFR-15 | A failed destination acknowledgment leaves each unresolved unit in transit or dispute with a sending reference. Verified by: Fault-injection and restore tests. |

22.2 Non-Functional and Security Acceptance Criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
| --- | --- | --- | --- |
| AC-NFR-16 | Scalability: Holiday peaks | NFR-16 | At double the baseline scan load and scaled API capacity, p95 exact lookup remains below 2 seconds. Verified by: Scale-out test adding API replicas. |
| AC-NFR-17 | Maintainability: Compatibility | NFR-17 | Every release reruns dual-identifier, serial-only and quantity-only sale and return cases. Verified by: CI quality gates and code review checklist. |
| AC-NFR-18 | Maintainability: Migration | NFR-18 | Demonstrate one forward upgrade and a rollback rehearsal against representative historical records per release. Verified by: CI quality gates and code review checklist. |
| AC-NFR-19 | Usability: Counter efficiency | NFR-19 | Four of five trained staff complete a phone and case cash sale within 90 seconds. Verified by: UAT timed tasks with 5 trained users. |
| AC-NFR-20 | Usability: After-sales lookup | NFR-20 | Four of five service agents locate a unit and its current warranty evidence within 45 seconds using an authorized identifier. Verified by: UAT timed tasks with 5 trained users. |
| AC-NFR-21 | Usability: Repair intake | NFR-21 | Complete a two-accessory repair receipt in under three minutes for four of five trained intake staff. Verified by: UAT timed tasks with 5 trained users. |
| AC-NFR-22 | Accessibility: Keyboard | NFR-22 | Complete sale lookup, quantity edit, payment and receipt retrieval with a keyboard. Verified by: axe automated scan and manual keyboard review. |
| AC-NFR-23 | Accessibility: Device states | NFR-23 | Available, reserved, returned, demo and customer-owned records have distinct text labels in every stock search. Verified by: axe automated scan and manual keyboard review. |
| AC-NFR-24 | Accessibility: Zoom | NFR-24 | At 200% browser zoom the payment summary and all decision controls remain reachable. Verified by: axe automated scan and manual keyboard review. |
| AC-NFR-25 | Compatibility: Barcode devices | NFR-25 | Fifty scans on each approved reader preserve leading zeros and produce no unintended double additions. Verified by: Cross-browser and device test matrix. |
| AC-NFR-26 | Compatibility: Print profiles | NFR-26 | Verify serial references and totals in ten bilingual thermal receipts and ten A4 warranty slips without clipping. Verified by: Cross-browser and device test matrix. |
| AC-NFR-27 | Localization: Khmer | NFR-27 | A native reviewer checks 20 product and customer names and at least five service-document fixtures. Verified by: Visual regression with Khmer sample set; native review. |
| AC-NFR-28 | Localization: Date handling | NFR-28 | Store UTC event times and reproduce the approved local warranty boundary for all month-end and leap-day fixtures. Verified by: Visual regression with Khmer sample set; native review. |
| AC-NFR-29 | Localization: Currency | NFR-29 | Reproduce tender currency, applied value, rate and change in all approved dual-currency examples. Verified by: Visual regression with Khmer sample set; native review. |

22.2 Non-Functional and Security Acceptance Criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
| --- | --- | --- | --- |
| AC-NFR-30 | Data: Unit uniqueness | NFR-30 | Every active normalized identifier in the test import resolves to exactly one tenant-owned device. Verified by: Schema CI check and unit tests. |
| AC-NFR-31 | Data: Stock position | NFR-31 | For 100 sampled physical units, current custody matches the last effective posted movement. Verified by: Schema CI check and unit tests. |
| AC-NFR-32 | Data: Cost preservation | NFR-32 | A later supplier price change alters none of the 50 sampled historical sale margins. Verified by: Schema CI check and unit tests. |
| AC-NFR-33 | Data: Opening import | NFR-33 | Replaying 5,000 stable source keys produces zero duplicate devices or quantity movements. Verified by: Schema CI check and unit tests. |
| AC-NFR-34 | Privacy: Display masking | NFR-34 | All general inventory and management list views hide full device identifiers by default. Verified by: Access review and log inspection. |
| AC-NFR-35 | Privacy: Repair content | NFR-35 | No repair or trade intake fixture requires a device password or private customer file. Verified by: Access review and log inspection. |
| AC-NFR-36 | Auditability: Returns | NFR-36 | Trace each of 30 sampled credits to the item allocation, supervisor decision and original settlement. Verified by: Audit coverage test per event type. |
| AC-NFR-37 | Auditability: Replacement chains | NFR-37 | Resolve ten multi-event supplier replacements to the original unit, successor and service disposition. Verified by: Audit coverage test per event type. |
| AC-NFR-38 | Operability: Exception age | NFR-38 | Alert the store lead within five minutes after the approved overdue transfer or unresolved payment threshold. Verified by: Dashboard and alert test. |
| AC-NFR-39 | Operability: Daily drift | NFR-39 | Run a daily custody comparison and report each duplicate active position with its affected references. Verified by: Dashboard and alert test. |
| AC-NFR-40 | Operability: Pending service | NFR-40 | Show all open jobs overdue at the local cutoff in an assigned service queue. Verified by: Dashboard and alert test. |
| AC-NFR-41 | Backup: Recovery point | NFR-41 | Proposed database recovery point is within 15 minutes of the rehearsal outage. Verified by: Monthly restore test record. |
| AC-NFR-42 | Backup: Recovery time | NFR-42 | Recover an isolated pilot merchant including its warranty and repair documents within four hours. Verified by: Monthly restore test record. |
| AC-NFR-43 | Deployment: Pilot gate | NFR-43 | Pass one receipt, dual-SIM sale, provider retry, device return, service collection and cash close on each pilot configuration. Verified by: Image scan and deployment rehearsal. |
| AC-NFR-44 | Portability: On-premises | NFR-44 | Install the approved image set on a clean supported host and complete a cross-store stock transfer test. Verified by: On-premises install rehearsal. |

22.2 Non-Functional and Security Acceptance Criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
| --- | --- | --- | --- |
| AC-NFR-45 | Supportability: Incident lookup | NFR-45 | Locate a disputed sale, its device and all associated tender outcomes within five minutes from an invoice number. Verified by: Error trace exercise. |
| AC-SEC-01 | Authorization: Merchant isolation | SEC-01 | Enforce tenant checks and PostgreSQL row policies on merchandise, customer, repair and finance data. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-02 | Authorization: Store boundary | SEC-02 | Re-evaluate membership and register assignment before each protected store command. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-03 | Authorization: Field scope | SEC-03 | Restrict full device identifiers, landed cost, margin and repair evidence to explicitly authorized purposes. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-04 | Authorization: Cash separation | SEC-04 | Bind the cashier, open shift and terminal to every cash movement. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-05 | Authorization: Approval separation | SEC-05 | Deny self-approval of restricted discounts, trade exceptions, stock write-offs and discretionary refunds. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-06 | Authorization: Service scope | SEC-06 | Restrict technicians to assigned job details and authorized part movements. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-07 | Authorization: Machine principals | SEC-07 | Allow provider ingestion and print dispatch only under the appropriate restricted service context. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-08 | Authentication: Staff identity | SEC-08 | Require each employee to act under an individual identity at shared registers. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-09 | Authentication: Privileged changes | SEC-09 | Require second-factor evidence for role administration, restricted export and approval-limit changes. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-10 | Authentication: Termination | SEC-10 | Revoke active credentials after staff suspension or register revocation. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-11 | Authentication: Session age | SEC-11 | Lock unattended terminal sessions after the approved idle period while preserving server-side work. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-12 | Integrity: Normalized identifiers | SEC-12 | Validate identifier type and normalization before checking merchant-wide uniqueness. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |

22.2 Non-Functional and Security Acceptance Criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
| --- | --- | --- | --- |
| AC-SEC-13 | Integrity: Ownership | SEC-13 | Block all retail sales of customer custody, disputed transfers and unreleased returns even if the caller submits a known ID. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-14 | Integrity: Signed events | SEC-14 | Preserve posted custody evidence and append separately authorized compensating entries for corrections. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-15 | Integrity: Replay keys | SEC-15 | Reject a previously used operation key with a changed basket, store, tender or currency. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-16 | Integrity: Price authority | SEC-16 | Resolve item values, allocations, taxes and approval status on the server before commitment. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-17 | Payment: Provider integrity | SEC-17 | Authenticate provider notifications and reconcile the expected merchant, reference, amount and currency. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-18 | Payment: Hosted tender | SEC-18 | Collect payment secrets through the chosen provider and store permitted references only. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-19 | Payment: Refund scope | SEC-19 | Validate the eligible line and remaining tender balance under lock before each refund request. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-20 | Payment: Uncertain outcome | SEC-20 | Keep pending attempts in reconciliation and require provider inquiry before resubmission. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-21 | Privacy: Customer equipment | SEC-21 | Record controlled service observations and evidence references. Exclude unlock credentials and copies of private customer content. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-22 | Privacy: Notifications | SEC-22 | Check current contact purpose and permission before sending offers or service messages. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-23 | Privacy: Exports | SEC-23 | Require explicit authorization for full-identifier datasets and record the requesting person and purpose. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-24 | Storage: Private attachments | SEC-24 | Authorize every retrieval of repair photographs, ownership declarations and warranty evidence. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |

22.2 Non-Functional and Security Acceptance Criteria

| AC ID | Capability | Traces To | Measurable Acceptance Criterion |
| --- | --- | --- | --- |
| AC-SEC-25 | Storage: Retention | SEC-25 | Apply approved record-specific retention periods and preserve evidence on active dispute hold. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-26 | Operations: Transport | SEC-26 | Use authenticated encrypted transport for applications, remote stores and external callbacks. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-27 | Operations: Key rotation | SEC-27 | Store provider credentials outside application source and rehearse controlled rotation before go-live. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-28 | Operations: Logs | SEC-28 | Exclude passwords, payment secrets, unmasked identifiers and customer documents from ordinary diagnostic logs. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-29 | Operations: Audit evidence | SEC-29 | Retain actor, store, source, timestamp and reason for privileged changes and evidence releases. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |
| AC-SEC-30 | Operations: Recovery | SEC-30 | Keep trial restores isolated from live payment adapters, printers, messaging and normal point-of-sale traffic. Verified by: ASVS 5.0 L2 checklist item review, automated security tests and penetration test report. |

# 23. Test Scenarios (Given-When-Then)

Use a dual-identifier phone, a serial-only laptop and quantity-tracked cases. Exercise simultaneous registers, stale store claims, shipment discrepancies and provider timeouts. Tests describe the proposed acceptance plan for the implementation.

In addition to the scenarios below, every acceptance criterion in Section 22 is executed as an acceptance test case with ID AT-NNN equal to its AC number (e.g. AT-045 verifies AC-045 and FR-045); the traceability matrix lists both.

### 23.1 Stores and access control

TS-001 — Assign each retail outlet a distinct code within its merchant (Negative; traces: FR-001; BR-IAM-01)

GIVEN the system administrator is assigned to PP01 and the relevant outlets records are in scope,

WHEN the user attempts to assign each retail outlet a distinct code within its merchant,

THEN Two merchants may use PP01 while one merchant cannot register PP01 twice.

TS-002 — Bind a register to its authorized store and drawer profile (Negative; traces: FR-003; BR-IAM-02)

GIVEN the system administrator is assigned to PP01 and the relevant terminals records are in scope,

WHEN the user attempts to bind a register to its authorized store and drawer profile,

THEN A terminal paired at PP01 cannot open an SR01 drawer.

TS-003 — Revoke active sessions when a staff account is disabled (Negative; traces: FR-005; no rule)

GIVEN the system administrator is assigned to PP01 and the relevant users records are in scope,

WHEN the user attempts to revoke active sessions when a staff account is disabled,

THEN The disabled user's next request is denied at both stores.

TS-004 — Restrict access by store, duty and effective dates (Negative; traces: FR-007; no rule)

GIVEN the system administrator is assigned to PP01 and the relevant grants records are in scope,

WHEN the user attempts to restrict access by store, duty and effective dates,

THEN An assigned SR01 technician cannot access PP01 cash reports.

### 23.2 Products and compatibility

TS-005 — Maintain one model identity with its manufacturer and product family (Positive; traces: FR-009; BR-CAT-01)

GIVEN the catalogue manager is assigned to PP01 and the relevant models records are in scope,

WHEN the user attempts to maintain one model identity with its manufacturer and product family,

THEN Two color variants of P10 share the same model record.

TS-006 — Configure tracking as IMEI, manufacturer serial or quantity by SKU (Positive; traces: FR-011; BR-CAT-02)

GIVEN the catalogue manager is assigned to PP01 and the relevant skus records are in scope,

WHEN the user attempts to configure tracking as IMEI, manufacturer serial or quantity by SKU,

THEN A serialized laptop needs a serial while a cable can sell by count.

TS-007 — Resolve a product barcode to one active SKU and pack size (Positive; traces: FR-013; no rule)

GIVEN the catalogue manager is assigned to PP01 and the relevant barcodes records are in scope,

WHEN the user attempts to resolve a product barcode to one active SKU and pack size,

THEN Scanning a five-cable pack resolves five base units.

TS-008 — Maintain reviewed accessory-to-device compatibility records (Positive; traces: FR-015; no rule)

GIVEN the catalogue manager is assigned to PP01 and the relevant compatibility records are in scope,

WHEN the user attempts to maintain reviewed accessory-to-device compatibility records,

THEN A case marked for P10 is offered alongside P10 in the basket.

### 23.3 Devices and identifiers

TS-009 — Assign one immutable internal identity per physical device (Positive; traces: FR-017, FR-025; BR-DEV-01)

GIVEN the stock controller is assigned to PP01 and the relevant devices records are in scope,

WHEN the user attempts to assign one immutable internal identity per physical device,

THEN A dual-SIM phone with two IMEIs contributes exactly one stock unit.

TS-010 — Capture identifier values as text and validate their type-specific format (Negative; traces: FR-019, FR-025, FR-026; BR-DEV-02)

GIVEN the stock controller is assigned to PP01 and the relevant identifiers records are in scope,

WHEN the user attempts to capture identifier values as text and validate their type-specific format,

THEN A numeric IMEI fixture with a leading zero retains all 15 digits.

TS-011 — Record physical condition, included accessories and inspection evidence before resale (Positive; traces: FR-021; no rule)

GIVEN the stock controller is assigned to PP01 and the relevant condition checks records are in scope,

WHEN the user attempts to record physical condition, included accessories and inspection evidence before resale,

THEN A used unit missing a required inspection stays unavailable.

TS-012 — Trace a physical unit across receipt, movement, sale, return and replacement (Positive; traces: FR-023; no rule)

GIVEN the stock controller is assigned to PP01 and the relevant device events records are in scope,

WHEN the user attempts to trace a physical unit across receipt, movement, sale, return and replacement,

THEN A lookup by either linked IMEI returns the same ordered timeline.

### 23.4 Suppliers and receiving

TS-013 — Allow purchasing only from approved suppliers (Negative; traces: FR-027; BR-PUR-01)

GIVEN the purchasing officer is assigned to PP01 and the relevant suppliers records are in scope,

WHEN the user attempts to allow purchasing only from approved suppliers,

THEN A suspended distributor cannot receive a new order.

TS-014 — Approve quantity, SKU and cost before a standard receipt (Negative; traces: FR-029; BR-PUR-02)

GIVEN the purchasing officer is assigned to PP01 and the relevant purchase orders records are in scope,

WHEN the user attempts to approve quantity, SKU and cost before a standard receipt,

THEN An unapproved PO cannot post a delivery.

TS-015 — Deduplicate a supplier delivery by merchant, supplier and source reference (Positive; traces: FR-031, FR-043; no rule)

GIVEN the purchasing officer is assigned to PP01 and the relevant receipts records are in scope,

WHEN the user attempts to deduplicate a supplier delivery by merchant, supplier and source reference,

THEN Two submissions of DN17 create one posted receipt.

TS-016 — Reconcile unique device count with accepted serialized quantity (Negative; traces: FR-033; BR-PUR-04)

GIVEN the purchasing officer is assigned to PP01 and the relevant receipt lines records are in scope,

WHEN the user attempts to reconcile unique device count with accepted serialized quantity,

THEN Three IMEI values across two dual-capable phones cannot count as three devices.

### 23.5 Inventory and transfers

TS-017 — Separate display stock, back room, demo units, returns and workshop custody (Positive; traces: FR-035; BR-INV-01)

GIVEN the stock controller is assigned to PP01 and the relevant locations records are in scope,

WHEN the user attempts to separate display stock, back room, demo units, returns and workshop custody,

THEN A demo cabinet item remains physically present but excluded from normal selling.

TS-018 — Reserve specific devices and finite accessory quantities atomically (Positive; traces: FR-037; BR-INV-02)

GIVEN the stock controller is assigned to PP01 and the relevant balances records are in scope,

WHEN the user attempts to reserve specific devices and finite accessory quantities atomically,

THEN Two tills reserving the same phone produce one successful claim.

TS-019 — Append linked stock events for every custody change (Positive; traces: FR-039; no rule)

GIVEN the stock controller is assigned to PP01 and the relevant movements records are in scope,

WHEN the user attempts to append linked stock events for every custody change,

THEN A transfer and sale retain distinct origin, destination, user and source references.

TS-020 — Retain per-device transit custody between stores (Positive; traces: FR-041; no rule)

GIVEN the stock controller is assigned to PP01 and the relevant transfers records are in scope,

WHEN the user attempts to retain per-device transit custody between stores,

THEN A dispatched phone becomes unavailable to both retail counters until accepted.

### 23.6 Prices and bundles

TS-021 — Resolve the active price by variant, channel, currency and store (Calculation; traces: FR-045; BR-PRC-01)

GIVEN the catalogue manager is assigned to PP01 and the relevant prices records are in scope,

WHEN the user attempts to resolve the active price by variant, channel, currency and store,

THEN At PP01 the 128 GB fixture phone sells for USD 400 regardless of its 256 GB sibling's price.

TS-022 — Validate component availability before reserving a complete bundle (Positive; traces: FR-047; BR-PRC-02)

GIVEN the catalogue manager is assigned to PP01 and the relevant bundles records are in scope,

WHEN the user attempts to validate component availability before reserving a complete bundle,

THEN A missing required case prevents a complete phone-and-case bundle from being posted.

TS-023 — Apply eligible promotions once under the configured stacking rule (Calculation; traces: FR-049; no rule)

GIVEN the catalogue manager is assigned to PP01 and the relevant promotions records are in scope,

WHEN the user attempts to apply eligible promotions once under the configured stacking rule,

THEN A USD 21 promotion on a USD 420 eligible basket yields USD 399.

TS-024 — Require independent review for restricted price changes (Negative; traces: FR-051; no rule)

GIVEN the catalogue manager is assigned to PP01 and the relevant overrides records are in scope,

WHEN the user attempts to require independent review for restricted price changes,

THEN A cashier cannot approve their own below-floor sale.

### 23.7 Counter sales and invoices

TS-025 — Hold a mixed basket with named devices and quantity accessories (Positive; traces: FR-053; BR-POS-01)

GIVEN the cashier is assigned to PP01 and the relevant carts records are in scope,

WHEN the user attempts to hold a mixed basket with named devices and quantity accessories,

THEN One handset and two cables claim one exact unit and two available cable units.

TS-026 — Resolve an IMEI or serial to its eligible SKU, condition and location (Positive; traces: FR-055; BR-POS-02)

GIVEN the cashier is assigned to PP01 and the relevant cart lines records are in scope,

WHEN the user attempts to resolve an IMEI or serial to its eligible SKU, condition and location,

THEN Scanning the second IMEI of the same phone leaves one handset in the basket.

TS-027 — Commit paid sale, device ownership, inventory cost, warranty and receipt job atomically (Calculation; traces: FR-057, FR-061, FR-062; no rule)

GIVEN the cashier is assigned to PP01 and the relevant sales records are in scope,

WHEN the user attempts to commit paid sale, device ownership, inventory cost, warranty and receipt job atomically,

THEN A USD 399 payment posts one sale, two component issues and one handset warranty under the fixture policy.

TS-028 — Freeze sold serial, accessory allocation, coverage and actual historical cost on each line (Calculation; traces: FR-059; BR-POS-04)

GIVEN the cashier is assigned to PP01 and the relevant sale lines records are in scope,

WHEN the user attempts to freeze sold serial, accessory allocation, coverage and actual historical cost on each line,

THEN A USD 380 phone line retains its USD 310 cost after a supplier price increase.

### 23.8 Payments and credit balances

TS-029 — Allow split tender against the exact outstanding balance (Calculation; traces: FR-063; BR-PAY-01)

GIVEN the finance officer is assigned to PP01 and the relevant tenders records are in scope,

WHEN the user attempts to allow split tender against the exact outstanding balance,

THEN USD 99 cash plus USD 300 verified QR settles USD 399.

TS-030 — Verify merchant, amount, currency and event identity before applying remote funds (Calculation; traces: FR-065; BR-PAY-02)

GIVEN the finance officer is assigned to PP01 and the relevant provider events records are in scope,

WHEN the user attempts to verify merchant, amount, currency and event identity before applying remote funds,

THEN A USD 299 callback cannot complete a USD 300 intent.

TS-031 — Snapshot conversion direction, date and rate per tender (Calculation; traces: FR-067; no rule)

GIVEN the finance officer is assigned to PP01 and the relevant fx rates records are in scope,

WHEN the user attempts to snapshot conversion direction, date and rate per tender,

THEN At illustrative KHR 4000 per USD the USD 399 sale equals KHR 1596000.

TS-032 — Issue a customer-bound credit only from an authorized business event (Calculation; traces: FR-069; BR-PAY-04)

GIVEN the finance officer is assigned to PP01 and the relevant store credits records are in scope,

WHEN the user attempts to issue a customer-bound credit only from an authorized business event,

THEN An approved USD 100 trade credit lowers USD 399 due to USD 299.

### 23.9 Customers and reservations

TS-033 — Support identified and walk-in customers under the configured sale policy (Positive; traces: FR-071; BR-CRM-01)

GIVEN the sales associate is assigned to PP01 and the relevant customers records are in scope,

WHEN the user attempts to support identified and walk-in customers under the configured sale policy,

THEN A cable cash sale is permitted without a named account.

TS-034 — Keep service updates separate from marketing choices (Positive; traces: FR-073; BR-CRM-02)

GIVEN the sales associate is assigned to PP01 and the relevant consents records are in scope,

WHEN the user attempts to keep service updates separate from marketing choices,

THEN Withdrawing promotions leaves an independently requested repair update eligible.

TS-035 — Distinguish a preorder request from a reserved physical unit (Negative; traces: FR-075; no rule)

GIVEN the sales associate is assigned to PP01 and the relevant reservations records are in scope,

WHEN the user attempts to distinguish a preorder request from a reserved physical unit,

THEN An unallocated preorder claims zero identified stock until a unit is assigned.

TS-036 — Keep preorder funds as a customer liability until application or return (Calculation; traces: FR-077; no rule)

GIVEN the sales associate is assigned to PP01 and the relevant deposits records are in scope,

WHEN the user attempts to keep preorder funds as a customer liability until application or return,

THEN A USD 50 deposit against USD 399 leaves USD 349 at collection.

### 23.10 Warranty and supplier claims

TS-037 — Version manufacturer and store coverage independently (Positive; traces: FR-079; BR-WAR-01)

GIVEN the service coordinator is assigned to PP01 and the relevant policies records are in scope,

WHEN the user attempts to version manufacturer and store coverage independently,

THEN A twelve-month supplier policy can coexist with a distinct store policy.

TS-038 — Bind warranty evidence to the actual sold unit and invoice (Positive; traces: FR-081; BR-WAR-02)

GIVEN the service coordinator is assigned to PP01 and the relevant entitlements records are in scope,

WHEN the user attempts to bind warranty evidence to the actual sold unit and invoice,

THEN Either linked IMEI retrieves the same handset entitlement after staff authorization.

TS-039 — Record coverage review separately from automatic date eligibility (Positive; traces: FR-083; no rule)

GIVEN the service coordinator is assigned to PP01 and the relevant claims records are in scope,

WHEN the user attempts to record coverage review separately from automatic date eligibility,

THEN An in-period complaint remains pending until the authorized reviewer records a decision.

TS-040 — Track supplier return authorization, custody and outcome by device (Positive; traces: FR-085; no rule)

GIVEN the service coordinator is assigned to PP01 and the relevant supplier cases records are in scope,

WHEN the user attempts to track supplier return authorization, custody and outcome by device,

THEN Dispatch to a distributor shows the original unit as supplier-held.

### 23.11 Returns and exchanges

TS-041 — Check returned device identity against the sold line and entitlement (Negative; traces: FR-089; BR-RET-01)

GIVEN the store supervisor is assigned to PP01 and the relevant returns records are in scope,

WHEN the user attempts to check returned device identity against the sold line and entitlement,

THEN A different phone of the same model cannot satisfy the return.

TS-042 — Quarantine returned products pending inspection and disposition (Negative; traces: FR-091; BR-RET-02)

GIVEN the store supervisor is assigned to PP01 and the relevant inspections records are in scope,

WHEN the user attempts to quarantine returned products pending inspection and disposition,

THEN An accepted phone return cannot immediately appear as factory-new stock.

TS-043 — Cap a component refund at the approved original allocation less prior credits (Calculation; traces: FR-093; BR-RET-03)

GIVEN the store supervisor is assigned to PP01 and the relevant refunds records are in scope,

WHEN the user attempts to cap a component refund at the approved original allocation less prior credits,

THEN A case allocated USD 19 cannot automatically refund its USD 20 shelf price.

TS-044 — Secure the replacement unit before releasing a customer entitlement (Positive; traces: FR-095; no rule)

GIVEN the store supervisor is assigned to PP01 and the relevant exchanges records are in scope,

WHEN the user attempts to secure the replacement unit before releasing a customer entitlement,

THEN An unavailable replacement leaves the original transaction intact.

### 23.12 Trade-ins and used merchandise

TS-045 — Record temporary custody and customer authorization before appraisal (Negative; traces: FR-097; BR-TRD-01)

GIVEN the purchasing officer is assigned to PP01 and the relevant intakes records are in scope,

WHEN the user attempts to record temporary custody and customer authorization before appraisal,

THEN An intake acknowledgment produces zero merchant-owned stock.

TS-046 — Require recorded condition and ownership-review outcomes before an offer (Negative; traces: FR-099; BR-TRD-02)

GIVEN the purchasing officer is assigned to PP01 and the relevant appraisals records are in scope,

WHEN the user attempts to require recorded condition and ownership-review outcomes before an offer,

THEN An incomplete checklist cannot produce an approved acquisition.

TS-047 — Require customer acceptance of the exact offer and its validity period (Calculation; traces: FR-101; no rule)

GIVEN the purchasing officer is assigned to PP01 and the relevant trade offers records are in scope,

WHEN the user attempts to require customer acceptance of the exact offer and its validity period,

THEN An expired USD 100 offer requires renewed customer confirmation.

TS-048 — Acquire the accepted used unit once with its own carrying cost (Calculation; traces: FR-103; BR-TRD-04)

GIVEN the purchasing officer is assigned to PP01 and the relevant acquisitions records are in scope,

WHEN the user attempts to acquire the accepted used unit once with its own carrying cost,

THEN A USD 100 trade accepted twice by retry yields one USD 100 stock event and one settlement.

### 23.13 Repair desk and parts

TS-049 — Issue a repair acknowledgment naming the correct device and accessories (Positive; traces: FR-105; BR-REP-01)

GIVEN the repair technician is assigned to PP01 and the relevant jobs records are in scope,

WHEN the user attempts to issue a repair acknowledgment naming the correct device and accessories,

THEN The intake record identifies one device, one charger and its documented condition.

TS-050 — Preserve customer acceptance against a particular estimate revision (Negative; traces: FR-107; BR-REP-02)

GIVEN the repair technician is assigned to PP01 and the relevant estimates records are in scope,

WHEN the user attempts to preserve customer acceptance against a particular estimate revision,

THEN Acceptance of revision 1 cannot authorize additional work in revision 2.

TS-051 — Issue components from available shop stock to an authorized service job (Positive; traces: FR-109; BR-REP-03)

GIVEN the repair technician is assigned to PP01 and the relevant part issues records are in scope,

WHEN the user attempts to issue components from available shop stock to an authorized service job,

THEN Issuing one part against quantity five leaves four available.

TS-052 — Track each intake, technician assignment, quality review and release (Positive; traces: FR-111; no rule)

GIVEN the repair technician is assigned to PP01 and the relevant job events records are in scope,

WHEN the user attempts to track each intake, technician assignment, quality review and release,

THEN A collection record identifies the releasing employee and authorized collector.

### 23.14 Stocktake and loss review

TS-053 — Freeze a selected location or reconcile movements to an explicit cutoff (Positive; traces: FR-113; BR-CNT-01)

GIVEN the inventory auditor is assigned to PP01 and the relevant counts records are in scope,

WHEN the user attempts to freeze a selected location or reconcile movements to an explicit cutoff,

THEN A transfer after cutoff is not mistaken for a missing device at cutoff.

TS-054 — Count a device once per pass regardless of identifier used (Positive; traces: FR-115; BR-CNT-02)

GIVEN the inventory auditor is assigned to PP01 and the relevant observations records are in scope,

WHEN the user attempts to count a device once per pass regardless of identifier used,

THEN Scanning both IMEIs of the same unit produces one observation and one duplicate warning.

TS-055 — Distinguish wrong location, missing stock, unidentified units and quantity differences (Positive; traces: FR-117; no rule)

GIVEN the inventory auditor is assigned to PP01 and the relevant discrepancies records are in scope,

WHEN the user attempts to distinguish wrong location, missing stock, unidentified units and quantity differences,

THEN A phone found at the wrong store creates a location investigation.

TS-056 — Require independent approval for inventory loss and corrections (Negative; traces: FR-119; no rule)

GIVEN the inventory auditor is assigned to PP01 and the relevant adjustments records are in scope,

WHEN the user attempts to require independent approval for inventory loss and corrections,

THEN The original counter cannot approve their own device shortage.

### 23.15 Daily finance and accounting

TS-057 — Enforce one open drawer per register and currency (Calculation; traces: FR-121; BR-FIN-01)

GIVEN the finance officer is assigned to PP01 and the relevant shifts records are in scope,

WHEN the user attempts to enforce one open drawer per register and currency,

THEN Two simultaneous requests to open the same USD drawer create one shift.

TS-058 — Post cash receipts and authorized payouts as signed entries (Calculation; traces: FR-123; BR-FIN-02)

GIVEN the finance officer is assigned to PP01 and the relevant cash entries records are in scope,

WHEN the user attempts to post cash receipts and authorized payouts as signed entries,

THEN A USD 99 cash portion adds exactly USD 99 to expected drawer cash.

TS-059 — Calculate variance as counted cash less expected cash (Calculation; traces: FR-125; BR-FIN-03)

GIVEN the finance officer is assigned to PP01 and the relevant closings records are in scope,

WHEN the user attempts to calculate variance as counted cash less expected cash,

THEN USD 50 float plus USD 99 cash less USD 10 payout gives USD 139 expected and USD 138 counted gives minus USD 1.

TS-060 — Export balanced sale and cost entries per event and currency (Calculation; traces: FR-127; no rule)

GIVEN the finance officer is assigned to PP01 and the relevant journals records are in scope,

WHEN the user attempts to export balanced sale and cost entries per event and currency,

THEN USD 399 sales and USD 318 historical cost produce USD 717 debits and credits each.

### 23.16 Reporting and governance

TS-061 — Restrict reports to authorized outlets and field permissions (Negative; traces: FR-044, FR-129; BR-RPT-01)

GIVEN the inventory auditor is assigned to PP01 and the relevant report runs records are in scope,

WHEN the user attempts to restrict reports to authorized outlets and field permissions,

THEN A cashier cannot export supplier costs or chain-wide gross margins.

TS-062 — Record identity corrections, cost changes, approvals and warranty decisions (Positive; traces: FR-131; BR-RPT-02)

GIVEN the inventory auditor is assigned to PP01 and the relevant audit events records are in scope,

WHEN the user attempts to record identity corrections, cost changes, approvals and warranty decisions,

THEN A stock identity correction retains the original reference and independent approver.

TS-063 — Validate phone identities, serials and accessory counts before legacy import (Positive; traces: FR-133; no rule)

GIVEN the inventory auditor is assigned to PP01 and the relevant imports records are in scope,

WHEN the user attempts to validate phone identities, serials and accessory counts before legacy import,

THEN A conflicting active identifier blocks its affected batch.

TS-064 — Produce authorized receipts, warranty slips and repair acknowledgments from snapshots (Positive; traces: FR-135; no rule)

GIVEN the inventory auditor is assigned to PP01 and the relevant documents records are in scope,

WHEN the user attempts to produce authorized receipts, warranty slips and repair acknowledgments from snapshots,

THEN The Khmer and English copies refer to the same original sale and device.

### 23.17 Cross-module acceptance

TS-065 — Concurrent unit sale (Concurrency; traces: FR-037, FR-055; no rule)

GIVEN D001 is available at PP01,

WHEN two registers claim its two IMEIs at the same time,

THEN one unit claim wins and one request returns a conflict.

TS-066 — Second identifier scan (Edge; traces: FR-019, FR-025, FR-026, FR-055; no rule)

GIVEN D001 already appears on a cart,

WHEN the associate scans its other IMEI,

THEN the basket retains one phone.

TS-067 — Wrong-device warranty (Negative; traces: FR-081, FR-083; no rule)

GIVEN a claim references a sold P10,

WHEN a different P10 is presented,

THEN the original warranty cannot be assigned by model match alone.

TS-068 — Identifier correction (Positive; traces: FR-019, FR-023, FR-025, FR-026; no rule)

GIVEN an authorized reviewer has evidence of a prior transcription error,

WHEN the reviewer approves a corrected record,

THEN the original record and replacement reference remain linked.

TS-069 — Concurrent accessory claims (Concurrency; traces: FR-037, FR-055; no rule)

GIVEN only two cases remain,

WHEN two tills request two cases each,

THEN one reservation succeeds and the remaining quantity is zero.

TS-070 — Incomplete bundle (Negative; traces: FR-037, FR-047; no rule)

GIVEN the phone exists but the required case is unavailable,

WHEN a cashier tries to reserve the full set,

THEN no partial bundle reservation is left.

TS-071 — Proportional allocation (Calculation; traces: FR-047, FR-059; no rule)

GIVEN the original phone and case prices are USD 400 and USD 20,

WHEN a five-percent promotion is applied,

THEN the allocations are USD 380 and USD 19.

TS-072 — Partial bundle return (Calculation; traces: FR-089, FR-093; no rule)

GIVEN the customer paid USD 399 for the set,

WHEN the case is returned for its full allocated value,

THEN USD 19 is refunded and USD 380 remains.

TS-073 — Replacement delta (Calculation; traces: FR-089, FR-095; no rule)

GIVEN the approved handset credit is USD 380,

WHEN a USD 420 replacement is selected,

THEN the customer owes USD 40.

TS-074 — Delayed payment (Edge; traces: FR-057, FR-061, FR-062, FR-065; no rule)

GIVEN the first cart expired and D001 is assigned to another customer,

WHEN a valid capture arrives,

THEN a finance exception is retained and D001 remains with its current owner.

TS-075 — Payment replay (Concurrency; traces: FR-063, FR-065; no rule)

GIVEN one USD 300 original provider success exists,

WHEN the same notification is received three times,

THEN one USD 300 tender is applied.

TS-076 — Foreign exchange (Calculation; traces: FR-063, FR-067; no rule)

GIVEN the sale amount is USD 399,

WHEN the approved fixture rate is 4000 KHR per USD,

THEN the converted amount is KHR 1596000.

TS-077 — Unallocated preorder (Positive; traces: FR-075, FR-077; no rule)

GIVEN a customer deposits USD 50 for an incoming phone,

WHEN the specific device has not arrived,

THEN a liability of USD 50 exists and zero physical phones are assigned.

TS-078 — Trade-in decline (Negative; traces: FR-097, FR-101; no rule)

GIVEN a used handset is temporarily in store custody,

WHEN its owner declines the offer,

THEN one release is recorded and no stock value or credit is created.

TS-079 — Grade and clearance (Edge; traces: FR-021, FR-103; no rule)

GIVEN a used unit has been acquired and graded,

WHEN release evidence is missing,

THEN the POS cannot reserve the unit.

TS-080 — Repair custody (Negative; traces: FR-055, FR-105; no rule)

GIVEN a customer repair is tagged at the bench,

WHEN a cashier scans its identifier,

THEN the basket remains empty.

TS-081 — Dual-SIM stocktake (Edge; traces: FR-019, FR-025, FR-026, FR-115; no rule)

GIVEN both hardware references point to D001,

WHEN a counter scans both in one pass,

THEN one device is counted and the repeat is marked.

TS-082 — Warranty end boundary (Edge; traces: FR-081, FR-083; no rule)

GIVEN the fixture excludes coverage from 12 December 2027,

WHEN a request is made exactly that day,

THEN the date check shows expired and a reviewer may record the disposition.

TS-083 — Supplier replacement (Positive; traces: FR-023, FR-085; no rule)

GIVEN D001 was replaced by D009 through supplier authorization,

WHEN the agent looks up the original invoice,

THEN the original serial remains and the successor event is accessible.

TS-084 — Historical profitability (Calculation; traces: FR-057, FR-059, FR-061, FR-062; no rule)

GIVEN the handset and case cost USD 310 and USD 8,

WHEN the sale posts for USD 399,

THEN gross profit is USD 81 and margin rounded to two decimals is 20.30 percent.

TS-085 — Store credit double redemption (Concurrency; traces: FR-063, FR-069; no rule)

GIVEN one USD 100 credit exists,

WHEN two simultaneous attempts each seek USD 80,

THEN only one redemption succeeds and USD 20 remains.

TS-086 — Stock adjustment replay (Concurrency; traces: FR-039, FR-119; no rule)

GIVEN an approved two-cable shortage exists,

WHEN the correction is submitted twice,

THEN the quantity decreases by exactly two.

TS-087 — Cash shortage (Calculation; traces: FR-123, FR-125; no rule)

GIVEN USD 50 opening, USD 99 cash and USD 10 payout exist,

WHEN the cashier counts USD 138,

THEN the variance is minus USD 1.

TS-088 — Receipt retry (Edge; traces: FR-057, FR-061, FR-062, FR-135; no rule)

GIVEN the receipt printer disconnects after commit,

WHEN the cashier reprints using the original reference,

THEN one sale and one set of inventory issues remain.

| Scenario type | Count |
| --- | --- |
| Negative | 21 |
| Positive | 34 |
| Calculation | 22 |
| Concurrency | 5 |

23.17 Cross-module acceptance

| Scenario type | Count |
| --- | --- |
| Edge | 6 |
| Total | 88 |

# 24. Project Scope and Implementation Phases

| Phase | Delivery | Exit gate |
| --- | --- | --- |
| 1 | Merchant, catalogue, identifiers and supplier intake | Each test device resolves to one unit and one acquisition record. |
| 2 | Mixed inventory, counter sale, tenders, deposits and close | Complete the USD 399 fixture and prove concurrent sales cannot duplicate D001. |
| 3 | Returns, warranty, supplier service, used devices, repairs and counts | Resolve a replacement, partial refund and repair without losing original identity or custody. |
| 4 | Migration, reporting, performance and outage recovery | Reconcile opening units, quantities, costs and service obligations at one pilot store. |
| 5 | Rollout | Complete employee training and a signed first trading-day reconciliation per branch. |

# 25. Risks and Mitigation

| Exposure | Control and test | Owner |
| --- | --- | --- |
| Dual-IMEI double stock | Count physical IDs and test both references concurrently. | Inventory lead |
| Device swap during return | Compare the presented unit with the actual sold line before credit. | Supervisor |
| Historic warranty lost on replacement | Link predecessor and successor while preserving the original invoice. | Service manager |
| Customer device enters sellable stock | Restrict ownership and custody through all repair states. | Workshop lead |
| Unapproved used-device release | Require acquisition evidence, clearance status and inspection decision. | Buyer |
| Over-refund on bundle | Allocate the USD 21 discount before computing eligible credit. | Finance officer |
| Duplicate collection after timeout | Look up the provider reference and reconcile the first operation. | Finance officer |

# 26. Appendices

The appendices provide deployment, traceability, inventory and reference material. Appendices B, C, D, E and H are generated from the same requirement registry as Sections 7–23, so identifiers are consistent.

## Appendix A. Docker Compose Deployment Blueprint

The pilot uses pinned service images, restricted data services, persistent database and artifact volumes and an approved TLS gateway. Pair local scanners, printers and drawers per store. The excerpt assumes externally managed secret files and an outbound gateway for provider adapters.

services:

web:

image: ${WEB_IMAGE}

networks: [edge, app]

api:

image: ${API_IMAGE}

env_file: ./secrets/api.env

networks: [app, data]

worker:

image: ${WORKER_IMAGE}

env_file: ./secrets/worker.env

networks: [data, outbound]

postgres:

image: ${POSTGRES_IMAGE}

env_file: ./secrets/postgres.env

volumes: ["db:/var/lib/postgresql/data"]

networks: [data]

redis:

image: ${REDIS_IMAGE}

networks: [data]

objectstore:

image: ${MINIO_IMAGE}

command: ["server", "/data"]

env_file: ./secrets/storage.env

volumes: ["media:/data"]

networks: [data]

networks:

edge: {}

app: {internal: true}

data: {internal: true}

outbound: {}

volumes:

db: {}

media: {}

## Appendix B. Requirements Traceability Matrix

Every mandatory functional requirement is mapped to business rules, database entities, API endpoints, UI screens, acceptance criteria, acceptance test cases and Given-When-Then scenarios. Optional requirements follow the same pattern when enabled.

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FR-001 | Assign each retail outlet a distinct code within its merchant | 1 | BR-IAM-01 | outlets | API-IAM-005 | UI-IAM-01 | AC-001 | AT-001 ; TS-001 |
| FR-002 | Preserve source store details on historical invoices | 1 | BR-IAM-01 | outlets | API-IAM-006 | UI-IAM-01 | AC-002 | AT-002 |
| FR-003 | Bind a register to its authorized store and drawer profile | 1 | BR-IAM-02 | terminals | API-IAM-012 | UI-IAM-02 | AC-003 | AT-003 ; TS-002 |
| FR-004 | Revoke posting access on a retired register | 1 | BR-IAM-02 | terminals | API-IAM-013 | UI-IAM-02 | AC-004 | AT-004 |
| FR-005 | Revoke active sessions when a staff account is disabled | 1 | — | users | API-IAM-019 | UI-IAM-03 | AC-005 | AT-005 ; TS-003 |
| FR-006 | Require step-up authentication for privileged administration | 1 | — | users | API-IAM-017 | UI-IAM-03 | AC-006 | AT-006 |
| FR-007 | Restrict access by store, duty and effective dates | 1 | — | grants | API-IAM-025 | UI-IAM-04 | AC-007 | AT-007 ; TS-004 |
| FR-008 | Expire temporary access on the recorded boundary | 1 | — | grants | API-IAM-026 | UI-IAM-04 | AC-008 | AT-008 |
| FR-009 | Maintain one model identity with its manufacturer and product family | 1 | BR-CAT-01 | models | API-CAT-005 | UI-CAT-01 | AC-009 | AT-009 ; TS-005 |
| FR-010 | Retain invoice descriptions after catalogue retirement | 1 | BR-CAT-01 | models | API-CAT-006 | UI-CAT-01 | AC-010 | AT-010 |
| FR-011 | Configure tracking as IMEI, manufacturer serial or quantity by SKU | 1 | BR-CAT-02 | skus | API-CAT-012 | UI-CAT-02 | AC-011 | AT-011 ; TS-006 |
| FR-012 | Keep regional and storage variants distinct | 1 | BR-CAT-02 | skus | API-CAT-010 | UI-CAT-02 | AC-012 | AT-012 |
| FR-013 | Resolve a product barcode to one active SKU and pack size | 1 | — | barcodes | API-CAT-018 | UI-CAT-03 | AC-013 | AT-013 ; TS-007 |
| FR-014 | Require a unique device scan for serialized merchandise | 1 | — | barcodes | API-CAT-019 | UI-CAT-03 | AC-014 | AT-014 |

Appendix B. Requirements Traceability Matrix

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FR-015 | Maintain reviewed accessory-to-device compatibility records | 1 | — | compatibility | API-CAT-025 | UI-CAT-04 | AC-015 | AT-015 ; TS-008 |
| FR-016 | Warn about incompatible selections without inventing compatibility | 1 | — | compatibility | API-CAT-023 | UI-CAT-04 | AC-016 | AT-016 |
| FR-017 | Assign one immutable internal identity per physical device | 1 | BR-DEV-01 | devices | API-DEV-004 | UI-DEV-01, UI-DEV-05 | AC-017 | AT-017 ; TS-009 |
| FR-018 | Separate customer property, consigned units and merchant inventory | 1 | BR-DEV-01 | devices | API-DEV-003 | UI-DEV-01, UI-DEV-05 | AC-018 | AT-018 |
| FR-019 | Capture identifier values as text and validate their type-specific format | 1 | BR-DEV-02 | identifiers | API-DEV-010 | UI-DEV-02, UI-DEV-05 | AC-019 | AT-019 ; TS-010, TS-066, TS-068, TS-081 |
| FR-020 | Prevent one active hardware identifier from representing multiple device records | 1 | BR-DEV-02 | identifiers | API-DEV-011 | UI-DEV-02, UI-DEV-05 | AC-020 | AT-020 |
| FR-021 | Record physical condition, included accessories and inspection evidence before resale | 1 | — | condition_checks | API-DEV-016 | UI-DEV-03 | AC-021 | AT-021 ; TS-011, TS-079 |
| FR-022 | Keep prior inspections when a later grade is approved | 1 | — | condition_checks | API-DEV-015 | UI-DEV-03 | AC-022 | AT-022 |
| FR-023 | Trace a physical unit across receipt, movement, sale, return and replacement | 1 | — | device_events | API-DEV-020 | UI-DEV-04, UI-DEV-05 | AC-023 | AT-023 ; TS-012, TS-068, TS-083 |
| FR-024 | Restrict identity corrections to reviewed, attributable evidence | 1 | — | device_events | API-DEV-019 | UI-DEV-04, UI-DEV-05 | AC-024 | AT-024 |
| FR-025 | Serial-only products | 1 | — | devices, identifiers, skus | API-DEV-004, API-DEV-010 | UI-DEV-01, UI-DEV-05, UI-DEV-02 | AC-025 | AT-025 ; TS-009, TS-010, TS-066, TS-068, TS-081 |

Appendix B. Requirements Traceability Matrix

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FR-026 | Identity conflict review | 1 | — | devices, identifiers, receipt_lines | API-DEV-003, API-DEV-010 | UI-DEV-01, UI-DEV-05, UI-DEV-02 | AC-026 | AT-026 ; TS-010, TS-066, TS-068, TS-081 |
| FR-027 | Allow purchasing only from approved suppliers | 1 | BR-PUR-01 | suppliers | API-PUR-005 | UI-PUR-01 | AC-027 | AT-027 ; TS-013 |
| FR-028 | Preserve historic purchase and supplier warranty references | 1 | BR-PUR-01 | suppliers | API-PUR-006 | UI-PUR-01 | AC-028 | AT-028 |
| FR-029 | Approve quantity, SKU and cost before a standard receipt | 1 | BR-PUR-02 | purchase_orders | API-PUR-012 | UI-PUR-02 | AC-029 | AT-029 ; TS-014 |
| FR-030 | Track the remaining quantity on a partial shipment | 1 | BR-PUR-02 | purchase_orders | API-PUR-013 | UI-PUR-02 | AC-030 | AT-030 |
| FR-031 | Deduplicate a supplier delivery by merchant, supplier and source reference | 1 | — | receipts | API-PUR-020 | UI-PUR-03 | AC-031 | AT-031 ; TS-015 |
| FR-032 | Separate inspection holds from sellable on-hand | 1 | — | receipts | API-PUR-021 | UI-PUR-03 | AC-032 | AT-032 |
| FR-033 | Reconcile unique device count with accepted serialized quantity | 1 | BR-PUR-04 | receipt_lines | API-PUR-027 | UI-PUR-04 | AC-033 | AT-033 ; TS-016 |
| FR-034 | Allocate landed cost using the selected purchase basis | 1 | BR-PUR-04 | receipt_lines | API-PUR-025 | UI-PUR-04 | AC-034 | AT-034 |
| FR-035 | Separate display stock, back room, demo units, returns and workshop custody | 2 | BR-INV-01 | locations | API-INV-005 | UI-INV-01 | AC-035 | AT-035 ; TS-017 |
| FR-036 | Block location retirement while units or quantities remain | 2 | BR-INV-01 | locations | API-INV-003 | UI-INV-01 | AC-036 | AT-036 |
| FR-037 | Reserve specific devices and finite accessory quantities atomically | 2 | BR-INV-02 | balances | API-INV-009 | UI-INV-02 | AC-037 | AT-037 ; TS-018, TS-065, TS-069, TS-070 |
| FR-038 | Protect a newer reservation from stale release requests | 2 | BR-INV-02 | balances | API-INV-010 | UI-INV-02 | AC-038 | AT-038 |
| FR-039 | Append linked stock events for every custody change | 2 | — | movements | API-INV-014 | UI-INV-03 | AC-039 | AT-039 ; TS-019, TS-086 |

Appendix B. Requirements Traceability Matrix

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FR-040 | Correct committed movements through compensating entries | 2 | — | movements | API-INV-013 | UI-INV-03 | AC-040 | AT-040 |
| FR-041 | Retain per-device transit custody between stores | 2 | — | transfers | API-INV-019 | UI-INV-04 | AC-041 | AT-041 ; TS-020 |
| FR-042 | Identify the exact missing unit in a partial transfer | 2 | — | transfers | API-INV-020 | UI-INV-04 | AC-042 | AT-042 |
| FR-043 | Accessory valuation | 2 | — | balances, receipt_lines | API-INV-008, API-PUR-020 | UI-INV-02, UI-PUR-03 | AC-043 | AT-043 ; TS-015 |
| FR-044 | Reorder threshold | 2 | — | balances, skus, purchase_orders | API-INV-007, API-RPT-003 | UI-INV-02, UI-RPT-01 | AC-044 | AT-044 ; TS-061 |
| FR-045 | Resolve the active price by variant, channel, currency and store | 2 | BR-PRC-01 | prices | API-PRC-005 | UI-PRC-01 | AC-045 | AT-045 ; TS-021 |
| FR-046 | Keep prior sale prices unchanged after a catalogue update | 2 | BR-PRC-01 | prices | API-PRC-003 | UI-PRC-01 | AC-046 | AT-046 |
| FR-047 | Validate component availability before reserving a complete bundle | 2 | BR-PRC-02 | bundles | API-PRC-011 | UI-PRC-02 | AC-047 | AT-047 ; TS-022, TS-070, TS-071 |
| FR-048 | Preserve each component's allocated value for later returns | 2 | BR-PRC-02 | bundles | API-PRC-009 | UI-PRC-02 | AC-048 | AT-048 |
| FR-049 | Apply eligible promotions once under the configured stacking rule | 2 | — | promotions | API-PRC-017 | UI-PRC-03 | AC-049 | AT-049 ; TS-023 |
| FR-050 | Exclude a promotion at its end instant | 2 | — | promotions | API-PRC-018 | UI-PRC-03 | AC-050 | AT-050 |
| FR-051 | Require independent review for restricted price changes | 2 | — | overrides | API-PRC-024 | UI-PRC-04 | AC-051 | AT-051 ; TS-024 |
| FR-052 | Hide procurement cost from unauthorized users during review | 2 | — | overrides | API-PRC-025 | UI-PRC-04 | AC-052 | AT-052 |
| FR-053 | Hold a mixed basket with named devices and quantity accessories | 2 | BR-POS-01 | carts | API-POS-005 | UI-POS-01, UI-POS-05 | AC-053 | AT-053 ; TS-025 |

Appendix B. Requirements Traceability Matrix

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FR-054 | Refresh expired or changed claims before taking payment | 2 | BR-POS-01 | carts | API-POS-003 | UI-POS-01, UI-POS-05 | AC-054 | AT-054 |
| FR-055 | Resolve an IMEI or serial to its eligible SKU, condition and location | 2 | BR-POS-02 | cart_lines | API-POS-010 | UI-POS-02, UI-POS-05 | AC-055 | AT-055 ; TS-026, TS-065, TS-066, TS-069, TS-080 |
| FR-056 | Enforce integer base quantities for count-only accessories | 2 | BR-POS-02 | cart_lines | API-POS-009 | UI-POS-02, UI-POS-05 | AC-056 | AT-056 |
| FR-057 | Commit paid sale, device ownership, inventory cost, warranty and receipt job atomically | 2 | — | sales | API-POS-016 | UI-POS-03, UI-POS-05 | AC-057 | AT-057 ; TS-027, TS-074, TS-084, TS-088 |
| FR-058 | Protect a posted invoice from direct amount edits | 2 | — | sales | API-POS-017 | UI-POS-03, UI-POS-05 | AC-058 | AT-058 |
| FR-059 | Freeze sold serial, accessory allocation, coverage and actual historical cost on each line | 2 | BR-POS-04 | sale_lines | API-POS-021 | UI-POS-04 | AC-059 | AT-059 ; TS-028, TS-071, TS-084 |
| FR-060 | Generate a receipt copy without issuing stock again | 2 | BR-POS-04 | sale_lines | API-POS-020 | UI-POS-04 | AC-060 | AT-060 |
| FR-061 | Historical cost and margin | 2 | — | sales, sale_lines | API-POS-016, API-POS-020 | UI-POS-03, UI-POS-05, UI-POS-04 | AC-061 | AT-061 ; TS-027, TS-074, TS-084, TS-088 |
| FR-062 | Recover an uncertain checkout | 2 | — | sales, movements, tenders | API-POS-016 | UI-POS-03, UI-POS-05 | AC-062 | AT-062 ; TS-027, TS-074, TS-084, TS-088 |
| FR-063 | Allow split tender against the exact outstanding balance | 2 | BR-PAY-01 | tenders | API-PAY-005 | UI-PAY-01, UI-POS-05 | AC-063 | AT-063 ; TS-029, TS-075, TS-076, TS-085 |

Appendix B. Requirements Traceability Matrix

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FR-064 | Show cash received, applied amount and change separately | 2 | BR-PAY-01 | tenders | API-PAY-006 | UI-PAY-01, UI-POS-05 | AC-064 | AT-064 |
| FR-065 | Verify merchant, amount, currency and event identity before applying remote funds | 2 | BR-PAY-02 | provider_events | API-PAY-011 | UI-PAY-02 | AC-065 | AT-065 ; TS-030, TS-074, TS-075 |
| FR-066 | Reconcile a capture received after stock reservation expiry | 2 | BR-PAY-02 | provider_events | API-PAY-010 | UI-PAY-02 | AC-066 | AT-066 |
| FR-067 | Snapshot conversion direction, date and rate per tender | 2 | — | fx_rates | API-PAY-016 | UI-PAY-03 | AC-067 | AT-067 ; TS-031, TS-076 |
| FR-068 | Reject missing or nonpositive conversion rates | 2 | — | fx_rates | API-PAY-014 | UI-PAY-03 | AC-068 | AT-068 |
| FR-069 | Issue a customer-bound credit only from an authorized business event | 2 | BR-PAY-04 | store_credits | API-PAY-022 | UI-PAY-04 | AC-069 | AT-069 ; TS-032, TS-085 |
| FR-070 | Serialize competing credit redemptions | 2 | BR-PAY-04 | store_credits | API-PAY-023 | UI-PAY-04 | AC-070 | AT-070 |
| FR-071 | Support identified and walk-in customers under the configured sale policy | 2 | BR-CRM-01 | customers | API-CRM-004 | UI-CRM-01 | AC-071 | AT-071 ; TS-033 |
| FR-072 | Review possible duplicates without merging solely on phone number | 2 | BR-CRM-01 | customers | API-CRM-003 | UI-CRM-01 | AC-072 | AT-072 |
| FR-073 | Keep service updates separate from marketing choices | 2 | BR-CRM-02 | consents | API-CRM-010 | UI-CRM-02 | AC-073 | AT-073 ; TS-034 |
| FR-074 | Recheck consent at send time | 2 | BR-CRM-02 | consents | API-CRM-008 | UI-CRM-02 | AC-074 | AT-074 |
| FR-075 | Distinguish a preorder request from a reserved physical unit | 2 | — | reservations | API-CRM-016 | UI-CRM-03 | AC-075 | AT-075 ; TS-035, TS-077 |
| FR-076 | Block another sale once a specific device is committed | 2 | — | reservations | API-CRM-017 | UI-CRM-03 | AC-076 | AT-076 |

Appendix B. Requirements Traceability Matrix

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FR-077 | Keep preorder funds as a customer liability until application or return | 2 | — | deposits | API-CRM-023 | UI-CRM-04 | AC-077 | AT-077 ; TS-036, TS-077 |
| FR-078 | Prevent repeated application of the original deposit | 2 | — | deposits | API-CRM-024 | UI-CRM-04 | AC-078 | AT-078 |
| FR-079 | Version manufacturer and store coverage independently | 3 | BR-WAR-01 | policies | API-WAR-005 | UI-WAR-01 | AC-079 | AT-079 ; TS-037 |
| FR-080 | Preserve terms in effect at the original sale | 3 | BR-WAR-01 | policies | API-WAR-006 | UI-WAR-01 | AC-080 | AT-080 |
| FR-081 | Bind warranty evidence to the actual sold unit and invoice | 3 | BR-WAR-02 | entitlements | API-WAR-012 | UI-WAR-02, UI-WAR-05 | AC-081 | AT-081 ; TS-038, TS-067, TS-082 |
| FR-082 | Apply the approved inclusive-start and exclusive-end check | 3 | BR-WAR-02 | entitlements | API-WAR-013 | UI-WAR-02, UI-WAR-05 | AC-082 | AT-082 |
| FR-083 | Record coverage review separately from automatic date eligibility | 3 | — | claims | API-WAR-019 | UI-WAR-03, UI-WAR-05 | AC-083 | AT-083 ; TS-039, TS-067, TS-082 |
| FR-084 | Retain the rejection reason and customer disposition | 3 | — | claims | API-WAR-020 | UI-WAR-03, UI-WAR-05 | AC-084 | AT-084 |
| FR-085 | Track supplier return authorization, custody and outcome by device | 3 | — | supplier_cases | API-WAR-027 | UI-WAR-04, UI-WAR-05 | AC-085 | AT-085 ; TS-040, TS-083 |
| FR-086 | Link a manufacturer replacement without rewriting the original sale | 3 | — | supplier_cases | API-WAR-028 | UI-WAR-04, UI-WAR-05 | AC-086 | AT-086 |
| FR-087 | Replacement coverage decision | 3 | — | entitlements, supplier_cases | API-WAR-013, API-WAR-029 | UI-WAR-02, UI-WAR-05, UI-WAR-04 | AC-087 | AT-087 |

Appendix B. Requirements Traceability Matrix

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FR-088 | Service lookup visibility | 3 | — | claims, identifiers, audit_events | API-WAR-017, API-DEV-006 | UI-WAR-03, UI-WAR-05, UI-DEV-02, UI-DEV-05 | AC-088 | AT-088 |
| FR-089 | Check returned device identity against the sold line and entitlement | 3 | BR-RET-01 | returns | API-RET-005 | UI-RET-01 | AC-089 | AT-089 ; TS-041, TS-072, TS-073 |
| FR-090 | Limit quantity accessory returns to the unreturned balance | 3 | BR-RET-01 | returns | API-RET-006 | UI-RET-01 | AC-090 | AT-090 |
| FR-091 | Quarantine returned products pending inspection and disposition | 3 | BR-RET-02 | inspections | API-RET-012 | UI-RET-02 | AC-091 | AT-091 ; TS-042 |
| FR-092 | Record missing bundled accessories before authorizing resale | 3 | BR-RET-02 | inspections | API-RET-013 | UI-RET-02 | AC-092 | AT-092 |
| FR-093 | Cap a component refund at the approved original allocation less prior credits | 3 | BR-RET-03 | refunds | API-RET-019 | UI-RET-03 | AC-093 | AT-093 ; TS-043, TS-072 |
| FR-094 | Recover uncertain refunds by original provider reference | 3 | BR-RET-03 | refunds | API-RET-020 | UI-RET-03 | AC-094 | AT-094 |
| FR-095 | Secure the replacement unit before releasing a customer entitlement | 3 | — | exchanges | API-RET-026 | UI-RET-04 | AC-095 | AT-095 ; TS-044, TS-073 |
| FR-096 | Settle an approved price difference and link both device histories | 3 | — | exchanges | API-RET-027 | UI-RET-04 | AC-096 | AT-096 |
| FR-097 | Record temporary custody and customer authorization before appraisal | 3 | BR-TRD-01 | intakes | API-TRD-005 | UI-TRD-01, UI-TRD-05 | AC-097 | AT-097 ; TS-045, TS-078 |
| FR-098 | Retain evidence of customer collection after a declined offer | 3 | BR-TRD-01 | intakes | API-TRD-006 | UI-TRD-01, UI-TRD-05 | AC-098 | AT-098 |
| FR-099 | Require recorded condition and ownership-review outcomes before an offer | 3 | BR-TRD-02 | appraisals | API-TRD-011 | UI-TRD-02, UI-TRD-05 | AC-099 | AT-099 ; TS-046 |

Appendix B. Requirements Traceability Matrix

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FR-100 | Keep personal content outside the condition checklist | 3 | BR-TRD-02 | appraisals | API-TRD-010 | UI-TRD-02, UI-TRD-05 | AC-100 | AT-100 |
| FR-101 | Require customer acceptance of the exact offer and its validity period | 3 | — | trade_offers | API-TRD-017 | UI-TRD-03, UI-TRD-05 | AC-101 | AT-101 ; TS-047, TS-078 |
| FR-102 | Prevent payment or inventory acquisition after decline | 3 | — | trade_offers | API-TRD-018 | UI-TRD-03, UI-TRD-05 | AC-102 | AT-102 |
| FR-103 | Acquire the accepted used unit once with its own carrying cost | 3 | BR-TRD-04 | acquisitions | API-TRD-024 | UI-TRD-04, UI-TRD-05 | AC-103 | AT-103 ; TS-048, TS-079 |
| FR-104 | Gate resale on completed custody, data-clearance evidence and condition approval | 3 | BR-TRD-04 | acquisitions | API-TRD-025 | UI-TRD-04, UI-TRD-05 | AC-104 | AT-104 |
| FR-105 | Issue a repair acknowledgment naming the correct device and accessories | 3 | BR-REP-01 | jobs | API-REP-005 | UI-REP-01, UI-REP-05 | AC-105 | AT-105 ; TS-049, TS-080 |
| FR-106 | Verify collection authority and approved settlement before handover | 3 | BR-REP-01 | jobs | API-REP-006 | UI-REP-01, UI-REP-05 | AC-106 | AT-106 |
| FR-107 | Preserve customer acceptance against a particular estimate revision | 3 | BR-REP-02 | estimates | API-REP-012 | UI-REP-02, UI-REP-05 | AC-107 | AT-107 ; TS-050 |
| FR-108 | Separate parts and labor in the customer estimate | 3 | BR-REP-02 | estimates | API-REP-013 | UI-REP-02, UI-REP-05 | AC-108 | AT-108 |
| FR-109 | Issue components from available shop stock to an authorized service job | 3 | BR-REP-03 | part_issues | API-REP-018 | UI-REP-03 | AC-109 | AT-109 ; TS-051 |
| FR-110 | Return unused parts through a linked stock event | 3 | BR-REP-03 | part_issues | API-REP-019 | UI-REP-03 | AC-110 | AT-110 |
| FR-111 | Track each intake, technician assignment, quality review and release | 3 | — | job_events | API-REP-022 | UI-REP-04, UI-REP-05 | AC-111 | AT-111 ; TS-052 |

Appendix B. Requirements Traceability Matrix

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FR-112 | Prevent duplicate delivery and duplicate charging | 3 | — | job_events | API-REP-021 | UI-REP-04, UI-REP-05 | AC-112 | AT-112 |
| FR-113 | Freeze a selected location or reconcile movements to an explicit cutoff | 3 | BR-CNT-01 | counts | API-CNT-005 | UI-CNT-01 | AC-113 | AT-113 ; TS-053 |
| FR-114 | Keep expected quantities hidden during the first pass | 3 | BR-CNT-01 | counts | API-CNT-006 | UI-CNT-01 | AC-114 | AT-114 |
| FR-115 | Count a device once per pass regardless of identifier used | 3 | BR-CNT-02 | observations | API-CNT-011 | UI-CNT-02 | AC-115 | AT-115 ; TS-054, TS-081 |
| FR-116 | Record quantity accessories independently of identified units | 3 | BR-CNT-02 | observations | API-CNT-010 | UI-CNT-02 | AC-116 | AT-116 |
| FR-117 | Distinguish wrong location, missing stock, unidentified units and quantity differences | 3 | — | discrepancies | API-CNT-017 | UI-CNT-03 | AC-117 | AT-117 ; TS-055 |
| FR-118 | Preserve unresolved ownership questions outside saleable stock | 3 | — | discrepancies | API-CNT-015 | UI-CNT-03 | AC-118 | AT-118 |
| FR-119 | Require independent approval for inventory loss and corrections | 3 | — | adjustments | API-CNT-023 | UI-CNT-04 | AC-119 | AT-119 ; TS-056, TS-086 |
| FR-120 | Issue a single compensating movement after authorization | 3 | — | adjustments | API-CNT-024 | UI-CNT-04 | AC-120 | AT-120 |
| FR-121 | Enforce one open drawer per register and currency | 2 | BR-FIN-01 | shifts | API-FIN-004 | UI-FIN-01, UI-FIN-05 | AC-121 | AT-121 ; TS-057 |
| FR-122 | Maintain separate currency totals for a dual-currency till | 2 | BR-FIN-01 | shifts | API-FIN-003 | UI-FIN-01, UI-FIN-05 | AC-122 | AT-122 |
| FR-123 | Post cash receipts and authorized payouts as signed entries | 2 | BR-FIN-02 | cash_entries | API-FIN-009 | UI-FIN-02, UI-FIN-05 | AC-123 | AT-123 ; TS-058, TS-087 |
| FR-124 | Exclude QR clearing from the cash count | 2 | BR-FIN-02 | cash_entries | API-FIN-008 | UI-FIN-02, UI-FIN-05 | AC-124 | AT-124 |
| FR-125 | Calculate variance as counted cash less expected cash | 2 | BR-FIN-03 | closings | API-FIN-014 | UI-FIN-03, UI-FIN-05 | AC-125 | AT-125 ; TS-059, TS-087 |

Appendix B. Requirements Traceability Matrix

| Req ID | Title | Phase | Business rules | Database entities | API endpoints | UI screens | AC | Tests |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FR-126 | Require supervisor disposition for an unexplained difference | 2 | BR-FIN-03 | closings | API-FIN-012 | UI-FIN-03, UI-FIN-05 | AC-126 | AT-126 |
| FR-127 | Export balanced sale and cost entries per event and currency | 2 | — | journals | API-FIN-018 | UI-FIN-04 | AC-127 | AT-127 ; TS-060 |
| FR-128 | Preserve stable source references across exports | 2 | — | journals | API-FIN-017 | UI-FIN-04 | AC-128 | AT-128 |
| FR-129 | Restrict reports to authorized outlets and field permissions | 4 | BR-RPT-01 | report_runs | API-RPT-003 | UI-RPT-01 | AC-129 | AT-129 ; TS-061 |
| FR-130 | Retain the cutoff and filter snapshot for each run | 4 | BR-RPT-01 | report_runs | API-RPT-002 | UI-RPT-01 | AC-130 | AT-130 |
| FR-131 | Record identity corrections, cost changes, approvals and warranty decisions | 4 | BR-RPT-02 | audit_events | API-RPT-007 | UI-RPT-02 | AC-131 | AT-131 ; TS-062 |
| FR-132 | Mask customer details and full hardware identifiers outside authorized detail views | 4 | BR-RPT-02 | audit_events | API-RPT-006 | UI-RPT-02 | AC-132 | AT-132 |
| FR-133 | Validate phone identities, serials and accessory counts before legacy import | 4 | — | imports | API-RPT-012 | UI-RPT-03 | AC-133 | AT-133 ; TS-063 |
| FR-134 | Replay an accepted batch using stable source keys | 4 | — | imports | API-RPT-013 | UI-RPT-03 | AC-134 | AT-134 |
| FR-135 | Produce authorized receipts, warranty slips and repair acknowledgments from snapshots | 4 | — | documents | API-RPT-018 | UI-RPT-04 | AC-135 | AT-135 ; TS-064, TS-088 |
| FR-136 | Recheck permissions before private evidence downloads | 4 | — | documents | API-RPT-017 | UI-RPT-04 | AC-136 | AT-136 |

## Appendix C. Database Data Dictionary Catalogue

The complete column-level data dictionary is Section 10.2 (64 tables). This catalogue indexes every table with its module, kind, column count and the number of the subsection that defines it.

| Table | Module | Kind | Specific columns | Defined in | Description |
| --- | --- | --- | --- | --- | --- |
| outlets | M01 Stores and access control | master | 4 | 10.2.1 | Outlets for stores and access control. |
| terminals | M01 Stores and access control | master | 4 | 10.2.2 | Terminals for stores and access control. |
| users | M01 Stores and access control | master | 3 | 10.2.3 | Users for stores and access control. |
| grants | M01 Stores and access control | master | 4 | 10.2.4 | Grants for stores and access control. |
| models | M02 Products and compatibility | master | 5 | 10.2.5 | Models for products and compatibility. |
| skus | M02 Products and compatibility | master | 6 | 10.2.6 | Skus for products and compatibility. |
| barcodes | M02 Products and compatibility | master | 3 | 10.2.7 | Barcodes for products and compatibility. |
| compatibility | M02 Products and compatibility | master | 4 | 10.2.8 | Compatibility for products and compatibility. |
| devices | M03 Devices and identifiers | master | 8 | 10.2.9 | Devices for devices and identifiers. |
| identifiers | M03 Devices and identifiers | master | 8 | 10.2.10 | Identifiers for devices and identifiers. |
| condition_checks | M03 Devices and identifiers | master | 5 | 10.2.11 | Condition checks for devices and identifiers. |
| device_events | M03 Devices and identifiers | ledger | 7 | 10.2.12 | Device events for devices and identifiers. |
| suppliers | M04 Suppliers and receiving | master | 4 | 10.2.13 | Suppliers for suppliers and receiving. |
| purchase_orders | M04 Suppliers and receiving | doc | 4 | 10.2.14 | Purchase orders for suppliers and receiving. |
| receipts | M04 Suppliers and receiving | doc | 5 | 10.2.15 | Receipts for suppliers and receiving. |

Appendix C. Database Data Dictionary Catalogue

| Table | Module | Kind | Specific columns | Defined in | Description |
| --- | --- | --- | --- | --- | --- |
| receipt_lines | M04 Suppliers and receiving | master | 6 | 10.2.16 | Receipt lines for suppliers and receiving. |
| locations | M05 Inventory and transfers | master | 4 | 10.2.17 | Locations for inventory and transfers. |
| balances | M05 Inventory and transfers | master | 10 | 10.2.18 | Balances for inventory and transfers. |
| movements | M05 Inventory and transfers | ledger | 9 | 10.2.19 | Movements for inventory and transfers. |
| transfers | M05 Inventory and transfers | doc | 5 | 10.2.20 | Transfers for inventory and transfers. |
| prices | M06 Prices and bundles | master | 7 | 10.2.21 | Prices for prices and bundles. |
| bundles | M06 Prices and bundles | master | 5 | 10.2.22 | Bundles for prices and bundles. |
| promotions | M06 Prices and bundles | master | 5 | 10.2.23 | Promotions for prices and bundles. |
| overrides | M06 Prices and bundles | master | 6 | 10.2.24 | Overrides for prices and bundles. |
| carts | M07 Counter sales and invoices | doc | 6 | 10.2.25 | Carts for counter sales and invoices. |
| cart_lines | M07 Counter sales and invoices | master | 7 | 10.2.26 | Cart lines for counter sales and invoices. |
| sales | M07 Counter sales and invoices | doc | 11 | 10.2.27 | Sales for counter sales and invoices. |
| sale_lines | M07 Counter sales and invoices | master | 10 | 10.2.28 | Sale lines for counter sales and invoices. |
| tenders | M08 Payments and credit balances | doc | 9 | 10.2.29 | Tenders for payments and credit balances. |
| provider_events | M08 Payments and credit balances | ledger | 9 | 10.2.30 | Provider events for payments and credit balances. |
| fx_rates | M08 Payments and credit balances | master | 4 | 10.2.31 | Fx rates for payments and credit balances. |
| store_credits | M08 Payments and credit balances | master | 6 | 10.2.32 | Store credits for payments and credit balances. |

Appendix C. Database Data Dictionary Catalogue

| Table | Module | Kind | Specific columns | Defined in | Description |
| --- | --- | --- | --- | --- | --- |
| customers | M09 Customers and reservations | master | 4 | 10.2.33 | Customers for customers and reservations. |
| consents | M09 Customers and reservations | master | 5 | 10.2.34 | Consents for customers and reservations. |
| reservations | M09 Customers and reservations | doc | 6 | 10.2.35 | Reservations for customers and reservations. |
| deposits | M09 Customers and reservations | ledger | 5 | 10.2.36 | Deposits for customers and reservations. |
| policies | M10 Warranty and supplier claims | master | 5 | 10.2.37 | Policies for warranty and supplier claims. |
| entitlements | M10 Warranty and supplier claims | master | 7 | 10.2.38 | Entitlements for warranty and supplier claims. |
| claims | M10 Warranty and supplier claims | doc | 4 | 10.2.39 | Claims for warranty and supplier claims. |
| supplier_cases | M10 Warranty and supplier claims | doc | 7 | 10.2.40 | Supplier cases for warranty and supplier claims. |
| returns | M11 Returns and exchanges | doc | 6 | 10.2.41 | Returns for returns and exchanges. |
| inspections | M11 Returns and exchanges | master | 5 | 10.2.42 | Inspections for returns and exchanges. |
| refunds | M11 Returns and exchanges | doc | 7 | 10.2.43 | Refunds for returns and exchanges. |
| exchanges | M11 Returns and exchanges | master | 4 | 10.2.44 | Exchanges for returns and exchanges. |
| intakes | M12 Trade-ins and used merchandise | master | 4 | 10.2.45 | Intakes for trade-ins and used merchandise. |
| appraisals | M12 Trade-ins and used merchandise | master | 5 | 10.2.46 | Appraisals for trade-ins and used merchandise. |
| trade_offers | M12 Trade-ins and used merchandise | doc | 6 | 10.2.47 | Trade offers for trade-ins and used merchandise. |
| acquisitions | M12 Trade-ins and used merchandise | master | 6 | 10.2.48 | Acquisitions for trade-ins and used merchandise. |
| jobs | M13 Repair desk and parts | doc | 9 | 10.2.49 | Jobs for repair desk and parts. |

Appendix C. Database Data Dictionary Catalogue

| Table | Module | Kind | Specific columns | Defined in | Description |
| --- | --- | --- | --- | --- | --- |
| estimates | M13 Repair desk and parts | master | 5 | 10.2.50 | Estimates for repair desk and parts. |
| part_issues | M13 Repair desk and parts | ledger | 6 | 10.2.51 | Part issues for repair desk and parts. |
| job_events | M13 Repair desk and parts | ledger | 6 | 10.2.52 | Job events for repair desk and parts. |
| counts | M14 Stocktake and loss review | doc | 4 | 10.2.53 | Counts for stocktake and loss review. |
| observations | M14 Stocktake and loss review | master | 6 | 10.2.54 | Observations for stocktake and loss review. |
| discrepancies | M14 Stocktake and loss review | master | 5 | 10.2.55 | Discrepancies for stocktake and loss review. |
| adjustments | M14 Stocktake and loss review | master | 5 | 10.2.56 | Adjustments for stocktake and loss review. |
| shifts | M15 Daily finance and accounting | doc | 5 | 10.2.57 | Shifts for daily finance and accounting. |
| cash_entries | M15 Daily finance and accounting | ledger | 6 | 10.2.58 | Cash entries for daily finance and accounting. |
| closings | M15 Daily finance and accounting | master | 5 | 10.2.59 | Closings for daily finance and accounting. |
| journals | M15 Daily finance and accounting | ledger | 6 | 10.2.60 | Journals for daily finance and accounting. |
| report_runs | M16 Reporting and governance | master | 5 | 10.2.61 | Report runs for reporting and governance. |
| audit_events | M16 Reporting and governance | ledger | 6 | 10.2.62 | Audit events for reporting and governance. |
| imports | M16 Reporting and governance | doc | 5 | 10.2.63 | Imports for reporting and governance. |
| documents | M16 Reporting and governance | master | 6 | 10.2.64 | Documents for reporting and governance. |

## Appendix D. API Endpoint Inventory

The API exposes 391 endpoints across 65 resources. The table summarizes endpoints per module; full specifications are in Section 15.

| Module | Resources | Endpoints | ID range | Idempotent endpoints |
| --- | --- | --- | --- | --- |
| M01 Stores and access control | outlets, terminals, users, grants, auth | 31 | API-IAM-001 – API-IAM-031 | 0 |
| M02 Products and compatibility | models, skus, barcodes, compatibility | 26 | API-CAT-001 – API-CAT-026 | 1 |
| M03 Devices and identifiers | devices, identifiers, condition_checks, device_events | 20 | API-DEV-001 – API-DEV-020 | 4 |
| M04 Suppliers and receiving | suppliers, purchase_orders, receipts, receipt_lines | 28 | API-PUR-001 – API-PUR-028 | 6 |
| M05 Inventory and transfers | locations, balances, movements, transfers | 22 | API-INV-001 – API-INV-022 | 5 |
| M06 Prices and bundles | prices, bundles, promotions, overrides | 26 | API-PRC-001 – API-PRC-026 | 1 |
| M07 Counter sales and invoices | carts, cart_lines, sales, sale_lines | 22 | API-POS-001 – API-POS-022 | 3 |
| M08 Payments and credit balances | tenders, provider_events, fx_rates, store_credits | 24 | API-PAY-001 – API-PAY-024 | 4 |
| M09 Customers and reservations | customers, consents, reservations, deposits | 24 | API-CRM-001 – API-CRM-024 | 2 |
| M10 Warranty and supplier claims | policies, entitlements, claims, supplier_cases | 30 | API-WAR-001 – API-WAR-030 | 4 |
| M11 Returns and exchanges | returns, inspections, refunds, exchanges | 28 | API-RET-001 – API-RET-028 | 4 |
| M12 Trade-ins and used merchandise | intakes, appraisals, trade_offers, acquisitions | 26 | API-TRD-001 – API-TRD-026 | 6 |
| M13 Repair desk and parts | jobs, estimates, part_issues, job_events | 22 | API-REP-001 – API-REP-022 | 4 |
| M14 Stocktake and loss review | counts, observations, discrepancies, adjustments | 25 | API-CNT-001 – API-CNT-025 | 4 |
| M15 Daily finance and accounting | shifts, cash_entries, closings, journals | 18 | API-FIN-001 – API-FIN-018 | 4 |
| M16 Reporting and governance | report_runs, audit_events, imports, documents | 19 | API-RPT-001 – API-RPT-019 | 2 |

## Appendix E. UI Screen Inventory and Navigation Map

The sidebar hierarchy, screen inventory and routes are specified in Sections 14.1 and 14.3. The table below groups screens by top-level navigation entry.

| Navigation group | Screens |
| --- | --- |
| Stores and access control > Outlets | Stores and access control > Outlets (UI-IAM-01) |
| Stores and access control > Terminals | Stores and access control > Terminals (UI-IAM-02) |
| Stores and access control > Users | Stores and access control > Users (UI-IAM-03) |
| Stores and access control > Grants | Stores and access control > Grants (UI-IAM-04) |
| Products and compatibility > Models | Products and compatibility > Models (UI-CAT-01) |
| Products and compatibility > Skus | Products and compatibility > Skus (UI-CAT-02) |
| Products and compatibility > Barcodes | Products and compatibility > Barcodes (UI-CAT-03) |
| Products and compatibility > Compatibility | Products and compatibility > Compatibility (UI-CAT-04) |
| Devices and identifiers > Devices | Devices and identifiers > Devices (UI-DEV-01) |
| Devices and identifiers > Identifiers | Devices and identifiers > Identifiers (UI-DEV-02) |
| Devices and identifiers > Condition checks | Devices and identifiers > Condition checks (UI-DEV-03) |
| Devices and identifiers > Device events | Devices and identifiers > Device events (UI-DEV-04) |
| Suppliers and receiving > Suppliers | Suppliers and receiving > Suppliers (UI-PUR-01) |
| Suppliers and receiving > Purchase orders | Suppliers and receiving > Purchase orders (UI-PUR-02) |
| Suppliers and receiving > Receipts | Suppliers and receiving > Receipts (UI-PUR-03) |
| Suppliers and receiving > Receipt lines | Suppliers and receiving > Receipt lines (UI-PUR-04) |
| Inventory and transfers > Locations | Inventory and transfers > Locations (UI-INV-01) |
| Inventory and transfers > Balances | Inventory and transfers > Balances (UI-INV-02) |
| Inventory and transfers > Movements | Inventory and transfers > Movements (UI-INV-03) |
| Inventory and transfers > Transfers | Inventory and transfers > Transfers (UI-INV-04) |
| Prices and bundles > Prices | Prices and bundles > Prices (UI-PRC-01) |
| Prices and bundles > Bundles | Prices and bundles > Bundles (UI-PRC-02) |
| Prices and bundles > Promotions | Prices and bundles > Promotions (UI-PRC-03) |
| Prices and bundles > Overrides | Prices and bundles > Overrides (UI-PRC-04) |
| Counter sales and invoices > Carts | Counter sales and invoices > Carts (UI-POS-01) |

Appendix E. UI Screen Inventory and Navigation Map

| Navigation group | Screens |
| --- | --- |
| Counter sales and invoices > Cart lines | Counter sales and invoices > Cart lines (UI-POS-02) |
| Counter sales and invoices > Sales | Counter sales and invoices > Sales (UI-POS-03) |
| Counter sales and invoices > Sale lines | Counter sales and invoices > Sale lines (UI-POS-04) |
| Payments and credit balances > Tenders | Payments and credit balances > Tenders (UI-PAY-01) |
| Payments and credit balances > Provider events | Payments and credit balances > Provider events (UI-PAY-02) |
| Payments and credit balances > Fx rates | Payments and credit balances > Fx rates (UI-PAY-03) |
| Payments and credit balances > Store credits | Payments and credit balances > Store credits (UI-PAY-04) |
| Customers and reservations > Customers | Customers and reservations > Customers (UI-CRM-01) |
| Customers and reservations > Consents | Customers and reservations > Consents (UI-CRM-02) |
| Customers and reservations > Reservations | Customers and reservations > Reservations (UI-CRM-03) |
| Customers and reservations > Deposits | Customers and reservations > Deposits (UI-CRM-04) |
| Warranty and supplier claims > Policies | Warranty and supplier claims > Policies (UI-WAR-01) |
| Warranty and supplier claims > Entitlements | Warranty and supplier claims > Entitlements (UI-WAR-02) |
| Warranty and supplier claims > Claims | Warranty and supplier claims > Claims (UI-WAR-03) |
| Warranty and supplier claims > Supplier cases | Warranty and supplier claims > Supplier cases (UI-WAR-04) |
| Returns and exchanges > Returns | Returns and exchanges > Returns (UI-RET-01) |
| Returns and exchanges > Inspections | Returns and exchanges > Inspections (UI-RET-02) |
| Returns and exchanges > Refunds | Returns and exchanges > Refunds (UI-RET-03) |
| Returns and exchanges > Exchanges | Returns and exchanges > Exchanges (UI-RET-04) |
| Trade-ins and used merchandise > Intakes | Trade-ins and used merchandise > Intakes (UI-TRD-01) |
| Trade-ins and used merchandise > Appraisals | Trade-ins and used merchandise > Appraisals (UI-TRD-02) |
| Trade-ins and used merchandise > Trade offers | Trade-ins and used merchandise > Trade offers (UI-TRD-03) |
| Trade-ins and used merchandise > Acquisitions | Trade-ins and used merchandise > Acquisitions (UI-TRD-04) |
| Repair desk and parts > Jobs | Repair desk and parts > Jobs (UI-REP-01) |
| Repair desk and parts > Estimates | Repair desk and parts > Estimates (UI-REP-02) |
| Repair desk and parts > Part issues | Repair desk and parts > Part issues (UI-REP-03) |
| Repair desk and parts > Job events | Repair desk and parts > Job events (UI-REP-04) |
| Stocktake and loss review > Counts | Stocktake and loss review > Counts (UI-CNT-01) |

Appendix E. UI Screen Inventory and Navigation Map

| Navigation group | Screens |
| --- | --- |
| Stocktake and loss review > Observations | Stocktake and loss review > Observations (UI-CNT-02) |
| Stocktake and loss review > Discrepancies | Stocktake and loss review > Discrepancies (UI-CNT-03) |
| Stocktake and loss review > Adjustments | Stocktake and loss review > Adjustments (UI-CNT-04) |
| Daily finance and accounting > Shifts | Daily finance and accounting > Shifts (UI-FIN-01) |
| Daily finance and accounting > Cash entries | Daily finance and accounting > Cash entries (UI-FIN-02) |
| Daily finance and accounting > Closings | Daily finance and accounting > Closings (UI-FIN-03) |
| Daily finance and accounting > Journals | Daily finance and accounting > Journals (UI-FIN-04) |
| Reporting and governance > Report runs | Reporting and governance > Report runs (UI-RPT-01) |
| Reporting and governance > Audit events | Reporting and governance > Audit events (UI-RPT-02) |
| Reporting and governance > Imports | Reporting and governance > Imports (UI-RPT-03) |
| Reporting and governance > Documents | Reporting and governance > Documents (UI-RPT-04) |
| Login | Login (UI-AUT-01) |
| Counter sales and invoices > Counter checkout | Counter sales and invoices > Counter checkout (UI-POS-05) |
| Devices and identifiers > Unit history | Devices and identifiers > Unit history (UI-DEV-05) |
| Warranty and supplier claims > Coverage review | Warranty and supplier claims > Coverage review (UI-WAR-05) |
| Trade-ins and used merchandise > Trade-in settlement | Trade-ins and used merchandise > Trade-in settlement (UI-TRD-05) |
| Repair desk and parts > Service collection | Repair desk and parts > Service collection (UI-REP-05) |
| Daily finance and accounting > Shift review | Daily finance and accounting > Shift review (UI-FIN-05) |

## Appendix F. Accounting Export and Control Accounts

Each example is a proposed mapping for a specific business event. Finance approves recognition timing and account codes.

Proposed export accounts

| Code | Account | Type | Normal balance | Group |
| --- | --- | --- | --- | --- |
| 101 | Cash | Asset | DR | No |
| 102 | QR clearing | Asset | DR | No |
| 130 | Inventory | Asset | DR | No |
| 201 | Supplier payable | Liability | CR | No |
| 210 | Customer deposit | Liability | CR | No |
| 220 | Trade credit | Liability | CR | No |
| 400 | Retail sales | Income | CR | No |
| 410 | Service revenue | Income | CR | No |
| 501 | Cost of sales | Expense | DR | No |

| Example | Transaction | Trigger and transaction boundary | Debit | Credit | Balanced | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| EX-01 | Receive two phones | Accepted same-cost units plus freight | 130 Inventory 620.00 | 201 Supplier payable 620.00 | Yes | USD 310 landed cost per device. |
| EX-02 | Phone and case sale | Sale posted | 101 Cash 99.00; 102 QR clearing 300.00; 501 Cost of sales 318.00 | 400 Retail sales 399.00; 130 Inventory 318.00 | Yes | USD 717 in each column. Tax-free exercise. |
| EX-03 | Return case | Original allocation returned to cash and accepted stock | 400 Retail sales 19.00; 130 Inventory 8.00 | 101 Cash 19.00; 501 Cost of sales 8.00 | Yes | USD 19 assigned net proceeds, USD 8 cost. Resale requires inspection. |
| EX-04 | Customer preorder | Cash deposit | 101 Cash 50.00 | 210 Customer deposit 50.00 | Yes | Customer balance remains attributable. |
| EX-05 | Trade-in acquisition | Accepted used phone | 130 Inventory 100.00 | 220 Trade credit 100.00 | Yes | Store credit issued against acquired unit. |
| EX-06 | Trade-in redemption | Separate USD 399 purchase | 220 Trade credit 100.00; 101 Cash 299.00; 501 Cost of sales 318.00 | 400 Retail sales 399.00; 130 Inventory 318.00 | Yes | Apply credit once and collect the remaining cash. |
| EX-07 | Service collection | Paid repair | 101 Cash 45.00 | 410 Service revenue 45.00 | Yes | Illustrative USD 30 parts charge and USD 15 labor. Record actual part cost at issue. |

Export each source event once per currency and retain its event ID on replay. Use a linked reversal to correct posted errors.

## Appendix G. Document Numbering Conventions

Use tenant-scoped UUIDs for internal identities, branch-issued sequential document numbers for receipts and credits, and an independent service case series. PP01-INV-000017 identifies a sale. D001 identifies the physical device. RMA-017 and SRV-021 identify separate supplier and customer-service matters. Never reassign a retired internal identity to an unrelated unit. A correction records who authorized it and which prior evidence remains available.

## Appendix H. Business Document Status Transitions

Allowed transitions for every document table. Any other transition returns 409 INVALID_STATE. The status CHECK constraint of each table lists exactly these states.

| Document table | Module | Allowed transitions |
| --- | --- | --- |
| purchase_orders | M04 Suppliers and receiving | draft → submitted → approved → received → closed |
| receipts | M04 Suppliers and receiving | draft → posted → reversed |
| transfers | M05 Inventory and transfers | draft → dispatched → received; dispatched → disputed; disputed → received |
| carts | M07 Counter sales and invoices | open → held → resumed → completed; open → completed; held → expired |
| sales | M07 Counter sales and invoices | draft → posted; draft → voided |
| tenders | M08 Payments and credit balances | pending → verified → applied; pending → failed; pending → uncertain; uncertain → verified |
| reservations | M09 Customers and reservations | requested → allocated → converted; requested → cancelled; allocated → cancelled |
| claims | M10 Warranty and supplier claims | draft → submitted → approved → closed; submitted → denied → closed |
| supplier_cases | M10 Warranty and supplier claims | open → dispatched → received → reconciled |
| returns | M11 Returns and exchanges | requested → approved → inspected → resolved; requested → rejected |
| refunds | M11 Returns and exchanges | requested → submitted → paid; submitted → uncertain; uncertain → paid; uncertain → failed |
| trade_offers | M12 Trade-ins and used merchandise | draft → accepted → settled; draft → declined; draft → expired |
| jobs | M13 Repair desk and parts | received → estimated → approved → working → ready → delivered; estimated → declined |
| counts | M14 Stocktake and loss review | planned → frozen → counted → reviewed → closed |
| shifts | M15 Daily finance and accounting | open → counted → closed |
| imports | M16 Reporting and governance | staged → validated → committed; staged → rejected |

Sales lifecycle

Claims lifecycle

Jobs lifecycle

## Appendix I. Sample Business Data and Transaction Scenarios

All people, model codes and prices are fictional. At PP01, Chan Lina chooses P10, 128 GB, black, unit D001, and case C01. D001 has two masked IMEI references ending in 0142 and 0167. They are display aliases without live device information. D009 is a replacement example and U007 a used trade-in. The remaining examples reset their starting state unless linked explicitly.

| Fixture | Calculation | Expected result |
| --- | --- | --- |
| Receipt | USD 600 purchase plus USD 20 freight spread equally over two phones | USD 310 landed cost per phone |
| Basket | USD 400 handset plus USD 20 case less USD 21 promotion | USD 399 payable at zero tax |
| Allocation | USD 21 × 400/420 and USD 21 × 20/420 | USD 20 and USD 1 discounts, producing USD 380 and USD 19 net |
| Gross margin | USD 399 less handset cost USD 310 and case cost USD 8 | USD 81 gross profit and 20.30% margin |
| Tender | USD 99 cash plus USD 300 verified QR | Zero balance, USD 99 drawer effect |
| Rate example | USD 399 × 4000 | KHR 1,596,000 equivalent |
| Separate tax fixture | USD 399 × illustrative 10% exclusive tax | USD 39.90 tax and USD 438.90 total |
| Deposit | USD 399 less USD 50 deposit | USD 349 due |
| Used-device credit | USD 399 less USD 100 credit | USD 299 due |
| Warranty | Twelve months from 12 December 2026 under the fixture rule | Last eligible day 11 December 2027 |
| Repair charge | USD 30 part plus USD 15 labor | USD 45 payable before any applicable tax |
| Drawer | USD 50 plus USD 99 less USD 10 | USD 139 expected, USD 138 counted, minus USD 1 difference |

## Appendix J. Environment Variable and Configuration Specifications

| Setting | Example or source | Control |
| --- | --- | --- |
| DEFAULT_TIMEZONE | Asia/Phnom_Penh | Render local business and warranty dates. |
| CLAIM_TTL_SECONDS | 600 example | Use authoritative server expiration for temporary cart claims. |
| IDENTIFIER_PROFILE | Per manufacturer and SKU | Select supported reference kinds, slots, comparison and display rules. |
| PAYMENT_KEY_ID | Managed alias | Authenticate notifications and rotate scoped credentials. |
| DATABASE_URL / QUEUE_URL | Private secret references | Keep privileged maintenance access separate. |
| MEDIA_BUCKET | Private merchant namespace | Authorize customer evidence retrieval and log sensitive releases. |
| DEVICE_PROFILE | Approved terminal binding | Select scanner, label and receipt output settings. |

## Appendix K. Business Document Templates

The retail invoice identifies branch, receipt, date, model and exact SKU, sold unit reference, approved identifier display, bundle allocation, tax, tender and change. A warranty slip gives issuer, original sale, covered device, duration, exceptions and service channel. A repair intake lists the customer's property and accessories, condition, requested work, approval reference and collection requirements. The trade-in acknowledgment records submitted identity evidence by reference, temporary custody, condition, accepted offer and final disposition. A supplier case links each outgoing device and any replacement with dates and acknowledgments.

## Appendix L. Data Migration and Reconciliation Plan

Stage the legacy product hierarchy before importing units. Build a crosswalk from each historical identifier to a single physical device. Quarantine duplicate active references, unidentified ownership, impossible balances and inconsistent supplier replacements. Load quantity goods separately. Compare counts by outlet, unique device totals, historical costs, open deposits, outstanding credits, customer property and supplier-held cases. Freeze source posting, capture a final delta and obtain finance and stock sign-off before enabling sales. If reconciliation fails, retain the old system's controlled state and restore the rehearsal snapshot before retrying.

## Appendix M. Outstanding Stakeholder Decisions and Assumptions

| Decision | Proposed baseline | Owner and status |
| --- | --- | --- |
| Retail scope | ICT BMC, Cambodia. Multi-store electronics and phone retail with accessories, warranty, trade-ins and a service desk | Retail director, pending |
| Tracking | Per-SKU IMEI, manufacturer serial or count tracking. Confirm required slots, label formats and authorized corrections | Inventory lead, pending |
| Pricing and returns | Proportional allocation, refund caps, claim duration, damaged returns, accessory moving-average and unit-specific device costs | Finance and operations, pending |
| Warranty and repairs | Confirm manufacturer versus store coverage, replacement treatment, parts authorization, collection authority and service evidence | Service manager, pending |
| Used merchandise | Approve ownership evidence, condition grading, required data-clearance evidence and resale release authority | Buyer and local adviser, pending |
| Localization | English/Khmer, USD/KHR, Asia/Phnom_Penh, effective-date tax and currency rounding. Test values require confirmation. | Finance lead and Cambodian adviser, pending |
| Providers and privacy | Choose payment provider, approved hardware, service integrations, identifier display policy and customer evidence retention | Technology and privacy leads, pending |
| Technology | Next.js, TypeScript, Tailwind CSS, shadcn/ui, FastAPI, Pydantic, SQLAlchemy 2, PostgreSQL RLS, Redis, MinIO/S3, Docker Compose, JWT and RBAC | Technical lead, pending |
| Operations | Cloud multi-tenant and on-premises options. Confirm reference load, backup recovery and offline procedures. | Retail director, pending |

## Appendix N. Requirements Coverage Summary and Quality Control Report

### N.1 Coverage Summary (actual counts generated from the registry)

| Item | Count |
| --- | --- |
| Modules | 16 |
| Functional requirements (total) | 136 |
| — Mandatory | 136 |
| — Optional | 0 |
| Business rules | 39 |
| Non-functional requirements | 45 |
| Security requirements | 30 |
| Localization requirements | 5 |
| Database tables | 64 |
| Database columns (table-specific) | 369 |
| API resources | 65 |
| API endpoints | 391 |
| Permission codes | 216 |
| Roles | 12 |
| UI screens | 71 |
| Wireframes | 13 |
| Business workflows | 15 |
| Reports | 18 |
| Acceptance criteria (FR + NFR + SEC) | 211 |
| Given-When-Then test scenarios | 88 |
| Acceptance test cases (AT, one per FR) | 136 |
| Journal examples (all balanced) | 7 |
| Integration requirements | 7 |
| Figures (including wireframes) | 40 |

N.1 Coverage Summary (actual counts generated from the registry)

| Item | Count |
| --- | --- |
| Mandatory FRs with explicit GWT scenarios | 70 |
| Mandatory FRs without a UI screen (backend-only) | 0 |

### N.2 Internal Consistency Checks

The checks below were executed automatically by the document generator before export. "FAIL" items, if any, are listed with detail and are tracked in Appendix M.

| Check | Result | Detail |
| --- | --- | --- |
| All foreign keys reference defined tables | Pass |  |
| No FLOAT/DOUBLE/REAL types in data dictionary | Pass |  |
| Monetary columns use exact NUMERIC types | Pass |  |
| Every document table has defined status transitions (Appendix H) | Pass |  |
| State diagram sale_state uses only statuses defined for sales | Pass |  |
| State diagram claim_state uses only statuses defined for claims | Pass |  |
| State diagram repair_state uses only statuses defined for jobs | Pass |  |
| Resource table exists (65 items) | Pass |  |
| Every API permission code is granted to at least one role in the matrix | Pass |  |
| Business rule IDs unique | Pass | 39 rules |
| All API references in FRs resolve to defined endpoints | Pass | [] |
| All table references in FRs exist in the data dictionary | Pass | [] |
| All business-rule references in FRs exist | Pass | [] |
| FR IDs unique and sequential | Pass |  |
| All mandatory FRs use "The system shall" | Pass |  |
| All 16 modules have functional requirements | Pass |  |
| Every UI screen maps to at least one backend endpoint | Pass |  |
| All test-scenario traces resolve to endpoints or business rules | Pass | [] |
| Workflow WF-01 API references resolve | Pass |  |
| Workflow WF-01 traces to at least one FR | Pass |  |
| Workflow WF-02 API references resolve | Pass |  |

N.2 Internal Consistency Checks

| Check | Result | Detail |
| --- | --- | --- |
| Workflow WF-02 traces to at least one FR | Pass |  |
| Workflow WF-03 API references resolve | Pass |  |
| Workflow WF-03 traces to at least one FR | Pass |  |
| Workflow WF-04 API references resolve | Pass |  |
| Workflow WF-04 traces to at least one FR | Pass |  |
| Workflow WF-05 API references resolve | Pass |  |
| Workflow WF-05 traces to at least one FR | Pass |  |
| Workflow WF-06 API references resolve | Pass |  |
| Workflow WF-06 traces to at least one FR | Pass |  |
| Workflow WF-07 API references resolve | Pass |  |
| Workflow WF-07 traces to at least one FR | Pass |  |
| Workflow WF-08 API references resolve | Pass |  |
| Workflow WF-08 traces to at least one FR | Pass |  |
| Workflow WF-09 API references resolve | Pass |  |
| Workflow WF-09 traces to at least one FR | Pass |  |
| Workflow WF-10 API references resolve | Pass |  |
| Workflow WF-10 traces to at least one FR | Pass |  |
| Workflow WF-11 API references resolve | Pass |  |
| Workflow WF-11 traces to at least one FR | Pass |  |
| Workflow WF-12 API references resolve | Pass |  |
| Workflow WF-12 traces to at least one FR | Pass |  |
| Workflow WF-13 API references resolve | Pass |  |
| Workflow WF-13 traces to at least one FR | Pass |  |
| Workflow WF-14 API references resolve | Pass |  |
| Workflow WF-14 traces to at least one FR | Pass |  |
| Workflow WF-15 API references resolve | Pass |  |
| Workflow WF-15 traces to at least one FR | Pass |  |
| All journal examples are balanced (Σ debit = Σ credit) | Pass | 7 examples checked |

N.2 Internal Consistency Checks

| Check | Result | Detail |
| --- | --- | --- |
| Every table appears in at least one module ERD | Pass |  |
| All ERD entities are defined tables | Pass |  |
| Every table appears exactly once in Section 10.2 | Pass |  |
| All report source tables are defined | Pass | [] |
| Every mandatory FR has an acceptance criterion | Pass |  |
| Every mandatory FR has an acceptance test case (AT) in the RTM | Pass | 136 AT cases |
| Every business rule is referenced by at least one FR or test | Pass |  |
| Every FR ID referenced in the document exists | Pass |  |
| Every API ID referenced in the document exists | Pass |  |
| Every business rule ID referenced in the document exists | Pass |  |
| Every UI screen ID referenced exists | Pass |  |
| Every test scenario ID referenced exists | Pass |  |
| Declared coverage counts equal registry counts | Pass | FR 136, BR 39, tables 64, endpoints 391, screens 71, workflows 15, reports 18, TS 88 |

### N.3 Backend-Only Requirements

These mandatory requirements have no dedicated screen because they are enforced in the backend or by infrastructure; they are verified through API and integration tests: .

## Appendix O. Mermaid Diagram Source

The rendered figures in this document were produced from the Mermaid definitions below. Keep them under version control with the requirement registry and re-render when the specification changes. Wireframes are produced from HTML mock-ups and are not Mermaid diagrams.

### O.context — System context of the Retail POS for Electronics & Phone Shops

flowchart TB

N0["Store staff"]

N1["Retail platform"]

N2["Payment provider"]

N3["Workshop"]

N4["Supplier service desk"]

N5["Finance export"]

N0 --> N1

N1 --> N2

N3 --> N1

N1 --> N4

N1 --> N5

### O.modules — Module dependency map

flowchart TB

N0["Purchase"]

N1["Device registration"]

N2["Available stock"]

N3["Sale"]

N4["Warranty"]

N5["Supplier claim"]

N6["Return inspection"]

N7["Resale decision"]

N0 --> N1

N1 --> N2

N2 --> N3

N3 --> N4

N4 --> N5

N3 --> N6

N6 --> N7

### O.erd_core — Conceptual ERD of core entities

erDiagram

models ||--o{ skus : ""

skus ||--o{ devices : ""

devices ||--o{ identifiers : ""

locations ||--o{ balances : ""

skus ||--o{ balances : ""

devices |o--o{ balances : ""

skus ||--o{ movements : ""

devices |o--o{ movements : ""

locations |o--o{ movements : ""

locations |o--o{ movements : ""

carts ||--o{ cart_lines : ""

skus ||--o{ cart_lines : ""

devices |o--o{ cart_lines : ""

carts ||--o{ sales : ""

sales ||--o{ sale_lines : ""

skus ||--o{ sale_lines : ""

devices |o--o{ sale_lines : ""

sales ||--o{ tenders : ""

sale_lines ||--o{ entitlements : ""

devices ||--o{ entitlements : ""

entitlements ||--o{ claims : ""

devices ||--o{ jobs : ""

### O.erd_02 — ERD — Stores and access control

erDiagram

outlets ||--o{ terminals : ""

users ||--o{ grants : ""

outlets ||--o{ grants : ""

### O.erd_03 — ERD — Products and compatibility

erDiagram

models ||--o{ skus : ""

skus ||--o{ barcodes : ""

skus ||--o{ compatibility : ""

models ||--o{ compatibility : ""

### O.erd_04 — ERD — Devices and identifiers

erDiagram

skus ||--o{ devices : ""

devices ||--o{ identifiers : ""

users |o--o{ identifiers : ""

devices ||--o{ condition_checks : ""

users ||--o{ condition_checks : ""

devices ||--o{ device_events : ""

users ||--o{ device_events : ""

### O.erd_05 — ERD — Suppliers and receiving

erDiagram

skus ||--o{ devices : ""

suppliers ||--o{ purchase_orders : ""

purchase_orders ||--o{ receipts : ""

users ||--o{ receipts : ""

suppliers ||--o{ receipts : ""

receipts ||--o{ receipt_lines : ""

skus ||--o{ receipt_lines : ""

devices |o--o{ receipt_lines : ""

### O.erd_06 — ERD — Inventory and transfers

erDiagram

skus ||--o{ devices : ""

outlets ||--o{ locations : ""

locations ||--o{ balances : ""

skus ||--o{ balances : ""

devices |o--o{ balances : ""

skus ||--o{ movements : ""

devices |o--o{ movements : ""

locations |o--o{ movements : ""

locations |o--o{ movements : ""

locations ||--o{ transfers : ""

locations ||--o{ transfers : ""

### O.erd_07 — ERD — Prices and bundles

erDiagram

skus ||--o{ prices : ""

outlets ||--o{ prices : ""

skus ||--o{ overrides : ""

users ||--o{ overrides : ""

users |o--o{ overrides : ""

### O.erd_08 — ERD — Counter sales and invoices

erDiagram

skus ||--o{ devices : ""

terminals ||--o{ carts : ""

customers |o--o{ carts : ""

carts ||--o{ cart_lines : ""

skus ||--o{ cart_lines : ""

devices |o--o{ cart_lines : ""

promotions |o--o{ cart_lines : ""

carts ||--o{ sales : ""

sales ||--o{ sale_lines : ""

skus ||--o{ sale_lines : ""

devices |o--o{ sale_lines : ""

### O.erd_09 — ERD — Payments and credit balances

erDiagram

sales ||--o{ tenders : ""

fx_rates |o--o{ tenders : ""

tenders |o--o{ provider_events : ""

customers ||--o{ store_credits : ""

### O.erd_10 — ERD — Customers and reservations

erDiagram

skus ||--o{ devices : ""

customers ||--o{ consents : ""

customers ||--o{ reservations : ""

skus ||--o{ reservations : ""

devices |o--o{ reservations : ""

reservations ||--o{ deposits : ""

### O.erd_11 — ERD — Warranty and supplier claims

erDiagram

skus ||--o{ devices : ""

skus ||--o{ sale_lines : ""

devices |o--o{ sale_lines : ""

skus ||--o{ policies : ""

sale_lines ||--o{ entitlements : ""

devices ||--o{ entitlements : ""

policies ||--o{ entitlements : ""

entitlements ||--o{ claims : ""

users |o--o{ claims : ""

claims ||--o{ supplier_cases : ""

suppliers ||--o{ supplier_cases : ""

devices |o--o{ supplier_cases : ""

devices |o--o{ supplier_cases : ""

### O.erd_12 — ERD — Returns and exchanges

erDiagram

devices |o--o{ sale_lines : ""

sale_lines ||--o{ returns : ""

devices |o--o{ returns : ""

users ||--o{ returns : ""

users |o--o{ returns : ""

returns ||--o{ inspections : ""

users ||--o{ inspections : ""

returns ||--o{ refunds : ""

users |o--o{ refunds : ""

returns ||--o{ exchanges : ""

devices ||--o{ exchanges : ""

### O.erd_13 — ERD — Trade-ins and used merchandise

erDiagram

customers ||--o{ intakes : ""

devices ||--o{ intakes : ""

intakes ||--o{ appraisals : ""

users ||--o{ appraisals : ""

appraisals ||--o{ trade_offers : ""

users |o--o{ trade_offers : ""

trade_offers ||--o{ acquisitions : ""

devices ||--o{ acquisitions : ""

users |o--o{ acquisitions : ""

### O.erd_14 — ERD — Repair desk and parts

erDiagram

skus ||--o{ devices : ""

estimates |o--o{ jobs : ""

customers ||--o{ jobs : ""

devices ||--o{ jobs : ""

jobs ||--o{ estimates : ""

jobs ||--o{ part_issues : ""

skus ||--o{ part_issues : ""

jobs ||--o{ job_events : ""

users ||--o{ job_events : ""

### O.erd_15 — ERD — Stocktake and loss review

erDiagram

skus ||--o{ devices : ""

locations ||--o{ counts : ""

users ||--o{ counts : ""

counts ||--o{ observations : ""

devices |o--o{ observations : ""

skus ||--o{ observations : ""

users ||--o{ observations : ""

counts ||--o{ discrepancies : ""

discrepancies ||--o{ adjustments : ""

users ||--o{ adjustments : ""

users |o--o{ adjustments : ""

### O.erd_16 — ERD — Daily finance and accounting

erDiagram

terminals ||--o{ shifts : ""

users ||--o{ shifts : ""

shifts ||--o{ cash_entries : ""

tenders |o--o{ cash_entries : ""

shifts ||--o{ closings : ""

users |o--o{ closings : ""

### O.erd_17 — ERD — Reporting and governance

erDiagram

users ||--o{ report_runs : ""

### O.three_tier — Three-tier architecture with modular monolith backend

flowchart TB

N0["Register and service UI"]

N1["FastAPI"]

N2["PostgreSQL"]

N3["Private artifact store"]

N4["Outbox worker"]

N5["Provider adapter"]

N0 --> N1

N1 --> N2

N1 --> N3

N2 --> N4

N4 --> N5

### O.deploy — Docker deployment architecture

flowchart TB

N0["TLS gateway"]

N1["Web"]

N2["API"]

N3["Private data"]

N4["Backup"]

N5["Worker"]

N0 --> N1

N1 --> N2

N2 --> N3

N3 --> N4

N5 --> N3

### O.auth — Authentication and token sequence

flowchart TB

N0["Staff identity"]

N1["Verify session"]

N2["Check store and shift"]

N3["Check action and fields"]

N0 --> N1

N1 --> N2

N2 --> N3

### O.posting — Posting

flowchart TB

N0["Verified tender"]

N1["Lock claims"]

N2["Claims valid"]

N3["Post sale and issue"]

N4["Warranty and print job"]

N5["Claim lost"]

N6["Record unapplied funds"]

N0 --> N1

N1 --> N2

N2 --> N3

N3 --> N4

N1 --> N5

N5 --> N6

### O.nav — Application navigation map (top-level sidebar groups)

flowchart LR

APP["EPOS"]

APP --> N0["Stores and access control > Outlets"]

APP --> N1["Stores and access control > Terminals"]

APP --> N2["Stores and access control > Users"]

APP --> N3["Stores and access control > Grants"]

APP --> N4["Products and compatibility > Models"]

APP --> N5["Products and compatibility > Skus"]

APP --> N6["Products and compatibility > Barcodes"]

APP --> N7["Products and compatibility > Compatibility"]

APP --> N8["Devices and identifiers > Devices"]

APP --> N9["Devices and identifiers > Identifiers"]

APP --> N10["Devices and identifiers > Condition checks"]

APP --> N11["Devices and identifiers > Device events"]

APP --> N12["Suppliers and receiving > Suppliers"]

APP --> N13["Suppliers and receiving > Purchase orders"]

APP --> N14["Suppliers and receiving > Receipts"]

APP --> N15["Suppliers and receiving > Receipt lines"]

APP --> N16["Inventory and transfers > Locations"]

APP --> N17["Inventory and transfers > Balances"]

APP --> N18["Inventory and transfers > Movements"]

APP --> N19["Inventory and transfers > Transfers"]

APP --> N20["Prices and bundles > Prices"]

APP --> N21["Prices and bundles > Bundles"]

APP --> N22["Prices and bundles > Promotions"]

APP --> N23["Prices and bundles > Overrides"]

APP --> N24["Counter sales and invoices > Carts"]

APP --> N25["Counter sales and invoices > Cart lines"]

APP --> N26["Counter sales and invoices > Sales"]

APP --> N27["Counter sales and invoices > Sale lines"]

APP --> N28["Payments and credit balances > Tenders"]

APP --> N29["Payments and credit balances > Provider events"]

APP --> N30["Payments and credit balances > Fx rates"]

APP --> N31["Payments and credit balances > Store credits"]

APP --> N32["Customers and reservations > Customers"]

APP --> N33["Customers and reservations > Consents"]

APP --> N34["Customers and reservations > Reservations"]

APP --> N35["Customers and reservations > Deposits"]

APP --> N36["Warranty and supplier claims > Policies"]

APP --> N37["Warranty and supplier claims > Entitlements"]

APP --> N38["Warranty and supplier claims > Claims"]

APP --> N39["Warranty and supplier claims > Supplier cases"]

APP --> N40["Returns and exchanges > Returns"]

APP --> N41["Returns and exchanges > Inspections"]

APP --> N42["Returns and exchanges > Refunds"]

APP --> N43["Returns and exchanges > Exchanges"]

APP --> N44["Trade-ins and used merchandise > Intakes"]

APP --> N45["Trade-ins and used merchandise > Appraisals"]

APP --> N46["Trade-ins and used merchandise > Trade offers"]

APP --> N47["Trade-ins and used merchandise > Acquisitions"]

APP --> N48["Repair desk and parts > Jobs"]

APP --> N49["Repair desk and parts > Estimates"]

APP --> N50["Repair desk and parts > Part issues"]

APP --> N51["Repair desk and parts > Job events"]

APP --> N52["Stocktake and loss review > Counts"]

APP --> N53["Stocktake and loss review > Observations"]

APP --> N54["Stocktake and loss review > Discrepancies"]

APP --> N55["Stocktake and loss review > Adjustments"]

APP --> N56["Daily finance and accounting > Shifts"]

APP --> N57["Daily finance and accounting > Cash entries"]

APP --> N58["Daily finance and accounting > Closings"]

APP --> N59["Daily finance and accounting > Journals"]

APP --> N60["Reporting and governance > Report runs"]

APP --> N61["Reporting and governance > Audit events"]

APP --> N62["Reporting and governance > Imports"]

APP --> N63["Reporting and governance > Documents"]

APP --> N65["Counter sales and invoices > Counter checkout"]

APP --> N66["Devices and identifiers > Unit history"]

APP --> N67["Warranty and supplier claims > Coverage review"]

APP --> N68["Trade-ins and used merchandise > Trade-in settlement"]

APP --> N69["Repair desk and parts > Service collection"]

APP --> N70["Daily finance and accounting > Shift review"]

### O.sale_state — Sales lifecycle

stateDiagram-v2

draft --> posted

draft --> voided

### O.claim_state — Claims lifecycle

stateDiagram-v2

draft --> submitted

submitted --> approved

approved --> closed

submitted --> denied

denied --> closed

### O.repair_state — Jobs lifecycle

stateDiagram-v2

received --> estimated

estimated --> approved

approved --> working

working --> ready

ready --> delivered

estimated --> declined
