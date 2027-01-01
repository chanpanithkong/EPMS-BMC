---
system: EPMS-BMC Electronics & Phone Shop POS
title: Setup and Demo Guide
subtitle: Setting up a new client from an empty system, and a full demo day for every role
header: EPMS Setup and Demo Guide
audience: For implementation engineers, store managers, and sales engineers deploying or demonstrating EPMS-BMC.
note: Follow the phases in order. Every step names the role permitted to perform it. Tax rates, FX rates, and prices shown are sample figures to confirm with the merchant.
version: Version 1.0 · January 2027
author: ICT BMC
---

# 1. How to use this guide

This guide is split into three parts: **what to collect** from the electronics shop before installation, **step-by-step setup phases** in foreign-key dependency order, and a **full demo day script** walking through a realistic business day across every role.

## Order of the phases

| Phase | What you configure | Role | Needs first |
| --- | --- | --- | --- |
| Phase 0 | Docker stack, Alembic migration & initial seed | IT / System Admin | Server with Docker Compose |
| Phase 1 | Outlets, terminals, staff accounts & RBAC matrix | System Administrator (`ADM`) | Phase 0 |
| Phase 2 | Inventory locations & approved suppliers | Stock Controller (`STOCK`) / Buyer (`BUY`) | Outlets |
| Phase 3 | Product models, SKUs, barcodes & compatibility | Catalogue Manager (`CAT`) | Merchant |
| Phase 4 | Prices, bundles, promotions & FX rates | Catalogue Manager (`CAT`) / Finance (`FIN`) | SKUs & Outlets |
| Phase 5 | Opening serialized devices (IMEIs) & accessory stock | Stock Controller (`STOCK`) / Buyer (`BUY`) | SKUs, Locations, Suppliers |
| Phase 6 | Warranty policies & customer directory | Service Coordinator (`SERVICE`) / Sales (`SALES`) | SKUs |
| Phase 7 | Opening cash register shifts | Cashier (`CASH`) / Finance (`FIN`) | Terminals |

> **Demo or real client?** Running `python -m app.services.seed` populates a complete demonstration merchant (**EPMS-BMC Electronics & Phone Shop**) with 3 outlets (`PP01`, `SR01`, `BB01`), 11 staff accounts, serialized dual-SIM handsets, MacBooks, accessories, and 12 months of sample sales. Never run demo transactions on a live production database.

# 2. Before you start: what to collect from the client

| Information | Details to confirm with merchant |
| --- | --- |
| Legal entity & branches | Merchant legal name (English & Khmer), branch codes (`PP01`, `SR01`, `BB01`), addresses, phones, timezone (`Asia/Phnom_Penh`), VAT/tax rate |
| Registers & printers | Register IDs per branch (`PP01-POS-01`), thermal 80mm receipt printer profiles, dual USD/KHR drawer configuration |
| Staff roster & roles | Full names, emails, assigned branches, and role codes (`ADM, SUP, CASH, SALES, STOCK, BUY, CAT, SERVICE, TECH, FIN, AUD`) |
| Product catalogue | Brands, models (EN & KM), storage/color/region variants, and tracking mode (`IMEI`, `SERIAL`, or `QUANTITY`) |
| Opening stock & IMEIs | Opening serial/IMEI list with acquisition costs (preserving leading zeros), plus accessory quantities and moving-average costs |
| Pricing & FX policy | Retail prices per outlet/currency, starter bundles, active promotions, and daily USD→KHR conversion rate |
| Warranty & service terms | Manufacturer vs store warranty durations (e.g. 12 months), distributor RMA contacts, and repair labor rates |

# 3. Phase 0: install and first setup (IT)

1. Copy `.env` and set strong production values for `SECRET_KEY`, `ENCRYPTION_KEY`, `POSTGRES_PASSWORD`, and `MINIO_SECRET_KEY`.
2. Start the full 8-container stack:

```bash
docker compose up -d --build
```

3. Confirm migrations and automatic seed succeeded:

```bash
docker compose ps
docker compose exec -T backend python -m alembic history
```

## What the system contains after first setup

| Reference Data | Contents seeded by `app.services.seed` |
| --- | --- |
| Merchant & Outlets | `EPMS-KH` with `PP01` (Phnom Penh Flagship), `SR01` (Siem Reap Central), `BB01` (Battambang Square) |
| Terminals & Locations | 3 paired registers (`PP01-POS-01`, `PP01-POS-02`, `SR01-POS-01`) and 6 custody locations (`DISPLAY`, `BACKROOM`, `DEMO`, `RETURNS`, `WORKSHOP`) |
| RBAC Matrix | All 12 SRS roles × 16 modules seeded into `role_permissions` |
| Demo Staff | 11 staff accounts (`admin`, `supervisor`, `cashier`, `sales`, `stock`, `buyer`, `catalog`, `service`, `tech`, `finance`, `auditor`) |
| Sample Inventory | 8 active devices (including dual-SIM iPhone 16 Pro with leading-zero IMEIs, serial-only MacBook Air M4, demo phone, and customer repair phone) + 4 accessory/part balances |
| Historical Data | 24 posted invoices spanning 12 months, balanced double-entry journals, active warranty claims, supplier RMA case, repair job, trade-in offer, and in-transit transfer |

> **Check:** Open `http://localhost:8085/health/ready` and verify HTTP `200` with `{"status": "ready", "database": "connected"}`.

# 4. Phase 1: users, outlets and RBAC (System Administrator)

## Organization & approval hierarchy

![EPMS-BMC Role and Approval Hierarchy](screens/org_chart.png)

- **Governance & Administration:** System Administrator (`ADM`) manages outlets, terminals, users, and the 3-view RBAC Matrix; Inventory Auditor (`AUD`) independently verifies blind stocktakes and audit trails.
- **Branch Supervision & Finance:** Store Supervisor (`SUP`) approves price overrides, returns, and shift variances; Finance Officer (`FIN`) reconciles FX rates, tenders, closings, and double-entry journals.
- **Frontline & Supply Chain:** Cashier (`CASH`) and Sales Associate (`SALES`) run counter sales and reservations; Stock Controller (`STOCK`) and Purchasing Officer (`BUY`) manage suppliers, receiving, serialized devices, transfers, and trade-ins; Catalogue Manager (`CAT`) maintains models, SKUs, and pricing.
- **After-Sales Desk:** Service Coordinator (`SERVICE`) manages warranty entitlements, supplier RMA cases, and repair intake; Repair Technician (`TECH`) executes assigned repairs and spare part issues.

## Sample accounts for a demonstration

| Username | Full Name | Role | Default Branch |
| --- | --- | --- | --- |
| `admin` | Sokha Mean (Admin) | `ADM` | `PP01` |
| `supervisor` | Dara Vann (Supervisor) | `SUP` | `PP01` |
| `cashier` | Sreymom Keo (Cashier) | `CASH` | `PP01` |
| `sales` | Vicheka Chann (Sales) | `SALES` | `PP01` |
| `stock` | Bora Heng (Stock) | `STOCK` | `PP01` |
| `buyer` | Rithy Nhem (Buyer) | `BUY` | `PP01` |
| `catalog` | Nary Lim (Catalogue) | `CAT` | `PP01` |
| `service` | Piseth Mao (Service) | `SERVICE` | `PP01` |
| `tech` | Kosal Chea (Technician) | `TECH` | `PP01` |
| `finance` | Malis Tep (Finance) | `FIN` | `PP01` |
| `auditor` | Sovann Prak (Auditor) | `AUD` | `SR01` |

> **Security:** Every staff member must sign in under an individual account (`SEC-08`) and enable TOTP 2FA under **My Account** before performing privileged role administration (`SEC-09`).

# 5. Master data configuration phases (Phases 2–7)

| # | Sign in as | Where | What to do / enter | You should see |
| --- | --- | --- | --- | --- |
| 1 | `admin` | Settings → Profile & Currency | Confirm bilingual store name, phone, timezone (`Asia/Phnom_Penh`), and tax rate (`0.00` or `0.10`) → Save Changes | Confirmation banner and audit log entry |
| 2 | `admin` | Settings → RBAC Matrix | Review Cross-Role Matrix; adjust any role flags in Role Editor if required | Color-coded `M / A / W / V` access grid |
| 3 | `catalog` | Catalog & Pricing → Models & SKUs | Create models (EN/KM) and SKUs with `IMEI`, `SERIAL`, or `QUANTITY` tracking mode | Active SKUs with distinct storage/color variants |
| 4 | `buyer` | Supply Chain → Suppliers & Purchase Orders | Approve distributors (e.g. `SUP-FALCON`) and create/approve purchase orders | Only approved suppliers can receive POs |
| 5 | `stock` | Devices & Inventory → Devices & Identifiers | Register serialized devices and bind 15-digit IMEIs (preserving leading zeros) | Duplicate active IMEI blocked with `409` conflict |
| 6 | `finance` | Finance & Governance → FX Rates | Publish active `USD → KHR` rate (e.g. `4100.00`) | Top bar updates to `$1 = ៛4,100` |
| 7 | `cashier` | Finance & Governance → Shift Review | Verify open USD shift (`SHF-2027-0002`, opening float `USD 200.00`) | One active USD shift per register |

# 6. Final check before go-live (System Administrator)

| Check | Where |
| --- | --- |
| All 8 containers healthy & running | `docker compose ps` |
| Daily PostgreSQL backup archive present | Settings → System & Backup (`PG_BACKUP: UP`) |
| MinIO evidence storage connected | Settings → System & Backup (`MINIO: UP`) |
| Trial balance strictly equal (`DR == CR`) | Reports → Double-Entry Journal (`Balanced` badge) |
| Cashier cannot view supplier cost | Sign in as `cashier` → Devices & Inventory → Devices (Cost column shows `—`) |
| Trilingual UI verified | Switch UK / Cambodia / China flag dropdown in top bar |

# 7. Demo day: one business day with every role

## Morning: opening, receiving & counter checkout

| # | Sign in as | Where | What to do / enter | You should see |
| --- | --- | --- | --- | --- |
| 1 | `admin` | Executive Dashboard | Switch period filter `TODAY → 7D → MTD → YTD` and toggle Khmer (`KM`) then English (`EN`) | Live KPI cards (`$28,912.00` YTD), Recharts area & donut charts |
| 2 | `stock` | Devices & Inventory → Unit History | Lookup IMEI `013948001234569` → observe masked `***********4569` → click **Reveal IMEI (Audited)** | Full dual-SIM IMEIs shown; `IDENTIFIER_UNMASKED` audit event logged |
| 3 | `cashier` | Retail Operations → Counter Checkout | Click **iPhone 16 Pro (IMEI1)** (`$1,099.00`), then click **Same Phone (IMEI2)** | Dual-IMEI deduplication banner highlights existing line without double billing |
| 4 | `cashier` | Counter Checkout | Click **Demo Phone (Blocked)** | Red error banner blocks sale (`SEC-13`) |
| 5 | `cashier` | Counter Checkout | Click **MagSafe Case** (`$39.00`), enter discount `38`, split tender `KHQR USD 800` + `CASH USD 350` → **Complete Sale** | Total `USD 1,100.00`, Cash Change `USD 50.00`, Receipt PDF button appears |
| 6 | `cashier` | Counter Checkout | Click **Print Receipt PDF** | Localized A4 PDF receipt opens with masked serial and split tender breakdown |

## Afternoon: after-sales, trade-ins & repairs

| # | Sign in as | Where | What to do / enter | You should see |
| --- | --- | --- | --- | --- |
| 7 | `service` | Customers & After-Sales → Coverage Review | Enter IMEI `359900001000001` → **Check Coverage** | Inclusive-start / exclusive-end warranty entitlement status + active claims & RMA cases |
| 8 | `buyer` | Customers & After-Sales → Trade-in Settlement | Click **Accept & Acquire** on the pending `USD 640.00` offer | Device enters store custody as **Pending Data Clearance** (blocked from POS) |
| 9 | `supervisor` | Trade-in Settlement | Click **Approve & Release** on the acquired unit | Status changes to **Resale Cleared** and device becomes eligible at POS |
| 10 | `service` | Customers & After-Sales → Service Collection | Click **Settle & Handover** on repair job `REP-2027-0001` | Job marked `DELIVERED` and locked against duplicate delivery (`FR-112`) |

## Evening: shift close, reports & audit

| # | Sign in as | Where | What to do / enter | You should see |
| --- | --- | --- | --- | --- |
| 11 | `finance` | Finance & Governance → Shift Review | Enter counted cash for open shift `SHF-2027-0002` → **Close Drawer** | Expected vs counted cash variance computed (KHQR excluded from physical cash) |
| 12 | `finance` | Reports → Report Explorer | Run `RPT-01 Net Sales by Store` → click **Export Excel** and **Export PDF** | `.xlsx` workbook and A4 PDF download immediately |
| 13 | `auditor` | Reports → Double-Entry Journal & Settings → Audit Trail | Verify `Balanced` (`DR == CR`) badge and inspect all logged demo events | Complete immutable audit trail of checkout, reveal, trade-in, and shift close |

# 8. Role coverage & resetting the demo

| Role | Setup Participation | Demo Day Steps |
| --- | --- | --- |
| `ADM` | Phases 0–1 (Profile, Outlets, Users, RBAC) | Step 1 (Executive Dashboard & i18n) |
| `CAT` | Phase 3–4 (Models, SKUs, Prices) | Catalog inspection |
| `BUY` | Phase 2 (Suppliers & POs) | Step 8 (Trade-in Acquisition) |
| `STOCK` | Phase 2 & 5 (Locations, Devices, IMEIs) | Step 2 (Unit History & Audited Reveal) |
| `CASH` | Phase 7 (Shift Open) | Steps 3–6 (Dual-IMEI POS Checkout & Receipt PDF) |
| `SALES` | Phase 6 (Customers & Reservations) | Customer & reservation lookups |
| `SERVICE` | Phase 6 (Warranty Policies) | Steps 7 & 10 (Warranty Review & Repair Handover) |
| `TECH` | Workshop spare part issues | Repair job diagnostics & parts |
| `SUP` | Approval limits & overrides | Step 9 (Trade-in Resale Clearance Approval) |
| `FIN` | Phase 4 (FX Rates) | Steps 11–12 (Shift Close & Excel/PDF Reports) |
| `AUD` | Blind stocktake setup | Step 13 (Double-Entry Balance & Audit Trail) |

## Running the demo again

To reset the demo environment cleanly, recreate the PostgreSQL volume and restart the stack (the backend entrypoint automatically re-runs Alembic migrations and `app.services.seed`):

```bash
docker compose down -v && docker compose up -d
```
