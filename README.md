# EPMS-BMC — Electronics & Phone Shop POS Platform

Enterprise full-stack Retail POS, Serialized Device Inventory (Dual-IMEI & Serial), Warranty & Supplier RMA, Trade-in Settlement, Repair Desk, Stocktake, and Daily Finance platform built from `ICT_BMC_Electronics_and_Phone_Shop_POS_SRS_v1.0.docx`.

## Architecture

- **Backend**: FastAPI + Async SQLAlchemy 2.0 + PostgreSQL 16 (with Row-Level Security `RLS` policies) + Alembic + Redis 7 (`app.worker`) + MinIO S3 evidence storage + `fpdf2` localized A4 PDFs (`en`/`km`/`zh`) + `openpyxl` Excel workbooks.
- **Frontend**: Next.js 15 App Router + TypeScript + Tailwind CSS v4 + Recharts analytics + GMS AppShell (scroll-preserved sidebar, portal `<Select>` & `<Tooltip>`, 3-view RBAC Matrix, HID `<50ms` barcode/IMEI scanner hook, trilingual `EN`/`KM`/`ZH` SVG country flag switcher).
- **Infrastructure**: Docker Compose (`postgres`, `pg_backup` daily compressed `pg_dump` with 14-day retention, `redis`, `minio`, `backend`, `worker`, `frontend`, `nginx` reverse proxy + `nginx.tls.conf` TLS 1.3 + HSTS blueprint).

## Quick Start (Docker Compose)

```bash
docker compose up -d --build
```

### Live Endpoints

- **Application (Nginx)**: http://localhost:8085 (Login: http://localhost:8085/login)
- **Direct Frontend**: http://localhost:3005
- **Backend API & Docs**: http://localhost:8005/api/docs
- **Health Check**: http://localhost:8085/health/ready
- **MinIO Console**: http://localhost:9021

## Seeded Demo Accounts

All seeded accounts share the password **`Password123!`**:

| Role | Username | Typical Scope |
| --- | --- | --- |
| System Administrator (`ADM`) | `admin` | Full platform, outlets, terminals, RBAC matrix, system & backups |
| Store Supervisor (`SUP`) | `supervisor` | Approvals, overrides, returns, shift variance review |
| Cashier (`CASH`) | `cashier` | Counter POS checkout, split tenders, returns intake (procurement cost hidden) |
| Stock Controller (`STOCK`) | `stock` | Serialized devices, IMEI registry, transfers, receiving |
| Service Coordinator (`SERVICE`) | `service` | Warranty coverage review, supplier RMA, repair intake |
| Repair Technician (`TECH`) | `tech` | Assigned repair jobs, estimates, spare part issues/returns |
| Finance Officer (`FIN`) | `finance` | Payments, FX rates, shift closings, double-entry journals |
| Inventory Auditor (`AUD`) | `auditor` | Blind stocktake counts, discrepancies, audit trail |

## Local Verification Commands

```bash
# Backend Alembic migrations & Pytest acceptance suite (inside backend container or local Python)
python -m alembic history
python -m pytest -v

# Frontend TypeScript check
pnpm --dir frontend exec tsc --noEmit
```

## Implemented SRS Controls

- **Dual-IMEI & Serialized Inventory (`BR-DEV-01`, `BR-DEV-02`, `FR-020`)**: 15-digit Luhn IMEI validation preserving leading zeros; duplicate active identifier conflict (`409`); scanning IMEI2 of a handset already in the basket highlights the existing line without double billing.
- **Atomic Counter Checkout (`FR-053`–`FR-070`, `SEC-15`)**: `Idempotency-Key` replay protection, proportional discount allocation, split USD/KHR cash & KHQR settlement, signed cash drawer entries excluding KHQR (`FR-124`), auto-generated warranty entitlements (`[starts_on, ends_before)`), and balanced double-entry journals (`FR-127`).
- **Security & Privacy (`SEC-01`–`SEC-30`)**: PostgreSQL RLS tenant policies, JWT access + refresh rotation with family revocation, TOTP 2FA, separation of duties on approvals (`SEC-05`), role-scoped procurement cost hiding (`FR-052`), masked identifiers with audited reveal (`FR-088`), and binary magic-byte upload validation with 15-minute presigned URLs.
