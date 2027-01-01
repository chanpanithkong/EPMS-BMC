"""
SRS Section 16: Role and Permission Matrix (16 Modules x 12 Roles x 8 Capability Flags).
Actions:
  V = view, C = create, U = update, D = delete, A = approve, X = cancel/void, E = export, M = manage/command
"""

from typing import Dict, List

MODULES: List[dict] = [
    {"code": "IAM", "name": "Stores & Access Control", "group": "Administration"},
    {"code": "CAT", "name": "Products & Compatibility", "group": "Catalog & Pricing"},
    {"code": "DEV", "name": "Devices & Identifiers", "group": "Inventory & Devices"},
    {"code": "PUR", "name": "Suppliers & Receiving", "group": "Supply Chain"},
    {"code": "INV", "name": "Inventory & Transfers", "group": "Inventory & Devices"},
    {"code": "PRC", "name": "Prices & Bundles", "group": "Catalog & Pricing"},
    {"code": "POS", "name": "Counter Sales & Invoices", "group": "Retail Operations"},
    {"code": "PAY", "name": "Payments & Credit Balances", "group": "Retail Operations"},
    {"code": "CRM", "name": "Customers & Reservations", "group": "Retail Operations"},
    {"code": "WAR", "name": "Warranty & Supplier Claims", "group": "After-Sales Service"},
    {"code": "RET", "name": "Returns & Exchanges", "group": "After-Sales Service"},
    {"code": "TRD", "name": "Trade-ins & Used Merchandise", "group": "After-Sales Service"},
    {"code": "REP", "name": "Repair Desk & Parts", "group": "After-Sales Service"},
    {"code": "CNT", "name": "Stocktake & Loss Review", "group": "Inventory & Devices"},
    {"code": "FIN", "name": "Daily Finance & Accounting", "group": "Finance & Governance"},
    {"code": "RPT", "name": "Reporting & Governance", "group": "Finance & Governance"},
]

ACTION_MAP = {
    "V": "view",
    "C": "create",
    "U": "update",
    "D": "delete",
    "A": "approve",
    "X": "cancel",
    "E": "export",
    "M": "manage",
}

ALL_ACTIONS = ["view", "create", "update", "delete", "approve", "cancel", "export", "manage"]

ROLE_DEFINITIONS: List[dict] = [
    {"code": "ADM", "name": "System Administrator", "description": "Full platform, outlet, terminal, user, and RBAC administration."},
    {"code": "SUP", "name": "Store Supervisor", "description": "Branch supervision, overrides, returns, shift review, and approvals."},
    {"code": "CASH", "name": "Cashier", "description": "Counter POS checkout, split tenders, customer lookup, returns intake, and till shift."},
    {"code": "SALES", "name": "Sales Associate", "description": "Assisted sales, reservations, deposits, cart preparation, and customer profiles."},
    {"code": "STOCK", "name": "Stock Controller", "description": "Serialized device registry, inventory transfers, receiving inspection, and stocktake."},
    {"code": "BUY", "name": "Purchasing Officer", "description": "Suppliers, purchase orders, receiving, and trade-in acquisitions."},
    {"code": "CAT", "name": "Catalogue Manager", "description": "Product models, SKUs, barcodes, compatibility, pricing, bundles, and promotions."},
    {"code": "SERVICE", "name": "Service Coordinator", "description": "Warranty claims, supplier RMA cases, repair intake, and service collection."},
    {"code": "TECH", "name": "Repair Technician", "description": "Assigned repair jobs, diagnostics estimates, and spare part issues/returns."},
    {"code": "FIN", "name": "Finance Officer", "description": "Payments, FX rates, store credits, shift closings, journals, and financial reports."},
    {"code": "AUD", "name": "Inventory Auditor", "description": "Blind stocktake counts, discrepancy audits, variance governance, and audit logs."},
    {"code": "SYS", "name": "Service Worker", "description": "Automated background reconciliation, outbox sweep, and print dispatch."},
]

# Derived directly from SRS Section 16.2 Role-by-Module Permission Matrix
# Plus ADM having full operational visibility/governance in the console and SUP having approval authority.
SRS_MATRIX_CODES: Dict[str, Dict[str, str]] = {
    "ADM": {m["code"]: "VCUDAXEM" for m in MODULES},
    "CAT": {"CAT": "VCUM", "PRC": "VCUM", "RPT": "V"},
    "STOCK": {"CAT": "V", "DEV": "VCUM", "PUR": "VM", "INV": "VCUM", "CNT": "VCM", "RPT": "V"},
    "BUY": {"CAT": "V", "DEV": "VCM", "PUR": "VCUM", "INV": "V", "PAY": "V", "TRD": "VCUM", "RPT": "V"},
    "CASH": {"CAT": "V", "DEV": "V", "INV": "VM", "PRC": "V", "POS": "VCUM", "PAY": "VCM", "CRM": "VCM", "RET": "VC", "FIN": "VM", "RPT": "VM"},
    "FIN": {"POS": "V", "PAY": "VCUM", "RET": "VM", "TRD": "VM", "FIN": "VCUM", "RPT": "VME"},
    "SALES": {"CAT": "V", "DEV": "V", "INV": "VM", "PRC": "V", "POS": "VCM", "CRM": "VCUM"},
    "SERVICE": {"DEV": "V", "POS": "V", "WAR": "VCUM", "REP": "VCM", "RPT": "VM"},
    "SUP": {
        "IAM": "V", "CAT": "V", "DEV": "VMA", "PUR": "VMA", "INV": "VMA", "PRC": "VMA",
        "POS": "VMAX", "PAY": "VMA", "CRM": "VM", "WAR": "VMA", "RET": "VCUMAX",
        "TRD": "VMA", "REP": "VM", "CNT": "VMA", "FIN": "VMA", "RPT": "VME",
    },
    "TECH": {"DEV": "V", "INV": "VM", "WAR": "V", "REP": "VCUM"},
    "AUD": {"DEV": "V", "INV": "V", "POS": "V", "PAY": "V", "CNT": "VCUMA", "FIN": "V", "RPT": "VCUME"},
    "SYS": {
        "IAM": "V", "CAT": "V", "DEV": "V", "PUR": "V", "INV": "VM", "PRC": "V",
        "POS": "VM", "PAY": "VM", "CRM": "V", "WAR": "VM", "RET": "V", "TRD": "V",
        "REP": "V", "CNT": "V", "FIN": "V", "RPT": "VM",
    },
}


def expand_code_flags(flag_str: str) -> dict[str, bool]:
    flags = {a: False for a in ALL_ACTIONS}
    for ch in flag_str.upper():
        if ch in ACTION_MAP:
            flags[ACTION_MAP[ch]] = True
    if flags["manage"]:
        flags["view"] = True
    return flags


def build_default_rbac_matrix() -> Dict[str, Dict[str, dict[str, bool]]]:
    matrix: Dict[str, Dict[str, dict[str, bool]]] = {}
    for role in ROLE_DEFINITIONS:
        rc = role["code"]
        matrix[rc] = {}
        for mod in MODULES:
            mc = mod["code"]
            code_str = SRS_MATRIX_CODES.get(rc, {}).get(mc, "")
            matrix[rc][mc] = expand_code_flags(code_str)
    return matrix


DEFAULT_RBAC_MATRIX = build_default_rbac_matrix()

# Roles allowed to view unmasked procurement cost / margin (SEC-03 / FR-052)
COST_AUTHORIZED_ROLES = {"ADM", "SUP", "FIN", "BUY", "AUD", "CAT"}

# Roles allowed to view full unmasked IMEI/serial in detail views (SEC-03 / FR-088)
FULL_ID_AUTHORIZED_ROLES = {"ADM", "SUP", "STOCK", "SERVICE", "TECH", "AUD", "BUY", "CASH"}
