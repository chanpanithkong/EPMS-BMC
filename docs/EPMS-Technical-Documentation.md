---
system: EPMS-BMC Electronics & Phone Shop POS
title: Technical Documentation
subtitle: Architecture, setup, data model, API, security and operations
header: EPMS Technical Documentation
audience: For developers, system administrators and anyone deploying or maintaining EPMS-BMC.
note: Source of truth for requirements: ICT_BMC_Electronics_and_Phone_Shop_POS_SRS_v1.0.docx.
version: Version 1.0 · January 2027
author: ICT BMC
---

# 1. Overview

EPMS-BMC is a multi-branch Retail Point of Sale (POS), serialized device inventory (dual-IMEI and serial-only), warranty & supplier RMA, trade-in acquisition, repair desk, blind stocktake, and daily finance platform for electronics and phone shops. Every physical handset or laptop is tracked under an immutable internal device identity separate from SKU-level count-only accessories, preserving exact historical cost, warranty entitlement boundaries, custody transitions, and currency-balanced accounting journals.

| Item | Value |
| --- | --- |
| Backend | FastAPI 0.115.6, Python 3.12, Async SQLAlchemy 2.0.36, Pydantic v2, Alembic 1.14 |
| Frontend | Next.js 15.1.6 (App Router, standalone), React 19, TypeScript 5.9, Tailwind CSS v4, Recharts |
| Background work | Standalone Redis-coordinated sweep worker (`app.worker`) + daily `pg_backup` sidecar |
| API size | 100+ scoped JSON endpoints under `/api/v1` covering 64 SRS resources + 7 workflow routers |
| Data model | 71 PostgreSQL tables (64 SRS domain tables + 7 security/governance tables), 1 baseline RLS migration |
| Access control | 12 system roles × 16 modules × 8 capability flags (`view, create, update, delete, approve, cancel, export, manage`) |
| Localization | Trilingual UI (`EN / KM / ZH`) via `/en/*`, `/km/*`, `/zh/*` middleware + localized A4 PDFs |
| Automated tests | Pytest async acceptance suite (`backend/tests/test_srs_acceptance.py`) + TypeScript & locale audits |

## Delivery phases

- **Phase 1 (Core Foundation):** Stores & access control (`M01`), product models/SKUs/barcodes/compatibility (`M02`), serialized devices & dual-IMEI registry (`M03`), and suppliers & receiving (`M04`).
- **Phase 2 (Retail & Daily Finance):** Inventory locations/balances/transfers (`M05`), prices/bundles/promotions/overrides (`M06`), atomic counter checkout (`M07`), split USD/KHR/KHQR payments & store credits (`M08`), customers/reservations/deposits (`M09`), and daily till shifts/closings/journals (`M15`).
- **Phase 3 (After-Sales & Stocktake):** Warranty policies/entitlements/claims/supplier RMA (`M10`), quarantined returns & capped refunds (`M11`), trade-in intake/appraisal/resale gate (`M12`), repair desk & spare parts (`M13`), and blind stocktake counts (`M14`).
- **Phase 4 (Reporting & Production Hardening):** All 18 operational & financial reports (`M16`) with Excel & PDF export, Docker Compose with `pg_backup`, TLS 1.3 + HSTS production overlay, and GitHub Actions CI.

# 2. Architecture

| Component | Responsibility |
| --- | --- |
| Browser App (`frontend`) | Next.js 15 App Router UI with GMS AppShell, HID `<50ms` barcode/IMEI scanner hook, Recharts executive dashboard, 6 specialized workspaces, 64 resource consoles, 3-view RBAC matrix, and trilingual flag switcher. |
| Reverse Proxy (`nginx`) | Terminates client HTTP/HTTPS (`nginx.conf` local `:8085`, `nginx.tls.conf` production TLS 1.3 + HSTS), routing `/api/v1/*` and `/health/*` to `backend` and all UI routes to `frontend`. |
| API Service (`backend`) | FastAPI async modular monolith enforcing RBAC, PostgreSQL RLS tenant context, `row_version` optimistic concurrency, `Idempotency-Key` replay safety, double-entry journal balance, and PDF/Excel generation. |
| Database (`postgres`) | PostgreSQL 16 with Row-Level Security (`RLS`) policies across all 64 tenant-scoped business tables and strict `Numeric(14,2)` / `Numeric(14,4)` monetary precision. |
| Cache & Locks (`redis`) | Redis 7 coordinating distributed lock acquisition for `app.worker` reservation/cart expiry sweeps (with automatic local fallback when Redis is absent). |
| Object Storage (`minio`) | S3-compatible private evidence bucket (`epms-evidence`) storing validated repair photos, warranty documents, and trade-in declarations served via 15-minute AWS SigV4 presigned URLs. |
| Backup Sidecar (`pg_backup`) | Automated daily compressed `pg_dump -Fc | gzip` into shared `pg_backups:/backups` volume with 14-day retention, verified live by `/api/v1/system/health`. |

## Request flow

1. The browser sends an authenticated request with `Authorization: Bearer <jwt>` and `X-Outlet-Id: <outlet_uuid>` to Nginx.
2. Nginx proxies `/api/v1/*` to FastAPI (`backend:8000`).
3. `get_current_principal` validates the JWT signature, verifies the active `UserSession`, loads dynamic `RolePermission` flags, and sets PostgreSQL session context `app.current_merchant_id` / `app.current_outlet_id` for RLS isolation.
4. Route handlers lock inventory/device/credit rows with `SELECT ... FOR UPDATE`, apply business rules, post balanced double-entry `JournalEntry` rows, append an immutable `AuditEvent`, and commit atomically.

## Design rules

- **Server-side pricing and cost authority (`SEC-16`):** Retail prices, proportional discount allocations, taxes, and historical COGS are always calculated server-side.
- **Immutable financial & audit records (`SEC-14`, `FR-058`):** Posted sales, sale lines, device events, stock movements, cash entries, journals, and audit events reject `PATCH`/`DELETE`; corrections use compensating entries.
- **Idempotent checkout (`FR-062`, `SEC-15`):** Replaying an identical `Idempotency-Key` returns the original sale; reusing a key with a modified payload returns `409 ERR_IDEMPOTENCY_CONFLICT`.
- **Field-level privacy (`SEC-03`, `FR-052`, `FR-088`):** Procurement costs are nulled for unauthorized roles (such as `CASH`), and full IMEI/serial strings are masked to the last 4 digits in list views until an authorized staff member triggers an audited reveal.

# 3. Repository layout

```text
EPMS-BMC/
├── backend/
│   ├── alembic/                 # Alembic env + 20270101_0001_srs_baseline.py (RLS)
│   ├── app/
│   │   ├── api/v1/              # auth.py, pos_workflows.py, dashboard_reports_system.py, resources.py
│   │   ├── core/                # config.py, database.py, security.py, rbac.py, deps.py, exceptions.py
│   │   ├── models/              # base.py, core_models.py, retail_models.py, service_finance_models.py
│   │   ├── services/            # domain_service.py, storage_service.py, pdf_service.py, report_service.py, seed.py
│   │   ├── main.py              # FastAPI app, security headers, /health/live, /health/ready
│   │   └── worker.py            # Redis-coordinated background expiry sweep worker
│   ├── tests/                   # test_srs_acceptance.py (Pytest async suite)
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/                 # login, dashboard, pos/dev/war/trd/rep/fin workspaces, ops/[resource], reports, settings, account
│   │   ├── components/          # app-shell.tsx, auth-provider.tsx, ui.tsx, charts.tsx, language-switcher.tsx, skeletons.tsx
│   │   ├── lib/                 # api.ts, i18n.ts, ops-catalog.ts, use-barcode-scanner.ts, locales/{km,zh}.json
│   │   └── middleware.ts        # /en/*, /km/*, /zh/* trilingual prefix rewriter
│   ├── Dockerfile
│   └── package.json
├── nginx/                       # nginx.conf (local) + nginx.tls.conf (TLS 1.3 + HSTS)
├── docs/                        # SRS + extracted markdown + Technical/Setup/User Guide DOCX & PDF + screens/
├── .github/workflows/ci.yml     # GitHub Actions CI (backend pytest + frontend tsc/build)
├── docker-compose.yml           # Full 8-service local/on-prem stack
├── docker-compose.prod.yml      # Production TLS overlay (no public DB/MinIO ports)
├── .env                         # Runtime environment variables (excluded from git)
└── README.md
```

# 4. Technology stack

| Layer | Technology | Notes |
| --- | --- | --- |
| API Framework | FastAPI 0.115.6 + Uvicorn 0.32.1 | Async ASGI with automatic OpenAPI 3.1 docs at `/api/docs` |
| ORM & Migrations | SQLAlchemy 2.0.36 (`asyncpg`) + Alembic 1.14 | Strict `Numeric(14,2)` money, UUID PKs, PostgreSQL RLS |
| Auth & Crypto | `python-jose`, `passlib[bcrypt]`, `pyotp` | JWT access/refresh rotation, bcrypt hashing, TOTP 2FA |
| Reports & PDFs | `fpdf2` 2.8.1 + `openpyxl` 3.1.5 | Localized A4 PDFs with KhmerOS & WQY CJK fonts + native `.xlsx` |
| Frontend | Next.js 15.1.6 + React 19 + TypeScript 5.9 | Standalone Docker output, Tailwind CSS v4, Recharts, Lucide icons |
| Storage & Queue | MinIO (`boto3` 1.35) + Redis 7 | S3 SigV4 15-minute presigned URLs + distributed worker locks |
| Ingress & Backup | Nginx 1.27 Alpine + `postgres:16-alpine` | Reverse proxy, TLS 1.3 blueprint, daily compressed `pg_dump` |

# 5. Configuration

Runtime configuration is loaded from `.env` via `pydantic-settings` (`backend/app/core/config.py`). Never commit `.env` or production keys to version control.

| Variable | Default | Purpose |
| --- | --- | --- |
| `SECRET_KEY` | dev placeholder | HS256 JWT signing & HMAC QR signature key (rotate in production) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Access JWT lifetime in minutes |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `14` | Refresh session token lifetime in days |
| `DATABASE_URL` | `postgresql+asyncpg://...` | Async PostgreSQL connection string |
| `SYNC_DATABASE_URL` | `postgresql://...` | Sync connection string for Alembic migrations |
| `REDIS_URL` | `redis://redis:6379/0` | Redis URL for distributed worker sweep locks |
| `MINIO_ENDPOINT` / `MINIO_BUCKET` | `minio:9000` / `epms-evidence` | Internal S3 endpoint and private evidence bucket |
| `MINIO_PUBLIC_ENDPOINT` | `localhost:9020` | Host-reachable endpoint embedded in 15-min presigned URLs |
| `DEFAULT_TIMEZONE` | `Asia/Phnom_Penh` | Local outlet date & warranty boundary timezone |
| `DEFAULT_FX_USD_KHR` | `4100.00` | Fallback USD→KHR exchange rate when no active `fx_rates` row exists |
| `BACKUP_DIR` | `/backups` | Shared mount inspected by `/api/v1/system/health` for `PG_BACKUP` |

# 6. Installation

## Docker Compose (recommended)

```bash
docker compose up -d --build
```

Production TLS deployment (requires TLS certificate pair under `nginx/certs/fullchain.pem` and `privkey.pem`):

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

## Local development

```bash
# Backend
cd backend && pip install -r requirements.txt
python -m alembic upgrade head
python -m app.services.seed
uvicorn app.main:app --reload --port 8000

# Frontend
cd frontend && pnpm install && pnpm dev
```

> **Upgrades:** Always take an on-demand `pg_dump` before running `python -m alembic upgrade head` on a production database.

# 7. Data model

| Module | Main PostgreSQL Tables |
| --- | --- |
| Platform & Security | `merchants`, `role_permissions`, `user_sessions`, `document_sequences`, `idempotency_records`, `notifications`, `attachments` |
| M01 Stores & Access Control | `outlets`, `terminals`, `users`, `grants` |
| M02 Products & Compatibility | `models`, `skus`, `barcodes`, `compatibility` |
| M03 Devices & Identifiers | `devices`, `identifiers`, `condition_checks`, `device_events` |
| M04 Suppliers & Receiving | `suppliers`, `purchase_orders`, `receipts`, `receipt_lines` |
| M05 Inventory & Transfers | `locations`, `balances`, `movements`, `transfers` |
| M06 Prices & Bundles | `prices`, `bundles`, `promotions`, `overrides` |
| M07 Counter Sales & Invoices | `carts`, `cart_lines`, `sales`, `sale_lines` |
| M08 Payments & Credits | `tenders`, `provider_events`, `fx_rates`, `store_credits` |
| M09 Customers & Reservations | `customers`, `consents`, `reservations`, `deposits` |
| M10 Warranty & Supplier Claims | `policies`, `entitlements`, `claims`, `supplier_cases` |
| M11 Returns & Exchanges | `returns`, `inspections`, `refunds`, `exchanges` |
| M12 Trade-ins & Used Stock | `intakes`, `appraisals`, `trade_offers`, `acquisitions` |
| M13 Repair Desk & Parts | `jobs`, `estimates`, `part_issues`, `job_events` |
| M14 Stocktake & Loss Review | `counts`, `observations`, `discrepancies`, `adjustments` |
| M15 Daily Finance & Accounting | `shifts`, `cash_entries`, `closings`, `journals` |
| M16 Reporting & Governance | `report_runs`, `audit_events`, `imports`, `documents` |

## Conventions & Migrations

- **Keys & Concurrency:** UUID string primary keys (`String(36)`), UTC timestamps (`DateTime(timezone=True)`), and integer `row_version` optimistic concurrency.
- **Sequential Numbering:** `DocumentSequence` locks `(merchant_id, doc_type, year)` via `SELECT ... FOR UPDATE` so concurrent checkouts never collide on `INV-YYYY-XXXX`, `RET-YYYY-XXXX`, or `SHF-YYYY-XXXX`.
- **Migrations:** Baseline revision `20270101_0001` creates all 71 tables and enables PostgreSQL `ROW LEVEL SECURITY` with tenant isolation policies on all 64 business tables.

# 8. API

Base path: `/api/v1`. Interactive OpenAPI documentation: `/api/docs`. Liveness and readiness probes: `/health/live`, `/health/ready`.

| Endpoint Group | Examples | Notes |
| --- | --- | --- |
| Authentication & 2FA | `POST /auth/login`, `/auth/refresh`, `/auth/logout`, `/auth/2fa/setup`, `/auth/sessions` | Account lockout after 5 failed attempts; refresh family revocation |
| Counter POS & Receipts | `GET /pos/scan`, `POST /pos/checkout`, `GET /sales/{id}/receipt.pdf?locale=en\|km\|zh` | Dual-IMEI dedupe, `Idempotency-Key`, split tender, reprint snapshot |
| Device & After-Sales Workflows | `GET /devices/lookup`, `POST /devices/{id}/reveal-identifiers`, `GET /warranty/check`, `POST /returns/process`, `POST /trade-ins/acquire`, `POST /repairs/{id}/handover` | Enforces custody, quarantine, resale clearance, and handover locks |
| Daily Finance & Dashboard | `POST /shifts/open`, `POST /shifts/{id}/close`, `GET /journals/trial-balance`, `GET /dashboard/summary?period=YTD` | Separate USD/KHR drawers, variance check, balanced trial balance |
| 18 SRS Reports | `GET /reports/catalog`, `GET /reports/{code}/run`, `/export.xlsx`, `/export.pdf` | Scoped by role permissions; cost columns masked for unauthorized roles |
| Payment Provider (Bakong KHQR) | `POST /payments/khqr/intent`, `POST /payments/khqr/webhook` | EMVCo QR generation, HMAC-SHA256 signature verification (`SEC-17`), amount/currency check, `event_key` dedupe |
| 64 SRS Resource CRUD + Actions | `GET/POST /api/v1/{resource}`, `PATCH /{resource}/{id}`, `POST /{resource}/{id}/{action}`, `GET /{resource}/{id}/history` | Covers all 64 tables with pagination, search, `row_version`, and audit history |
| Evidence Storage & System | `POST /attachments/upload`, `GET /attachments/{id}/presigned`, `GET /system/health` | Binary magic-byte check + 900s SigV4 presigned URLs |

# 9. Security

| Control | Implementation |
| --- | --- |
| Tenant & Store Isolation (`SEC-01`, `SEC-02`) | PostgreSQL RLS policies + `X-Outlet-Id` scoping on every authenticated request |
| Password & Session Security (`SEC-08`, `SEC-10`) | `bcrypt` password hashing, 5-attempt lockout, refresh token family revocation, instant session revocation on user disable |
| Two-Factor Authentication (`SEC-09`) | RFC 6238 TOTP authenticator setup, verification, and enforcement on login |
| Separation of Duties (`SEC-05`) | Requesters are blocked (`403`) from self-approving overrides, adjustments, or returns |
| Identifier & Cost Masking (`SEC-03`, `NFR-34`) | Full IMEI/serial values masked (`***********4569`) by default; audited reveal logs actor and reason |
| Evidence Upload Integrity (`SEC-24`) | Magic-byte signature check (`.jpg`, `.png`, `.webp`, `.pdf`); spoofed files rejected with `400 ERR_INVALID_FILE_SIGNATURE` |
| HTTP Security Headers (`SEC-26`) | `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy`, plus HSTS in `nginx.tls.conf` |

# 10. Background jobs

| Task | Schedule | Purpose |
| --- | --- | --- |
| `run_sweep_once` (`app.worker`) | Every 60 seconds (Redis lock `epms:worker:sweep_lock`) | Expires abandoned `OPEN` carts, releases expired `Balance` claim holds, and marks expired `Reservation` rows |
| `pg_backup` sidecar | On startup + every 86,400 seconds | Runs `pg_dump -Fc | gzip` into `/backups/prod_<TS>.dump.gz` and prunes archives older than 14 days |

# 11. Integrations

| Service | How it is used |
| --- | --- |
| USB HID Barcode & IMEI Scanners (`INT-01`) | Frontend `useBarcodeScanner` hook captures `<50ms` inter-key bursts ending in Enter, preserving leading zeros |
| KHQR / Hosted Payment Providers (`INT-02`) | Split tender tracks `provider_ref` and `provider_events` separately from physical cash drawer counts |
| Receipt & Warranty Printers (`INT-03`) | Server-side localized A4 PDF receipts (`?locale=en|km|zh`) with authorized copy marker on reprints |
| MinIO Private Evidence Storage (`INT-07`) | Stores SHA-256 checksummed attachments with authenticated 15-minute presigned download URLs |
| Accounting Export (`INT-06`) | Live balanced double-entry journals (`DR == CR`) exportable via `/api/v1/journals/trial-balance` and `RPT-17` |

# 12. Frontend

- **AppShell (`app-shell.tsx`):** Sticky `100vh` collapsible sidebar preserving internal scroll across routes, bottom user/role/outlet identity card, `PanelLeft` toggle beside `Ctrl+K` Global Search, Quick Create `+`, custom `BranchSwitcher` popover, active FX pill, inline SVG country-flag dropdown (`EN / KM / ZH`), `NotificationsDropdown`, and User Menu (Light/Dark, 5 accent swatches, `sm|md|lg|xl` font scale, fullscreen).
- **Zero-Clipping Primitives (`ui.tsx`):** Portal-rendered searchable `<Select>` (`z-[130]`) and fixed-viewport `<Tooltip>` (`z-[140]`) prevent clipping inside `overflow-hidden` cards and tables.
- **Quality Checks:** `pnpm --dir frontend exec tsc --noEmit` exits `0`; `audit_locales.mjs` confirms `0` missing keys and `0` unwrapped strings across both `km.json` and `zh.json`.

# 13. Testing

```bash
docker compose exec -T backend python -m pytest -v
```

`backend/tests/test_srs_acceptance.py` (5 acceptance test suites, all passing) runs against an isolated async SQLite in-memory database and verifies proportional discount allocation, moving-average accessory cost, inclusive/exclusive warranty boundaries, leading-zero Luhn IMEI validation, 2FA setup/enable/disable, Cashier cost hiding, dual-IMEI deduplication, demo/customer device sale blocking, `Idempotency-Key` replay & conflict, split tender change calculation, localized receipt PDF generation, capped component refunds, attachment magic-byte validation, all 18 reports, Excel/PDF exports, balanced Trial Balance, and Bakong KHQR intent/webhook HMAC & amount-mismatch protection.

# 14. Operations

## Monitoring and logs

- Poll `GET /health/ready` from uptime monitors; inspect `/api/v1/system/health` (or **Settings → System & Backup**) to verify PostgreSQL row counts, document sequences, MinIO connectivity, and `PG_BACKUP` archive freshness.
- Inspect container logs with `docker compose logs -f backend worker nginx`.

> **Note:** Production TLS certificates, off-site encrypted backup replication, and SIEM log forwarding are operational recommendations to configure at deployment time.

# 15. Known limitations

- **Tax & Legal Defaults:** Seeded outlets default to `0%` tax (`LOC-05`) and `USD 1 = KHR 4,100` as demonstration fixtures; confirm actual VAT/tax rules with the merchant before go-live.
- **Payment Gateway Adapter:** KHQR/Card tenders record external `provider_ref` and `provider_events` for reconciliation; live merchant API credentials must be wired when connecting a specific Cambodian acquiring bank.
- **Thermal ESC/POS Direct Spooling:** Receipts generate standardized A4/80mm-ready PDFs for browser printing; unattended silent ESC/POS spooling requires a local print agent profile.
