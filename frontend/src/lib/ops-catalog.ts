export interface ResourceMeta {
  slug: string;
  title: string;
  module: string;
  moduleLabel: string;
  route: string;
  columns: string[];
  actions: string[];
  createFields: { name: string; label: string; type?: "text" | "number" | "select"; options?: string[]; required?: boolean }[];
}

export interface NavGroup {
  label: string;
  module: string;
  items: { label: string; href: string; badge?: string }[];
}

export const NAV_GROUPS: NavGroup[] = [
  {
    label: "Retail Operations",
    module: "POS",
    items: [
      { label: "Counter Checkout", href: "/pos/workspace", badge: "POS" },
      { label: "Sales", href: "/ops/sales" },
      { label: "Sale Lines", href: "/ops/sale-lines" },
      { label: "Carts", href: "/ops/carts" },
      { label: "Tenders", href: "/ops/tenders" },
      { label: "Store Credits", href: "/ops/store-credits" },
    ],
  },
  {
    label: "Devices & Inventory",
    module: "DEV",
    items: [
      { label: "Unit History", href: "/dev/workspace" },
      { label: "Devices", href: "/ops/devices" },
      { label: "Identifiers", href: "/ops/identifiers" },
      { label: "Condition Checks", href: "/ops/condition-checks" },
      { label: "Balances", href: "/ops/balances" },
      { label: "Locations", href: "/ops/locations" },
      { label: "Movements", href: "/ops/movements" },
      { label: "Transfers", href: "/ops/transfers" },
    ],
  },
  {
    label: "Catalog & Pricing",
    module: "CAT",
    items: [
      { label: "Models", href: "/ops/models" },
      { label: "SKUs", href: "/ops/skus" },
      { label: "Barcodes", href: "/ops/barcodes" },
      { label: "Compatibility", href: "/ops/compatibility" },
      { label: "Prices", href: "/ops/prices" },
      { label: "Bundles", href: "/ops/bundles" },
      { label: "Promotions", href: "/ops/promotions" },
      { label: "Overrides", href: "/ops/overrides" },
    ],
  },
  {
    label: "Supply Chain & Stocktake",
    module: "PUR",
    items: [
      { label: "Suppliers", href: "/ops/suppliers" },
      { label: "Purchase Orders", href: "/ops/purchase-orders" },
      { label: "Receipts", href: "/ops/receipts" },
      { label: "Counts", href: "/ops/counts" },
      { label: "Discrepancies", href: "/ops/discrepancies" },
      { label: "Adjustments", href: "/ops/adjustments" },
    ],
  },
  {
    label: "Customers & After-Sales",
    module: "CRM",
    items: [
      { label: "Customers", href: "/ops/customers" },
      { label: "Reservations", href: "/ops/reservations" },
      { label: "Deposits", href: "/ops/deposits" },
      { label: "Coverage Review", href: "/war/workspace" },
      { label: "Claims", href: "/ops/claims" },
      { label: "Supplier Cases", href: "/ops/supplier-cases" },
      { label: "Returns", href: "/ops/returns" },
      { label: "Refunds", href: "/ops/refunds" },
      { label: "Trade-in Settlement", href: "/trd/workspace" },
      { label: "Service Collection", href: "/rep/workspace" },
    ],
  },
  {
    label: "Finance & Governance",
    module: "FIN",
    items: [
      { label: "Shift Review", href: "/fin/workspace" },
      { label: "Shifts", href: "/ops/shifts" },
      { label: "Cash Entries", href: "/ops/cash-entries" },
      { label: "Closings", href: "/ops/closings" },
      { label: "FX Rates", href: "/ops/fx-rates" },
      { label: "Journals", href: "/ops/journals" },
      { label: "Audit Events", href: "/ops/audit-events" },
    ],
  },
];

export const RESOURCE_META: Record<string, ResourceMeta> = {
  outlets: {
    slug: "outlets", title: "Outlets", module: "IAM", moduleLabel: "Stores & Access Control", route: "/ops/outlets",
    columns: ["code", "display_name", "display_name_km", "base_currency", "zone", "status"],
    actions: ["activate", "retire"],
    createFields: [
      { name: "code", label: "Outlet Code", required: true },
      { name: "display_name", label: "Display Name (EN)", required: true },
      { name: "display_name_km", label: "Display Name (KM)" },
      { name: "base_currency", label: "Currency", type: "select", options: ["USD", "KHR"] },
    ],
  },
  terminals: {
    slug: "terminals", title: "Terminals", module: "IAM", moduleLabel: "Stores & Access Control", route: "/ops/terminals",
    columns: ["register_no", "printer_profile", "drawer_profile", "active", "status"],
    actions: ["pair", "revoke"],
    createFields: [
      { name: "register_no", label: "Register No", required: true },
      { name: "printer_profile", label: "Printer Profile", type: "select", options: ["THERMAL_80MM", "A4_LASER"] },
    ],
  },
  users: {
    slug: "users", title: "Users", module: "IAM", moduleLabel: "Stores & Access Control", route: "/ops/users",
    columns: ["login_name", "full_name", "email", "role_code", "mfa_enabled", "active"],
    actions: ["disable"],
    createFields: [
      { name: "login_name", label: "Login Name", required: true },
      { name: "full_name", label: "Full Name", required: true },
      { name: "email", label: "Email" },
      { name: "role_code", label: "Role", type: "select", options: ["ADM", "SUP", "CASH", "SALES", "STOCK", "BUY", "CAT", "SERVICE", "TECH", "FIN", "AUD"] },
    ],
  },
  models: {
    slug: "models", title: "Models", module: "CAT", moduleLabel: "Products & Compatibility", route: "/ops/models",
    columns: ["brand", "model_code", "category", "name_en", "name_km", "status"],
    actions: ["publish", "retire"],
    createFields: [
      { name: "brand", label: "Brand", required: true },
      { name: "model_code", label: "Model Code", required: true },
      { name: "category", label: "Category", type: "select", options: ["Smartphone", "Laptop", "Tablet", "Wearable", "Accessory", "Spare Part"] },
      { name: "name_en", label: "Name (EN)", required: true },
      { name: "name_km", label: "Name (KM)" },
    ],
  },
  skus: {
    slug: "skus", title: "SKUs", module: "CAT", moduleLabel: "Products & Compatibility", route: "/ops/skus",
    columns: ["sku", "name_en", "storage_size", "colour", "tracking_mode", "default_price_usd", "status"],
    actions: ["activate", "retire"],
    createFields: [
      { name: "model_id", label: "Model ID", required: true },
      { name: "sku", label: "SKU Code", required: true },
      { name: "name_en", label: "Name (EN)", required: true },
      { name: "tracking_mode", label: "Tracking Mode", type: "select", options: ["IMEI", "SERIAL", "QUANTITY"] },
      { name: "default_price_usd", label: "Retail Price (USD)", type: "number", required: true },
    ],
  },
  devices: {
    slug: "devices", title: "Devices", module: "DEV", moduleLabel: "Devices & Identifiers", route: "/ops/devices",
    columns: ["unit_code", "owner_kind", "condition_grade", "cost", "status_code", "resale_cleared"],
    actions: ["register", "quarantine"],
    createFields: [
      { name: "sku_id", label: "SKU ID", required: true },
      { name: "unit_code", label: "Unit Code", required: true },
      { name: "owner_kind", label: "Ownership", type: "select", options: ["MERCHANT", "CUSTOMER", "CONSIGNED"] },
      { name: "condition_grade", label: "Condition Grade", type: "select", options: ["NEW", "OPEN_BOX", "USED_A", "USED_B", "DEMO"] },
      { name: "cost", label: "Acquisition Cost (USD)", type: "number" },
    ],
  },
  identifiers: {
    slug: "identifiers", title: "Identifiers", module: "DEV", moduleLabel: "Devices & Identifiers", route: "/ops/identifiers",
    columns: ["device_id", "kind", "normalized_value", "slot_no", "active", "status"],
    actions: ["bind", "retire"],
    createFields: [
      { name: "device_id", label: "Device ID", required: true },
      { name: "kind", label: "Kind", type: "select", options: ["IMEI", "SERIAL", "EID"] },
      { name: "normalized_value", label: "IMEI / Serial Value", required: true },
      { name: "slot_no", label: "Slot No", type: "number" },
    ],
  },
  suppliers: {
    slug: "suppliers", title: "Suppliers", module: "PUR", moduleLabel: "Suppliers & Receiving", route: "/ops/suppliers",
    columns: ["supplier_code", "trading_name", "currency", "contact_name", "phone", "approved", "status"],
    actions: ["approve", "suspend"],
    createFields: [
      { name: "supplier_code", label: "Supplier Code", required: true },
      { name: "trading_name", label: "Trading Name", required: true },
      { name: "currency", label: "Currency", type: "select", options: ["USD", "KHR"] },
      { name: "contact_name", label: "Contact Name" },
    ],
  },
  "purchase-orders": {
    slug: "purchase-orders", title: "Purchase Orders", module: "PUR", moduleLabel: "Suppliers & Receiving", route: "/ops/purchase-orders",
    columns: ["po_number", "currency", "freight_cost", "total", "status"],
    actions: ["submit", "approve", "close"],
    createFields: [
      { name: "po_number", label: "PO Number", required: true },
      { name: "supplier_id", label: "Supplier ID", required: true },
      { name: "total", label: "Total (USD)", type: "number", required: true },
    ],
  },
  receipts: {
    slug: "receipts", title: "Receipts", module: "PUR", moduleLabel: "Suppliers & Receiving", route: "/ops/receipts",
    columns: ["receipt_number", "delivery_ref", "freight_cost", "received_at", "status"],
    actions: ["post", "reverse"],
    createFields: [
      { name: "receipt_number", label: "Receipt Number", required: true },
      { name: "supplier_id", label: "Supplier ID", required: true },
      { name: "delivery_ref", label: "Delivery Reference", required: true },
    ],
  },
  locations: {
    slug: "locations", title: "Locations", module: "INV", moduleLabel: "Inventory & Transfers", route: "/ops/locations",
    columns: ["code", "label", "purpose", "sellable", "status"],
    actions: ["activate", "retire"],
    createFields: [
      { name: "code", label: "Location Code", required: true },
      { name: "label", label: "Label", required: true },
      { name: "purpose", label: "Purpose", type: "select", options: ["DISPLAY", "BACKROOM", "DEMO", "RETURNS", "WORKSHOP", "QUARANTINE"] },
    ],
  },
  balances: {
    slug: "balances", title: "Balances", module: "INV", moduleLabel: "Inventory & Transfers", route: "/ops/balances",
    columns: ["location_id", "sku_id", "device_id", "on_hand", "reserved", "moving_avg_cost", "currency"],
    actions: ["reserve", "release"],
    createFields: [],
  },
  transfers: {
    slug: "transfers", title: "Transfers", module: "INV", moduleLabel: "Inventory & Transfers", route: "/ops/transfers",
    columns: ["transfer_number", "origin_id", "target_id", "status", "dispute_note"],
    actions: ["dispatch", "receive", "dispute"],
    createFields: [
      { name: "transfer_number", label: "Transfer Number", required: true },
      { name: "origin_id", label: "Origin Location ID", required: true },
      { name: "target_id", label: "Target Location ID", required: true },
    ],
  },
  sales: {
    slug: "sales", title: "Sales", module: "POS", moduleLabel: "Counter Sales & Invoices", route: "/ops/sales",
    columns: ["invoice_number", "currency", "subtotal", "discount", "tax", "total", "status", "created_at"],
    actions: [],
    createFields: [],
  },
  customers: {
    slug: "customers", title: "Customers", module: "CRM", moduleLabel: "Customers & Reservations", route: "/ops/customers",
    columns: ["customer_no", "display_name", "phone", "email", "locale", "status"],
    actions: ["activate"],
    createFields: [
      { name: "customer_no", label: "Customer No", required: true },
      { name: "display_name", label: "Display Name", required: true },
      { name: "phone", label: "Phone" },
      { name: "locale", label: "Locale", type: "select", options: ["en", "km", "zh"] },
    ],
  },
  claims: {
    slug: "claims", title: "Claims", module: "WAR", moduleLabel: "Warranty & Supplier Claims", route: "/ops/claims",
    columns: ["claim_no", "symptom_text", "decision_code", "status"],
    actions: ["submit", "approve", "reject", "close"],
    createFields: [
      { name: "claim_no", label: "Claim No", required: true },
      { name: "entitlement_id", label: "Entitlement ID", required: true },
      { name: "device_id", label: "Device ID", required: true },
      { name: "symptom_text", label: "Symptom Description", required: true },
    ],
  },
  returns: {
    slug: "returns", title: "Returns", module: "RET", moduleLabel: "Returns & Exchanges", route: "/ops/returns",
    columns: ["return_no", "quantity", "reason", "status", "created_at"],
    actions: ["approve", "reject"],
    createFields: [],
  },
  shifts: {
    slug: "shifts", title: "Shifts", module: "FIN", moduleLabel: "Daily Finance & Accounting", route: "/ops/shifts",
    columns: ["shift_no", "currency", "opening", "opened_at", "closed_at", "status"],
    actions: ["close"],
    createFields: [],
  },
  journals: {
    slug: "journals", title: "Journals", module: "FIN", moduleLabel: "Daily Finance & Accounting", route: "/ops/journals",
    columns: ["source_ref", "account_code", "account_name", "debit", "credit", "currency", "posting_date"],
    actions: [],
    createFields: [],
  },
  "audit-events": {
    slug: "audit-events", title: "Audit Events", module: "RPT", moduleLabel: "Reporting & Governance", route: "/ops/audit-events",
    columns: ["occurred_at", "actor_ref", "event_type", "source_ref", "reason"],
    actions: [],
    createFields: [],
  },
};

export function getResourceMeta(slug: string): ResourceMeta {
  if (RESOURCE_META[slug]) return RESOURCE_META[slug];
  const title = slug
    .split("-")
    .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
    .join(" ");
  return {
    slug,
    title,
    module: "RPT",
    moduleLabel: "Operations",
    route: `/ops/${slug}`,
    columns: [],
    actions: ["approve", "close"],
    createFields: [],
  };
}
