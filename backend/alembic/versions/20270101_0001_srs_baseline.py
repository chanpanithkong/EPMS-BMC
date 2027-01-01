"""SRS baseline schema with PostgreSQL Row-Level Security (RLS) policies.

Revision ID: 20270101_0001
Revises:
Create Date: 2027-01-01 00:00:00
"""

from alembic import op
from sqlalchemy import text
from app.core.database import Base
import app.models  # noqa: F401

revision = "20270101_0001"
down_revision = None
branch_labels = None
depends_on = None

RLS_TABLES = [
    "outlets", "terminals", "users", "grants",
    "models", "skus", "barcodes", "compatibility",
    "devices", "identifiers", "condition_checks", "device_events",
    "suppliers", "purchase_orders", "receipts", "receipt_lines",
    "locations", "balances", "movements", "transfers",
    "prices", "bundles", "promotions", "overrides",
    "carts", "cart_lines", "sales", "sale_lines",
    "tenders", "provider_events", "fx_rates", "store_credits",
    "customers", "consents", "reservations", "deposits",
    "policies", "entitlements", "claims", "supplier_cases",
    "returns", "inspections", "refunds", "exchanges",
    "intakes", "appraisals", "trade_offers", "acquisitions",
    "jobs", "estimates", "part_issues", "job_events",
    "counts", "observations", "discrepancies", "adjustments",
    "shifts", "cash_entries", "closings", "journals",
    "report_runs", "audit_events", "imports", "documents",
]


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)

    if bind.dialect.name == "postgresql":
        for tbl in RLS_TABLES:
            op.execute(text(f"ALTER TABLE {tbl} ENABLE ROW LEVEL SECURITY"))
            op.execute(text(f"DROP POLICY IF EXISTS {tbl}_tenant_isolation ON {tbl}"))
            op.execute(
                text(
                    f"""
                    CREATE POLICY {tbl}_tenant_isolation ON {tbl}
                    USING (
                        current_setting('app.current_merchant_id', true) IS NULL
                        OR current_setting('app.current_merchant_id', true) = ''
                        OR merchant_id = current_setting('app.current_merchant_id', true)
                    )
                    """
                )
            )


def downgrade() -> None:
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind)
