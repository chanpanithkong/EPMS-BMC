from datetime import datetime
from decimal import Decimal
from sqlalchemy import Boolean, DateTime, Integer, JSON, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import BaseEntityMixin, utcnow


# --- M05 Inventory and Transfers ---

class Location(Base, BaseEntityMixin):
    __tablename__ = "locations"
    label: Mapped[str] = mapped_column(String(120), nullable=False)
    code: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    purpose: Mapped[str] = mapped_column(String(32), default="DISPLAY", nullable=False)  # DISPLAY | BACKROOM | DEMO | RETURNS | WORKSHOP | QUARANTINE | TRANSIT
    sellable: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Balance(Base, BaseEntityMixin):
    __tablename__ = "balances"
    location_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    sku_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    device_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    on_hand: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    reserved: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    moving_avg_cost: Mapped[Decimal] = mapped_column(Numeric(14, 4), default=Decimal("0.0000"), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    claim_ref: Mapped[str | None] = mapped_column(String(128), nullable=True)
    claim_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Movement(Base, BaseEntityMixin):
    __tablename__ = "movements"
    sku_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    device_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    from_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    to_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    unit_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    movement_type: Mapped[str] = mapped_column(String(32), default="TRANSFER", nullable=False)
    event_ref: Mapped[str] = mapped_column(String(128), index=True, nullable=False)


class Transfer(Base, BaseEntityMixin):
    __tablename__ = "transfers"
    transfer_number: Mapped[str] = mapped_column(String(48), index=True, nullable=False)
    origin_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    target_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    manifest: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    dispatched_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    dispatched_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    received_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    received_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    dispute_note: Mapped[str | None] = mapped_column(Text, nullable=True)


# --- M06 Prices and Bundles ---

class Price(Base, BaseEntityMixin):
    __tablename__ = "prices"
    sku_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    channel: Mapped[str] = mapped_column(String(32), default="COUNTER", nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    effective_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class Bundle(Base, BaseEntityMixin):
    __tablename__ = "bundles"
    code: Mapped[str] = mapped_column(String(48), index=True, nullable=False)
    name_en: Mapped[str] = mapped_column(String(160), nullable=False)
    name_km: Mapped[str | None] = mapped_column(String(160), nullable=True)
    contents: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    allocation_basis: Mapped[str] = mapped_column(String(32), default="PROPORTIONAL", nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)


class Promotion(Base, BaseEntityMixin):
    __tablename__ = "promotions"
    code: Mapped[str] = mapped_column(String(48), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    criteria: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    discount_type: Mapped[str] = mapped_column(String(24), default="FIXED", nullable=False)  # FIXED | PERCENT
    discount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    stackable: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    ends_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class PriceOverride(Base, BaseEntityMixin):
    __tablename__ = "overrides"
    sku_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    sale_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    requested_by: Mapped[str] = mapped_column(String(36), nullable=False)
    approved_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    old_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    new_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    reason: Mapped[str] = mapped_column(String(255), nullable=False)


# --- M07 Counter Sales and Invoices ---

class Cart(Base, BaseEntityMixin):
    __tablename__ = "carts"
    cart_number: Mapped[str] = mapped_column(String(48), index=True, nullable=False)
    terminal_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    customer_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    channel: Mapped[str] = mapped_column(String(32), default="COUNTER", nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    customer_ref: Mapped[str | None] = mapped_column(String(120), nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class CartLine(Base, BaseEntityMixin):
    __tablename__ = "cart_lines"
    cart_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    sku_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    device_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    promotion_id: Mapped[str | None] = mapped_column(String(36), nullable=True)


class Sale(Base, BaseEntityMixin):
    __tablename__ = "sales"
    invoice_number: Mapped[str] = mapped_column(String(48), unique=True, index=True, nullable=False)
    cart_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    shift_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    terminal_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    customer_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    cashier_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    subtotal: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    discount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    tax: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    total_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    outlet_snapshot: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    operation_key: Mapped[str | None] = mapped_column(String(128), index=True, nullable=True)
    reprint_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class SaleLine(Base, BaseEntityMixin):
    __tablename__ = "sale_lines"
    sale_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    sku_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    device_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    description_en: Mapped[str] = mapped_column(String(220), nullable=False)
    description_km: Mapped[str | None] = mapped_column(String(220), nullable=True)
    serial_snapshot: Mapped[str | None] = mapped_column(String(128), nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    allocated_discount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    net: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    returned_qty: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    refunded_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)


# --- M08 Payments and Credit Balances ---

class Tender(Base, BaseEntityMixin):
    __tablename__ = "tenders"
    sale_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    method: Mapped[str] = mapped_column(String(32), nullable=False)  # CASH | KHQR | CARD | STORE_CREDIT | DEPOSIT
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    received: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    applied: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    change_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    fx_rate_snapshot: Mapped[Decimal] = mapped_column(Numeric(14, 4), default=Decimal("1.0000"), nullable=False)
    base_applied_usd: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    provider_ref: Mapped[str | None] = mapped_column(String(128), nullable=True)


class ProviderEvent(Base, BaseEntityMixin):
    __tablename__ = "provider_events"
    tender_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    provider_ref: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    event_key: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    outcome: Mapped[str] = mapped_column(String(32), default="CAPTURED", nullable=False)
    reconciled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class FxRate(Base, BaseEntityMixin):
    __tablename__ = "fx_rates"
    source_currency: Mapped[str] = mapped_column(String(8), nullable=False)
    target_currency: Mapped[str] = mapped_column(String(8), nullable=False)
    rate: Mapped[Decimal] = mapped_column(Numeric(14, 4), nullable=False)
    effective_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class StoreCredit(Base, BaseEntityMixin):
    __tablename__ = "store_credits"
    customer_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    source_ref: Mapped[str] = mapped_column(String(128), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    remaining: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    operation_key: Mapped[str | None] = mapped_column(String(128), unique=True, nullable=True)


# --- M09 Customers and Reservations ---

class Customer(Base, BaseEntityMixin):
    __tablename__ = "customers"
    customer_no: Mapped[str] = mapped_column(String(48), index=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(160), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(64), index=True, nullable=True)
    email: Mapped[str | None] = mapped_column(String(160), nullable=True)
    locale: Mapped[str] = mapped_column(String(8), default="en", nullable=False)


class Consent(Base, BaseEntityMixin):
    __tablename__ = "consents"
    customer_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    purpose: Mapped[str] = mapped_column(String(32), nullable=False)  # SERVICE_UPDATES | MARKETING
    channel: Mapped[str] = mapped_column(String(32), default="SMS", nullable=False)
    allowed: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    changed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class Reservation(Base, BaseEntityMixin):
    __tablename__ = "reservations"
    reservation_no: Mapped[str] = mapped_column(String(48), index=True, nullable=False)
    customer_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    sku_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    device_id: Mapped[str | None] = mapped_column(String(36), index=True, nullable=True)
    promised_price: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    policy_snapshot: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)


class Deposit(Base, BaseEntityMixin):
    __tablename__ = "deposits"
    reservation_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="USD", nullable=False)
    event_ref: Mapped[str] = mapped_column(String(128), nullable=False)
    entry_type: Mapped[str] = mapped_column(String(32), default="COLLECTED", nullable=False)  # COLLECTED | APPLIED | REFUNDED
    applied_sale_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
