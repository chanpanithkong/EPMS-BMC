---
system: EPMS-BMC Electronics & Phone Shop POS
title: User Guide by Role
subtitle: How each person in the electronics & phone shop uses EPMS-BMC, from System Administrator to Inventory Auditor
header: EPMS User Guide by Role
audience: Covers all 12 staff roles with live application screenshots, everyday workflows, and permission boundaries.
note: Screenshots were captured from the live EPMS-BMC demonstration merchant (EPMS-KH). Menus and buttons adjust automatically to your assigned role.
version: Version 1.0 · January 2027
author: ICT BMC
---

# Part 1 · For everyone

## About this guide

This guide explains how every staff member uses EPMS-BMC in daily store operations. Only pages and actions permitted by your role appear in your sidebar. If you need temporary access to another branch or duty, ask your System Administrator.

## Find your role

| Role Code | Role Name | In one line |
| --- | --- | --- |
| `ADM` | System Administrator | Configures outlets, terminals, users, 3-view RBAC matrix, and system health. |
| `SUP` | Store Supervisor | Approves price overrides, returns, trade-in resale clearance, and shift variances. |
| `CASH` | Cashier | Runs Counter Checkout (POS), split USD/KHR/KHQR tenders, and receipt reprints. |
| `SALES` | Sales Associate | Assists customers, manages reservations/deposits, and prepares baskets. |
| `STOCK` | Stock Controller | Registers serialized IMEI/serial devices, manages balances, and dispatches transfers. |
| `BUY` | Purchasing Officer | Manages approved suppliers, purchase orders, receipts, and trade-in acquisitions. |
| `CAT` | Catalogue Manager | Maintains product models, SKUs, barcodes, compatibility, prices, and promotions. |
| `SERVICE` | Service Coordinator | Checks warranty entitlements, logs supplier RMA cases, and hands over repairs. |
| `TECH` | Repair Technician | Works assigned repair jobs, prepares estimates, and issues/returns spare parts. |
| `FIN` | Finance Officer | Manages FX rates, shift closings, store credits, journals, and financial exports. |
| `AUD` | Inventory Auditor | Conducts blind stocktakes, reviews discrepancies, and inspects immutable audit logs. |

## Signing in

1. Open `http://localhost:8085/login` (or `/km/login` for Khmer, `/zh/login` for Chinese).
2. Enter your individual **Username** and **Password**, then click **Sign In**.
3. If two-factor authentication (TOTP 2FA) is enabled on your account, enter the 6-digit code from your authenticator app.
4. After 5 consecutive failed password attempts, the account locks automatically for 15 minutes (`SEC-10`).

![EPMS-BMC Sign-In screen with language flag switcher](screens/login.jpg)

## The top bar

| Tool | What it does |
| --- | --- |
| Sidebar Toggle (`PanelLeft`) | Collapses or expands the left navigation rail while preserving scroll position. |
| Global Search (`Ctrl+K`) | Opens instant keyboard navigation across all authorized pages and workspaces. |
| Quick Create (`+`) | One-click shortcut to Counter Checkout, Unit History, Coverage Review, Trade-ins, Repairs, or Shifts. |
| Branch Switcher (`PP01`) | Switches active outlet scope across your authorized stores. |
| FX Pill (`$1 = ៛4,100`) | Displays the active USD→KHR exchange rate used at checkout. |
| Flag Switcher (`EN / KM / ZH`) | Switches UI and PDF export language between English, Khmer, and Chinese. |
| Notifications Bell | Shows low-stock, in-transit transfer, and repair alerts with click-through navigation. |
| User Menu | Switches Light/Dark theme, accent color, font size (`sm/md/lg/xl`), fullscreen, My Account, and Sign Out. |

## Rules everyone should know

- **Individual accountability:** Never share logins at a shared counter register. Every scan, override, and cash movement is permanently tied to your account.
- **No self-approval:** Staff who request a price override, inventory adjustment, or discretionary return cannot approve their own request.
- **Masked identifiers by default:** Full 15-digit IMEIs are masked (`***********4569`) in list views. Only authorized roles can trigger an audited reveal.
- **Immutable posted invoices:** Once a sale is posted, amounts cannot be edited. Corrections must go through Returns & Refunds or compensating entries.

# System Administrator (ADM)

**Who:** Full platform owner responsible for outlets, terminals, user accounts, RBAC governance, and backups.

### Pages you can open

Dashboard · Counter Checkout · Reports · Settings · My Account · All 16 operational modules.

### On screen

![Executive Dashboard showing YTD KPIs, Recharts Revenue & Profit Trend, and Tender Mix](screens/admin_dashboard.jpg)

![Settings — 3-view RBAC Matrix (Cross-Role Matrix, Role Editor, Role Directory)](screens/admin_settings_rbac.jpg)

![My Account — Password Security, TOTP 2FA Authenticator, Active Sessions & Login History](screens/account_2fa.jpg)

### Everyday tasks

**Monitor store health and KPIs**

1. Open **Dashboard** and switch between `Today`, `7 Days`, `Month to Date`, and `Year to Date`.
2. Review **Operational Queues** for low stock, active repairs, open warranty claims, and in-transit transfers.

**Manage roles and permissions**

1. Open **Settings → RBAC Matrix**.
2. Use **Cross-Role Matrix** to audit access tiers (`M / A / W / V`), then switch to **Role Editor** to toggle any of the 8 capability flags or apply quick presets (`none`, `view`, `edit`, `full`) and click **Save Changes**.

**Verify daily backups and security**

1. Open **Settings → System & Backup** and verify `POSTGRES`, `MINIO`, and `PG_BACKUP` all report `UP`.
2. Open **My Account** to enable TOTP 2FA and revoke any unrecognized sessions.

> **Your limits:** Full administrative access; all changes are permanently logged to **Settings → Audit Trail**.

# Cashier (CASH)

**Who:** Frontline register operator handling mixed-basket counter sales, split tenders, and customer receipt printing.

### Pages you can open

Dashboard · Counter Checkout · Sales · Sale Lines · Carts · Tenders · Customers · Returns · Shift Review · Reports (sales only).

### On screen

![Counter Checkout POS showing scanned dual-SIM iPhone 16 Pro and MagSafe Case with split tender panel](screens/cashier_pos.jpg)

### Everyday tasks

**Sell a phone and accessories (mixed basket)**

1. Open **Counter Checkout**.
2. Scan the handset IMEI (or click a test scan). Scanning the second IMEI of the same dual-SIM phone highlights the existing line instead of adding a duplicate.
3. Scan accessory barcodes (e.g. MagSafe Case or USB-C Cable) and enter integer quantities.
4. Enter any approved discount (automatically allocated proportionally across lines).
5. Enter cash received (USD or KHR) or click **+ Add Split Tender** for KHQR/Card, then click **Complete Sale**.
6. Click **Print Receipt PDF** to open or reprint the localized receipt without re-issuing stock.

> **Your limits:** Procurement cost and gross margin columns are hidden (`FR-052`). Demo units, customer repair devices, and uncleared trade-ins are automatically blocked at scan time (`SEC-13`).

# Stock Controller (STOCK)

**Who:** Inventory custodian responsible for serialized devices, dual-IMEI registration, custody locations, and inter-store transfers.

### Pages you can open

Dashboard · Unit History · Devices · Identifiers · Condition Checks · Balances · Locations · Movements · Transfers · Counts.

### On screen

![Unit History workspace showing masked dual-SIM IMEI lookup and lifecycle events](screens/stock_unit_history.jpg)

![Devices registry with ownership, condition grade, custody state, and quarantine actions](screens/stock_devices.jpg)

### Everyday tasks

**Trace any physical unit**

1. Open **Devices & Inventory → Unit History**.
2. Scan or type any IMEI, laptop serial, or unit code and click **Lookup**.
3. Click **Reveal IMEI (Audited)** when physical verification of full digits is required.

**Quarantine or transfer stock**

1. Open **Devices & Inventory → Devices** and click `quarantine` on a damaged or disputed unit to immediately block POS sales.
2. Open **Devices & Inventory → Transfers** to dispatch and receive inter-store shipments with per-device custody tracking.

> **Your limits:** Cannot retire a location while any units or accessory quantities remain on hand (`FR-036`).

# Service Coordinator (SERVICE) & Repair Technician (TECH)

**Who:** After-sales specialists managing warranty coverage reviews, distributor RMA claims, repair intake, estimates, spare parts, and customer handover.

### Pages you can open

Coverage Review · Claims · Supplier Cases · Service Collection · Repair Jobs · Estimates · Part Issues · Unit History.

### On screen

![Coverage Review workspace verifying inclusive-start / exclusive-end warranty entitlement and RMA cases](screens/service_warranty.jpg)

![Service Collection workspace managing repair jobs and verified customer handover](screens/service_repair.jpg)

### Everyday tasks

**Verify warranty and open supplier RMA**

1. Open **Customers & After-Sales → Coverage Review**.
2. Scan the customer's IMEI and click **Check Coverage** to verify `[starts_on, ends_before)` eligibility.
3. Track open claims and distributor RMA dispatches in the paired tables below.

**Complete a customer repair handover**

1. Open **Customers & After-Sales → Service Collection**.
2. Confirm repair estimate acceptance and payment settlement, then click **Settle & Handover**.
3. The job locks as `DELIVERED` to prevent duplicate delivery or double charging (`FR-112`).

> **Your limits:** Customer repair handsets remain `CUSTOMER` property and can never be listed as retail POS stock (`BR-DEV-01`).

# Purchasing Officer (BUY) & Store Supervisor (SUP)

**Who:** Purchasing Officer manages approved suppliers, POs, and trade-in acquisitions; Store Supervisor oversees branch approvals and resale clearance.

### Pages you can open

Suppliers · Purchase Orders · Receipts · Trade-in Settlement · Overrides · Returns · Shift Review.

### On screen

![Trade-in Settlement workspace showing pending customer offers and resale clearance gate](screens/buyer_tradein.jpg)

### Everyday tasks

**Acquire a trade-in and clear it for resale**

1. As **Purchasing Officer (`BUY`)**, open **Customers & After-Sales → Trade-in Settlement** and click **Accept & Acquire** on an accepted customer offer.
2. The used phone enters store inventory with its acquisition cost but remains gated as **Pending Data Clearance** (blocked at POS).
3. As **Store Supervisor (`SUP`)**, verify factory reset / data clearance and click **Approve & Release** to make the unit sellable.

> **Your limits:** Requesters cannot self-approve their own trade-in releases, overrides, or inventory adjustments (`SEC-05`).

# Finance Officer (FIN) & Inventory Auditor (AUD)

**Who:** Finance Officer reconciles daily shifts, cash variances, FX rates, and balanced journals; Inventory Auditor oversees blind stocktakes and governance audits.

### Pages you can open

Shift Review · Shifts · Cash Entries · Closings · FX Rates · Journals · Reports (all 18 reports) · Audit Events.

### On screen

![Shift Review workspace for dual-currency drawer reconciliation and variance calculation](screens/finance_shifts.jpg)

![Reports workspace — Double-Entry Journal with live DR/CR Balanced status](screens/finance_reports.jpg)

### Everyday tasks

**Close and reconcile a cash register shift**

1. Open **Finance & Governance → Shift Review**.
2. Enter the physically counted cash for the open USD or KHR drawer and click **Close Drawer**.
3. Expected cash equals Opening Float + signed Cash Entries (KHQR electronic tenders are excluded automatically). Any non-zero variance flags `PENDING_SUPERVISOR`.

**Run operational reports and verify trial balance**

1. Open **Reports** → select any of the 18 SRS reports (`RPT-01` through `RPT-18`) → click **Export Excel** or **Export PDF**.
2. Switch to **Double-Entry Journal** to verify live Debit/Credit equality (`Balanced`).

> **Your limits:** Posted journals and audit events are strictly read-only (`SEC-14`).

# Part 3 · Reference

## Who can open which workspace

| Workspace / Page | ADM | SUP | CASH | SALES | STOCK | BUY | CAT | SERVICE | TECH | FIN | AUD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Executive Dashboard | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Counter Checkout (POS) | ✓ | ✓ | ✓ | ✓ | — | — | — | ✓ | — | ✓ | ✓ |
| Unit History & Devices | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — | ✓ | ✓ | — | ✓ |
| Catalog & Pricing | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — | — | — | — |
| Suppliers & Receiving | ✓ | ✓ | — | — | ✓ | ✓ | — | — | — | — | — |
| Coverage Review & RMA | ✓ | ✓ | — | — | — | — | — | ✓ | ✓ | — | — |
| Trade-in Settlement | ✓ | ✓ | — | — | — | ✓ | — | — | — | ✓ | — |
| Service Collection | ✓ | ✓ | — | — | — | — | — | ✓ | ✓ | — | — |
| Shift Review & Journals | ✓ | ✓ | ✓ | — | — | — | — | — | — | ✓ | ✓ |
| Reports (18 SRS Reports) | ✓ | ✓ | ✓ | — | ✓ | ✓ | ✓ | ✓ | — | ✓ | ✓ |
| Settings & RBAC Matrix | ✓ | ✓ | — | — | — | — | — | — | — | — | — |

## Glossary

| Term | Meaning in EPMS-BMC |
| --- | --- |
| Device vs SKU | A **SKU** is a sellable variant (e.g. iPhone 16 Pro 256GB Desert Titanium); a **Device** is one physical unit with its own IMEI(s), cost, and lifecycle. |
| Dual-IMEI Deduplication | Both SIM-slot IMEIs of one handset resolve to a single `device_id`, preventing double stock counting or double billing at POS. |
| Inclusive-Start / Exclusive-End | A warranty entitlement `[starts_on, ends_before)` is eligible on `starts_on` through the day before `ends_before`, and expired on `ends_before`. |
| Resale Clearance Gate | Used trade-in or returned devices remain quarantined and blocked from POS sale until data-clearance and condition approval are recorded. |
| Idempotency-Key | A unique operation key sent on checkout so network retries safely return the original invoice instead of charging or issuing stock twice. |
