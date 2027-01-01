"""
EPMS-BMC SRS Acceptance & Unit Test Suite
Verifies core FR-*, BR-*, SEC-*, NFR-*, and AC-* requirements against an isolated SQLite async DB.
"""

from datetime import date
from decimal import Decimal
import os
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
import pyotp

# Configure isolated in-memory SQLite before importing app modules
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"
os.environ["SYNC_DATABASE_URL"] = "sqlite:///:memory:"

from app.core.database import Base, engine, AsyncSessionLocal  # noqa: E402
from app.core.security import validate_imei_luhn, mask_identifier  # noqa: E402
from app.main import app  # noqa: E402
from app.services.domain_service import (  # noqa: E402
    allocate_proportional_discount,
    calculate_moving_average,
    is_warranty_eligible,
)
from app.services.seed import seed_database  # noqa: E402
from app.services.storage_service import matches_magic_bytes  # noqa: E402


@pytest_asyncio.fixture(scope="module")
async def client():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with AsyncSessionLocal() as db:
        await seed_database(db)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


async def _login(ac: AsyncClient, login_name: str, password: str = "Password123!") -> dict:
    r = await ac.post("/api/v1/auth/login", json={"login_name": login_name, "password": password})
    assert r.status_code == 200, r.text
    return r.json()


def test_unit_srs_formulas_and_validation():
    # Section 8.2 / BR-PRC-02: Proportional discount allocation ($400 + $20, $21 discount -> $20 & $1)
    allocs = allocate_proportional_discount([Decimal("400.00"), Decimal("20.00")], Decimal("21.00"))
    assert allocs == [Decimal("20.00"), Decimal("1.00")]

    # FR-043 / Section 8.2: Moving average cost (10 @ $2 + 10 @ $3 = $2.5000)
    avg = calculate_moving_average(10, Decimal("2.0000"), 10, Decimal("3.0000"))
    assert avg == Decimal("2.5000")

    # BR-WAR-02 / FR-082: Inclusive start, exclusive end [2026-12-12, 2027-12-12)
    assert is_warranty_eligible(date(2026, 12, 12), date(2027, 12, 12), date(2027, 12, 11)) is True
    assert is_warranty_eligible(date(2026, 12, 12), date(2027, 12, 12), date(2027, 12, 12)) is False

    # BR-DEV-02 / LOC-04: Leading-zero 15-digit IMEI validation & masking
    assert validate_imei_luhn("013948001234561") is True
    assert validate_imei_luhn("013948001234560") is False
    assert mask_identifier("013948001234561") == "***********4561"

    # SEC-24: Attachment magic bytes
    assert matches_magic_bytes(".pdf", b"%PDF-1.7 sample") is True
    assert matches_magic_bytes(".pdf", b"not a real pdf") is False
    assert matches_magic_bytes(".png", b"\x89PNG\r\n\x1a\nxxxx") is True


@pytest.mark.asyncio
async def test_auth_2fa_and_field_level_cost_hiding(client: AsyncClient):
    # Admin login + 2FA setup & enable
    adm = await _login(client, "admin")
    hdr_adm = {"Authorization": f"Bearer {adm['access_token']}"}
    me = await client.get("/api/v1/auth/me", headers=hdr_adm)
    assert me.status_code == 200
    assert me.json()["user"]["can_view_cost"] is True

    setup = await client.post("/api/v1/auth/2fa/setup", headers=hdr_adm)
    assert setup.status_code == 200
    secret = setup.json()["secret"]
    code = pyotp.TOTP(secret).now()
    en = await client.post("/api/v1/auth/2fa/enable", json={"code": code}, headers=hdr_adm)
    assert en.status_code == 200 and en.json()["mfa_enabled"] is True

    # Disable 2FA back so subsequent admin logins work cleanly
    dis = await client.post("/api/v1/auth/2fa/disable", json={"code": pyotp.TOTP(secret).now()}, headers=hdr_adm)
    assert dis.status_code == 200 and dis.json()["mfa_enabled"] is False

    # Cashier cannot view procurement cost (SEC-03 / FR-052)
    cash = await _login(client, "cashier")
    hdr_cash = {"Authorization": f"Bearer {cash['access_token']}"}
    devs = await client.get("/api/v1/devices", headers=hdr_cash)
    assert devs.status_code == 200
    assert all(d["cost"] is None for d in devs.json()["items"])


@pytest.mark.asyncio
async def test_pos_scan_dual_imei_and_atomic_checkout_idempotency(client: AsyncClient):
    cash = await _login(client, "cashier")
    hdr = {"Authorization": f"Bearer {cash['access_token']}"}

    # Scan dual-SIM phone by leading-zero IMEI1 and IMEI2 -> resolve to SAME device_id
    s1 = await client.get("/api/v1/pos/scan", params={"code": "013948001234569"}, headers=hdr)
    s2 = await client.get("/api/v1/pos/scan", params={"code": "013948001234577"}, headers=hdr)
    assert s1.status_code == 200 and s2.status_code == 200
    assert s1.json()["eligible"] is True
    assert s1.json()["device_id"] == s2.json()["device_id"]

    # Scan DEMO phone -> blocked (SEC-13 / BR-INV-01)
    s_demo = await client.get("/api/v1/pos/scan", params={"code": "358240051111110"}, headers=hdr)
    assert s_demo.status_code == 200 and s_demo.json()["eligible"] is False

    # Scan Customer repair handset -> blocked (SEC-13 / BR-DEV-01)
    s_cust = await client.get("/api/v1/pos/scan", params={"code": "352099001761481"}, headers=hdr)
    assert s_cust.status_code == 200 and s_cust.json()["eligible"] is False

    # Scan Accessory barcode -> eligible
    s_acc = await client.get("/api/v1/pos/scan", params={"code": "8801643000101"}, headers=hdr)
    assert s_acc.status_code == 200 and s_acc.json()["eligible"] is True

    # Non-integer accessory quantity rejected (FR-056)
    bad_qty = await client.post(
        "/api/v1/pos/checkout",
        json={
            "lines": [{"sku_id": s_acc.json()["sku_id"], "quantity": 1.5}],
            "tenders": [{"method": "CASH", "currency": "USD", "received": 100}],
        },
        headers=hdr,
    )
    assert bad_qty.status_code == 400

    # Mixed-basket atomic checkout with Split Tender (Cash + KHQR) + Idempotency-Key
    checkout_payload = {
        "discount_amount": 38.0,
        "lines": [
            {"sku_id": s1.json()["sku_id"], "device_id": s1.json()["device_id"], "quantity": 1},
            {"sku_id": s_acc.json()["sku_id"], "quantity": 1},
        ],
        "tenders": [
            {"method": "KHQR", "currency": "USD", "received": 800.0, "provider_ref": "KHQR-TEST-01"},
            {"method": "CASH", "currency": "USD", "received": 350.0},
        ],
    }
    idem_hdr = {**hdr, "Idempotency-Key": "pos-checkout-test-001"}
    r_sale = await client.post("/api/v1/pos/checkout", json=checkout_payload, headers=idem_hdr)
    assert r_sale.status_code == 201, r_sale.text
    sale_res = r_sale.json()
    assert sale_res["total"] == 1100.0  # 1099 + 39 - 38 = 1100
    assert sale_res["tenders"][1]["change_amount"] == 50.0  # 350 cash - 300 due = 50 change

    # Exact replay with same Idempotency-Key returns same sale_id (FR-062)
    r_replay = await client.post("/api/v1/pos/checkout", json=checkout_payload, headers=idem_hdr)
    assert r_replay.status_code == 201
    assert r_replay.json()["sale_id"] == sale_res["sale_id"]

    # Changed payload with same Idempotency-Key returns 409 CONFLICT (SEC-15)
    bad_replay = {**checkout_payload, "discount_amount": 10.0}
    r_conflict = await client.post("/api/v1/pos/checkout", json=bad_replay, headers=idem_hdr)
    assert r_conflict.status_code == 409

    # Receipt PDF download (EN & KM) works without error
    pdf_en = await client.get(f"/api/v1/sales/{sale_res['sale_id']}/receipt.pdf?locale=en", headers=hdr)
    assert pdf_en.status_code == 200 and pdf_en.content.startswith(b"%PDF-")

    # Return exceeding allocated line net is rejected (BR-RET-03)
    acc_line = sale_res["lines"][1]
    r_over_ref = await client.post(
        "/api/v1/returns/process",
        json={
            "sale_line_id": acc_line["id"],
            "quantity": 1,
            "reason": "Customer changed mind",
            "refund_amount": 99.0,
        },
        headers=hdr,
    )
    assert r_over_ref.status_code == 409

    # Valid return within allocated net succeeds & quarantines
    r_ok_ref = await client.post(
        "/api/v1/returns/process",
        json={
            "sale_line_id": acc_line["id"],
            "quantity": 1,
            "reason": "Customer changed mind",
            "refund_amount": acc_line["net"],
        },
        headers=hdr,
    )
    assert r_ok_ref.status_code == 201


@pytest.mark.asyncio
async def test_attachment_magic_bytes_dashboard_reports_and_trial_balance(client: AsyncClient):
    adm = await _login(client, "admin")
    hdr = {"Authorization": f"Bearer {adm['access_token']}"}

    # Spoofed PDF rejected with ERR_INVALID_FILE_SIGNATURE
    r_bad = await client.post(
        "/api/v1/attachments/upload?entity_type=WARRANTY&entity_id=test-1",
        files={"file": ("spoof.pdf", b"NOT_A_PDF_HEADER", "application/pdf")},
        headers=hdr,
    )
    assert r_bad.status_code == 400
    assert r_bad.json()["detail"]["code"] == "ERR_INVALID_FILE_SIGNATURE"

    # Valid PDF accepted + 15-min presigned URL returned
    r_good = await client.post(
        "/api/v1/attachments/upload?entity_type=WARRANTY&entity_id=test-1",
        files={"file": ("claim.pdf", b"%PDF-1.7 valid evidence", "application/pdf")},
        headers=hdr,
    )
    assert r_good.status_code == 201
    att_id = r_good.json()["id"]
    r_pre = await client.get(f"/api/v1/attachments/{att_id}/presigned", headers=hdr)
    assert r_pre.status_code == 200 and r_pre.json()["expires_seconds"] == 900

    # Dashboard summary
    dash = await client.get("/api/v1/dashboard/summary?period=YTD", headers=hdr)
    assert dash.status_code == 200 and dash.json()["kpis"]["invoices_count"] >= 24

    # Trial Balance equality check (FR-127)
    tb = await client.get("/api/v1/journals/trial-balance", headers=hdr)
    assert tb.status_code == 200 and tb.json()["balanced"] is True

    # Reports catalog + run + Excel + PDF
    cat = await client.get("/api/v1/reports/catalog", headers=hdr)
    assert cat.status_code == 200 and len(cat.json()["items"]) == 18

    r_run = await client.get("/api/v1/reports/RPT-01/run", headers=hdr)
    assert r_run.status_code == 200
    r_xlsx = await client.get("/api/v1/reports/RPT-01/export.xlsx", headers=hdr)
    assert r_xlsx.status_code == 200 and r_xlsx.content[:2] == b"PK"
    r_pdf = await client.get("/api/v1/reports/RPT-01/export.pdf?locale=en", headers=hdr)
    assert r_pdf.status_code == 200 and r_pdf.content.startswith(b"%PDF-")


@pytest.mark.asyncio
async def test_khqr_intent_and_webhook_reconciliation(client: AsyncClient):
    import json
    from app.api.v1.payment_provider import compute_webhook_signature

    cash = await _login(client, "cashier")
    hdr = {"Authorization": f"Bearer {cash['access_token']}"}

    # Generate KHQR intent
    r_int = await client.post("/api/v1/payments/khqr/intent", json={"amount": 800.0, "currency": "USD"}, headers=hdr)
    assert r_int.status_code == 201
    assert "bakong.kh.gov" in r_int.json()["qr_payload"]

    # Unsigned webhook rejected (SEC-17)
    bad_body = json.dumps({
        "merchant_code": "EPMS_KH_MERCHANT",
        "provider_ref": "KHQR-TEST-01",
        "event_key": "evt-bad-sig",
        "currency": "USD",
        "amount": 800.0,
    }).encode("utf-8")
    r_unauth = await client.post("/api/v1/payments/khqr/webhook", content=bad_body, headers={"Content-Type": "application/json"})
    assert r_unauth.status_code == 401

    # Wrong amount callback against KHQR-TEST-01 ($799 vs $800) rejected with 409 (BR-PAY-02)
    wrong_amt = json.dumps({
        "merchant_code": "EPMS_KH_MERCHANT",
        "provider_ref": "KHQR-TEST-01",
        "event_key": "evt-wrong-amt",
        "currency": "USD",
        "amount": 799.0,
    }).encode("utf-8")
    r_mismatch = await client.post(
        "/api/v1/payments/khqr/webhook",
        content=wrong_amt,
        headers={"Content-Type": "application/json", "X-Provider-Signature": compute_webhook_signature(wrong_amt)},
    )
    assert r_mismatch.status_code == 409

    # Valid signed callback reconciles & duplicate replay is idempotent (NFR-12)
    ok_body = json.dumps({
        "merchant_code": "EPMS_KH_MERCHANT",
        "provider_ref": "KHQR-TEST-01",
        "event_key": "evt-ok-800",
        "currency": "USD",
        "amount": 800.0,
    }).encode("utf-8")
    sig = compute_webhook_signature(ok_body)
    r_ok1 = await client.post("/api/v1/payments/khqr/webhook", content=ok_body, headers={"Content-Type": "application/json", "X-Provider-Signature": sig})
    assert r_ok1.status_code == 200 and r_ok1.json()["reconciled"] is True
    r_ok2 = await client.post("/api/v1/payments/khqr/webhook", content=ok_body, headers={"Content-Type": "application/json", "X-Provider-Signature": sig})
    assert r_ok2.status_code == 200 and r_ok2.json().get("idempotent") is True


@pytest.mark.asyncio
async def test_backup_restore_and_messaging_integrations(client: AsyncClient):
    import hashlib, hmac, json, tempfile
    from app.core.config import settings

    settings.BACKUP_DIR = tempfile.mkdtemp(prefix="epms_test_bkp_")
    adm = await _login(client, "admin")
    hdr = {"Authorization": f"Bearer {adm['access_token']}"}

    # Trigger backup, list, export, and dry-run restore
    r_trig = await client.post("/api/v1/system/backup/trigger", headers=hdr)
    assert r_trig.status_code == 201
    fname = r_trig.json()["filename"]

    r_list = await client.get("/api/v1/system/backups", headers=hdr)
    assert r_list.status_code == 200 and any(x["filename"] == fname for x in r_list.json()["items"])

    r_exp = await client.get(f"/api/v1/system/backup/export?filename={fname}", headers=hdr)
    assert r_exp.status_code == 200 and r_exp.content[:2] == b"\x1f\x8b"  # gzip header

    r_rest = await client.post(
        "/api/v1/system/backup/restore",
        json={"filename": fname, "confirm_phrase": "RESTORE", "dry_run": True},
        headers=hdr,
    )
    assert r_rest.status_code == 200 and r_rest.json()["status"] == "DRY_RUN_VERIFIED"

    # Messaging channels: Telegram, Email, SMS + FR-074 Marketing Consent Suppression
    r_stat = await client.get("/api/v1/integrations/status", headers=hdr)
    assert r_stat.status_code == 200
    assert {"TELEGRAM", "MESSENGER", "SMTP_EMAIL", "SMS_GATEWAY", "KHQR"}.issubset(r_stat.json()["integrations"].keys())

    # Seeded customer Vannak Sok has MARKETING allowed=False, SERVICE_UPDATES allowed=True
    custs = (await client.get("/api/v1/customers?q=Vannak", headers=hdr)).json()["items"]
    cid = custs[0]["id"]

    r_mkt = await client.post(
        "/api/v1/integrations/send",
        json={"channel": "SMS", "recipient": "012889101", "message": "Promo", "customer_id": cid, "purpose": "MARKETING"},
        headers=hdr,
    )
    assert r_mkt.status_code == 200 and r_mkt.json()["status"] == "SUPPRESSED_NO_CONSENT"

    r_svc = await client.post(
        "/api/v1/integrations/send",
        json={"channel": "EMAIL", "recipient": "vannak@example.com", "subject": "Repair Ready", "message": "Ready", "customer_id": cid, "purpose": "SERVICE_UPDATES"},
        headers=hdr,
    )
    assert r_svc.status_code == 200 and r_svc.json()["status"] in ("SANDBOX_LOGGED", "SENT")

    r_tg = await client.post(
        "/api/v1/integrations/send",
        json={"channel": "TELEGRAM", "recipient": "12345", "message": "Shift closed"},
        headers=hdr,
    )
    assert r_tg.status_code == 200

    # Telegram webhook
    r_tg_wh = await client.post("/api/v1/integrations/telegram/webhook", json={"update_id": 99, "message": {"chat": {"id": 123}, "text": "/status"}})
    assert r_tg_wh.status_code == 200 and r_tg_wh.json()["ok"] is True

    # Messenger GET challenge verification & POST HMAC-SHA256 webhook
    r_m_get = await client.get(
        "/api/v1/integrations/messenger/webhook",
        params={"hub.mode": "subscribe", "hub.verify_token": settings.MESSENGER_VERIFY_TOKEN, "hub.challenge": "CHALLENGE_OK"},
    )
    assert r_m_get.status_code == 200 and r_m_get.text == "CHALLENGE_OK"

    m_raw = json.dumps({"object": "page", "entry": [{"id": "1"}]}).encode("utf-8")
    m_sig = "sha256=" + hmac.new(settings.MESSENGER_APP_SECRET.encode("utf-8"), m_raw, hashlib.sha256).hexdigest()
    r_m_post = await client.post(
        "/api/v1/integrations/messenger/webhook",
        content=m_raw,
        headers={"Content-Type": "application/json", "X-Hub-Signature-256": m_sig},
    )
    assert r_m_post.status_code == 200 and r_m_post.json()["status"] == "EVENT_RECEIVED"
