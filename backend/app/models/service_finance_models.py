from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import Boolean, Date, DateTime, Integer, JSON, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import BaseEntityMixin, utcnow


# --- M10 Warranty and Supplier Claims ---

class WarrantyPolicy(Base, BaseEntityMixin):
    __tablename__ = "policies"
    sku_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    provider_type: Mapped[str] = mapped_column(String(32), default="MANUFACTURER", nullable=False)  # MANUFACTURER | STORE
    duration_months: Mapped[int] = mapped_column(Integer, default=12, nullable=False)
    coverage: Mapped[str] = mapped_column(String(255), default="Hardware defects and manufacturing faults", nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)


class WarrantyEntitlement(Base, BaseEntityMixin):
    __tablename__ = "entitlements"
    sale_line_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    device_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    policy_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    starts_on: Mapped[date] = mapped_column(Date, nullable=False)
    ends_before: Mapped[date] = mapped_column(Date, nullable=False)  # Inclusive-start, exclusive-end (BR-WAR-02)
    predecessor_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    term_decision: Mapped[str | None] = mapped_column(String(32), nullable=True)  # REMAINING_TERM | NEW_TERM


class WarrantyClaim(Base, BaseEntityMixin):
    __tablename__ = "claims"
    claim_no: Mapped[str] = mapped_column(String(48), index=True, nullable=False)
    entitlement_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    device_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    symptom_text: Mapped[str] = mapped_column(Text, nullable=False)
    decision_code: Mapped[str | None] = mapped_column(String(32), nullable=True)  # APPROVED | DECLINED | SUPPLIER_RMA
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    customer_disposition: Mapped[str | None] = mapped_column(String(120), nullable=True)
    reviewer_id: Mapped[str | None] = mapped_column(String(36), nullable=True)


class SupplierCase(Base, BaseEntityMixin):
    __tablename__ = "supplier_cases"
    claim_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    supplier_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    case_ref: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    original_device_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    replacement_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    shipped_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    outcome_code: Mapped[str | None] = mapped_column(String(32), nullable=True)  # REPAIRED | REPLACED | CREDITED | REJECTED


# --- M11 Returns and Exchanges ---

class ReturnRecord(Base, BaseEntityMixin):
    __tablename__ = "returns"
    return_no: Mapped[str] = mapped_column(String(48), index=True, nullable=False)
    sale_line_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    device_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    reason: Mapped[str] = mapped_column(String(255), nullable=False)
    requested_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    approved_by: Mapped[str | None] = mapped_column(String(36), nullable=True)


class ReturnInspection(Base, BaseEntityMixin):
    __tablename__ = "inspections"
    return_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    grade: Mapped[str] = mapped_column(String(32), default="OPEN_BOX", nullable=False)
    accessories: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    missing_accessories: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    inspected_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    disposition: Mapped[str] = mapped_column(String(32), default="QUARANTINE", nullable=False)  # QUARANTINE | RESALE_OPEN_BOX | RMA | SCRAP


class Refund(Base, BaseEntityMixin):
    __tablename__ = "refunds"
    return_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    tender_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    operation_key: Mapped[str | None] = mapped_column(String(128), unique=True, nullable=True)
    provider_ref: Mapped[str | None] = mapped_column(String(128), nullable=True)
    approved_by: Mapped[str | None] = mapped_column(String(36), nullable=True)


class Exchange(Base, BaseEntityMixin):
    __tablename__ = "exchanges"
    return_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    replacement_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    new_sale_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    difference: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)


# --- M12 Trade-ins and Used Merchandise ---

class TradeIntake(Base, BaseEntityMixin):
    __tablename__ = "intakes"
    intake_no: Mapped[str] = mapped_column(String(48), index=True, nullable=False)
    customer_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    device_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    owner_statement_ref: Mapped[str] = mapped_column(String(128), nullable=False)
    intake_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    collection_release_ref: Mapped[str | None] = mapped_column(String(128), nullable=True)


class TradeAppraisal(Base, BaseEntityMixin):
    __tablename__ = "appraisals"
    intake_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    examiner_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    condition_grade: Mapped[str] = mapped_column(String(32), nullable=False)
    checklist: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    ownership_cleared: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    proposed_value: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)


class TradeOffer(Base, BaseEntityMixin):
    __tablename__ = "trade_offers"
    appraisal_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    decision_ref: Mapped[str | None] = mapped_column(String(128), nullable=True)
    approved_by: Mapped[str | None] = mapped_column(String(36), nullable=True)


class TradeAcquisition(Base, BaseEntityMixin):
    __tablename__ = "acquisitions"
    offer_id: Mapped[str] = mapped_column(String(36), unique=True, index=True, nullable=False)
    device_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    settlement_ref: Mapped[str] = mapped_column(String(128), nullable=False)
    release_evidence: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    data_cleared: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    release_approved_by: Mapped[str | None] = mapped_column(String(36), nullable=True)


# --- M13 Repair Desk and Parts ---

class RepairJob(Base, BaseEntityMixin):
    __tablename__ = "jobs"
    job_no: Mapped[str] = mapped_column(String(48), index=True, nullable=False)
    customer_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    device_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    technician_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    fault_note: Mapped[str] = mapped_column(Text, nullable=False)
    accessories: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    custody_list: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    settled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    delivered: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class RepairEstimate(Base, BaseEntityMixin):
    __tablename__ = "estimates"
    job_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    revision: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    parts: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    labor: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    decision_ref: Mapped[str | None] = mapped_column(String(128), nullable=True)


class PartIssue(Base, BaseEntityMixin):
    __tablename__ = "part_issues"
    job_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    sku_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    returned_qty: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    source_ref: Mapped[str] = mapped_column(String(128), nullable=False)


class JobEvent(Base, BaseEntityMixin):
    __tablename__ = "job_events"
    job_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    actor_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    event_code: Mapped[str] = mapped_column(String(48), nullable=False)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    recipient_ref: Mapped[str | None] = mapped_column(String(128), nullable=True)
    handover_proof: Mapped[str | None] = mapped_column(String(255), nullable=True)


# --- M14 Stocktake and Loss Review ---

class StockCount(Base, BaseEntityMixin):
    __tablename__ = "counts"
    count_no: Mapped[str] = mapped_column(String(48), index=True, nullable=False)
    location_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    cutoff_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    scope_type: Mapped[str] = mapped_column(String(32), default="FULL_BLIND", nullable=False)
    owner_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    blind_mode: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class CountObservation(Base, BaseEntityMixin):
    __tablename__ = "observations"
    count_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    device_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    sku_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    pass_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    observer_id: Mapped[str | None] = mapped_column(String(36), nullable=True)


class CountDiscrepancy(Base, BaseEntityMixin):
    __tablename__ = "discrepancies"
    count_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    source_ref: Mapped[str] = mapped_column(String(128), nullable=False)
    discrepancy_type: Mapped[str] = mapped_column(String(48), nullable=False)  # WRONG_LOCATION | MISSING | UNIDENTIFIED | QUANTITY_DIFF
    expected: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    observed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class StockAdjustment(Base, BaseEntityMixin):
    __tablename__ = "adjustments"
    discrepancy_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    requested_by: Mapped[str] = mapped_column(String(36), nullable=False)
    approved_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    reason: Mapped[str] = mapped_column(String(255), nullable=False)
    value_delta: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)


# --- M15 Daily Finance and Accounting ---

class Shift(Base, BaseEntityMixin):
    __tablename__ = "shifts"
    shift_no: Mapped[str] = mapped_column(String(48), index=True, nullable=False)
    terminal_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    cashier_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    opening: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    opened_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class CashEntry(Base, BaseEntityMixin):
    __tablename__ = "cash_entries"
    shift_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    tender_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    signed_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    reason_code: Mapped[str] = mapped_column(String(48), nullable=False)  # SALE_CASH | PAYOUT | FLOAT_IN | REFUND_CASH
    event_ref: Mapped[str] = mapped_column(String(128), nullable=False)
    reversal_id: Mapped[str | None] = mapped_column(String(36), nullable=True)


class ShiftClosing(Base, BaseEntityMixin):
    __tablename__ = "closings"
    shift_id: Mapped[str] = mapped_column(String(36), unique=True, index=True, nullable=False)
    counted: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    expected: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    variance: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    reviewed_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    disposition_note: Mapped[str | None] = mapped_column(Text, nullable=True)


class JournalEntry(Base, BaseEntityMixin):
    __tablename__ = "journals"
    source_ref: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    account_code: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    account_name: Mapped[str] = mapped_column(String(120), nullable=False)
    debit: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    credit: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    posting_date: Mapped[date] = mapped_column(Date, nullable=False)


# --- M16 Reporting and Governance ---

class ReportRun(Base, BaseEntityMixin):
    __tablename__ = "report_runs"
    requested_by: Mapped[str] = mapped_column(String(36), nullable=False)
    report_code: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    filters: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    cutoff_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    output_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)


class AuditEvent(Base):
    """Immutable append-only audit trail (SEC-29 / FR-131 / BR-RPT-02)."""
    __tablename__ = "audit_events"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: __import__("uuid").uuid4().__str__())
    merchant_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    outlet_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    actor_ref: Mapped[str] = mapped_column(String(120), nullable=False)
    source_ref: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    event_type: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True, nullable=False)
    reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    before_after: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)


class ImportBatch(Base, BaseEntityMixin):
    __tablename__ = "imports"
    source_digest: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    batch_type: Mapped[str] = mapped_column(String(48), nullable=False)  # OPENING_DEVICES | ACCESSORIES | SKUS
    row_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    errors: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    mapping: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)


class GeneratedDocument(Base, BaseEntityMixin):
    __tablename__ = "documents"
    source_ref: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    document_type: Mapped[str] = mapped_column(String(48), nullable=False)  # RECEIPT | WARRANTY_SLIP | REPAIR_ACK | RETURN_SLIP
    locale: Mapped[str] = mapped_column(String(8), default="en", nullable=False)
    object_key: Mapped[str] = mapped_column(String(255), nullable=False)
    digest: Mapped[str] = mapped_column(String(64), nullable=False)
    template_revision: Mapped[str] = mapped_column(String(24), default="v1.0", nullable=False)
