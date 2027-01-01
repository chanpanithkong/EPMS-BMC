from datetime import datetime
from decimal import Decimal
from sqlalchemy import Boolean, DateTime, Integer, JSON, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import BaseEntityMixin, new_uuid, utcnow


# --- Platform / Security / Governance Support Tables ---

class Merchant(Base):
    __tablename__ = "merchants"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    name_km: Mapped[str | None] = mapped_column(String(160), nullable=True)
    base_currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    secondary_currency: Mapped[str] = mapped_column(String(8), default="KHR", nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), default="Asia/Phnom_Penh", nullable=False)
    phone: Mapped[str | None] = mapped_column(String(64), nullable=True)
    email: Mapped[str | None] = mapped_column(String(120), nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(6, 4), default=Decimal("0.0000"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class RolePermission(Base):
    __tablename__ = "role_permissions"
    __table_args__ = (UniqueConstraint("role_code", "module_code", name="uq_role_module"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    role_code: Mapped[str] = mapped_column(String(24), index=True, nullable=False)
    module_code: Mapped[str] = mapped_column(String(24), index=True, nullable=False)
    can_view: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    can_create: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    can_update: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    can_delete: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    can_approve: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    can_cancel: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    can_export: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    can_manage: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class UserSession(Base):
    __tablename__ = "user_sessions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    merchant_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    outlet_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    family_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    refresh_token_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    ip_address: Mapped[str | None] = mapped_column(String(64), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(String(255), nullable=True)
    revoked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class DocumentSequence(Base):
    __tablename__ = "document_sequences"
    __table_args__ = (UniqueConstraint("merchant_id", "doc_type", "year", name="uq_doc_seq"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    merchant_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    doc_type: Mapped[str] = mapped_column(String(32), nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    last_number: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class IdempotencyRecord(Base):
    __tablename__ = "idempotency_records"
    __table_args__ = (UniqueConstraint("merchant_id", "operation_key", name="uq_idempotency_key"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    merchant_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    operation_key: Mapped[str] = mapped_column(String(128), nullable=False)
    request_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(64), nullable=False)
    resource_id: Mapped[str] = mapped_column(String(36), nullable=False)
    response_body: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class Notification(Base):
    __tablename__ = "notifications"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    merchant_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    outlet_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    user_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    severity: Mapped[str] = mapped_column(String(24), default="INFO", nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    link: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class Attachment(Base):
    __tablename__ = "attachments"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    merchant_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    outlet_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    entity_type: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    entity_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(120), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    object_key: Mapped[str] = mapped_column(String(255), nullable=False)
    uploaded_by: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


# --- M01 Stores and Access Control ---

class Outlet(Base, BaseEntityMixin):
    __tablename__ = "outlets"
    __table_args__ = (UniqueConstraint("merchant_id", "code", name="uq_outlet_merchant_code"),)
    code: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(160), nullable=False)
    display_name_km: Mapped[str | None] = mapped_column(String(160), nullable=True)
    zone: Mapped[str] = mapped_column(String(64), default="Asia/Phnom_Penh", nullable=False)
    base_currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    phone: Mapped[str | None] = mapped_column(String(64), nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    tax_rate: Mapped[Decimal] = mapped_column(Numeric(6, 4), default=Decimal("0.0000"), nullable=False)


class Terminal(Base, BaseEntityMixin):
    __tablename__ = "terminals"
    __table_args__ = (UniqueConstraint("merchant_id", "outlet_id", "register_no", name="uq_terminal_reg"),)
    register_no: Mapped[str] = mapped_column(String(48), nullable=False)
    printer_profile: Mapped[str] = mapped_column(String(64), default="THERMAL_80MM", nullable=False)
    drawer_profile: Mapped[str] = mapped_column(String(64), default="DUAL_USD_KHR", nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class User(Base, BaseEntityMixin):
    __tablename__ = "users"
    __table_args__ = (UniqueConstraint("merchant_id", "login_name", name="uq_user_login"),)
    login_name: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    email: Mapped[str | None] = mapped_column(String(160), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(64), nullable=True)
    role_code: Mapped[str] = mapped_column(String(24), index=True, nullable=False)
    default_outlet_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    mfa_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    totp_secret: Mapped[str | None] = mapped_column(String(64), nullable=True)
    failed_attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Grant(Base, BaseEntityMixin):
    __tablename__ = "grants"
    user_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    role_code: Mapped[str] = mapped_column(String(24), nullable=False)
    effective_from: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reason: Mapped[str | None] = mapped_column(String(255), nullable=True)


# --- M02 Products and Compatibility ---

class ProductModel(Base, BaseEntityMixin):
    __tablename__ = "models"
    __table_args__ = (UniqueConstraint("merchant_id", "model_code", name="uq_model_code"),)
    brand: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    model_code: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    name_en: Mapped[str] = mapped_column(String(180), nullable=False)
    name_km: Mapped[str | None] = mapped_column(String(180), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)


class Sku(Base, BaseEntityMixin):
    __tablename__ = "skus"
    __table_args__ = (UniqueConstraint("merchant_id", "sku", name="uq_sku_code"),)
    model_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    sku: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    name_en: Mapped[str] = mapped_column(String(200), nullable=False)
    name_km: Mapped[str | None] = mapped_column(String(200), nullable=True)
    storage_size: Mapped[str | None] = mapped_column(String(32), nullable=True)
    colour: Mapped[str | None] = mapped_column(String(48), nullable=True)
    region: Mapped[str | None] = mapped_column(String(32), default="KH/LL", nullable=True)
    tracking_mode: Mapped[str] = mapped_column(String(24), default="IMEI", nullable=False)  # IMEI | SERIAL | QUANTITY
    reorder_min: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    default_price_usd: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    default_cost_usd: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)


class Barcode(Base, BaseEntityMixin):
    __tablename__ = "barcodes"
    __table_args__ = (UniqueConstraint("merchant_id", "barcode", name="uq_barcode"),)
    sku_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    barcode: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    package_units: Mapped[int] = mapped_column(Integer, default=1, nullable=False)


class Compatibility(Base, BaseEntityMixin):
    __tablename__ = "compatibility"
    accessory_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    model_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    fit_code: Mapped[str] = mapped_column(String(32), default="EXACT_FIT", nullable=False)
    note: Mapped[str | None] = mapped_column(String(255), nullable=True)


# --- M03 Devices and Identifiers ---

class Device(Base, BaseEntityMixin):
    __tablename__ = "devices"
    __table_args__ = (UniqueConstraint("merchant_id", "unit_code", name="uq_device_unit_code"),)
    sku_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    unit_code: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    owner_kind: Mapped[str] = mapped_column(String(32), default="MERCHANT", nullable=False)  # MERCHANT | CUSTOMER | CONSIGNED
    condition_grade: Mapped[str] = mapped_column(String(32), default="NEW", nullable=False)
    cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    location_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    status_code: Mapped[str] = mapped_column(String(32), default="AVAILABLE", index=True, nullable=False)
    resale_cleared: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class Identifier(Base, BaseEntityMixin):
    __tablename__ = "identifiers"
    device_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    kind: Mapped[str] = mapped_column(String(24), default="IMEI", nullable=False)  # IMEI | SERIAL | EID
    normalized_value: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    slot_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    reviewed_by: Mapped[str | None] = mapped_column(String(64), nullable=True)


class ConditionCheck(Base, BaseEntityMixin):
    __tablename__ = "condition_checks"
    device_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    grade: Mapped[str] = mapped_column(String(32), nullable=False)
    checklist: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    accessories_included: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    inspector_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    approved_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    checked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class DeviceEvent(Base, BaseEntityMixin):
    __tablename__ = "device_events"
    device_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    event_type: Mapped[str] = mapped_column(String(48), index=True, nullable=False)
    source_ref: Mapped[str] = mapped_column(String(128), nullable=False)
    actor_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    previous_state: Mapped[str | None] = mapped_column(String(48), nullable=True)
    new_state: Mapped[str | None] = mapped_column(String(48), nullable=True)
    details: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)


# --- M04 Suppliers and Receiving ---

class Supplier(Base, BaseEntityMixin):
    __tablename__ = "suppliers"
    __table_args__ = (UniqueConstraint("merchant_id", "supplier_code", name="uq_supplier_code"),)
    supplier_code: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    trading_name: Mapped[str] = mapped_column(String(160), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    approved: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    contact_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(64), nullable=True)
    email: Mapped[str | None] = mapped_column(String(120), nullable=True)


class PurchaseOrder(Base, BaseEntityMixin):
    __tablename__ = "purchase_orders"
    po_number: Mapped[str] = mapped_column(String(48), index=True, nullable=False)
    supplier_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    ordered_lines: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    freight_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    approved_by: Mapped[str | None] = mapped_column(String(36), nullable=True)


class Receipt(Base, BaseEntityMixin):
    __tablename__ = "receipts"
    __table_args__ = (UniqueConstraint("merchant_id", "supplier_id", "delivery_ref", name="uq_receipt_delivery"),)
    receipt_number: Mapped[str] = mapped_column(String(48), index=True, nullable=False)
    purchase_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    supplier_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    delivery_ref: Mapped[str] = mapped_column(String(96), nullable=False)
    received_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    freight_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)


class ReceiptLine(Base, BaseEntityMixin):
    __tablename__ = "receipt_lines"
    receipt_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    sku_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    device_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    unit_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    landed_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    supplier_serial_ref: Mapped[str | None] = mapped_column(String(128), nullable=True)
