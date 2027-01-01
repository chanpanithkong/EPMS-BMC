import asyncio
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
import random
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal
from app.core.rbac import DEFAULT_RBAC_MATRIX
from app.core.security import hash_password
from app.models import (
    AuditEvent, Balance, Barcode, Bundle, CashEntry, Compatibility,
    ConditionCheck, Consent, Customer, Deposit, Device, DeviceEvent,
    DocumentSequence, FxRate, Grant, Identifier, JobEvent, JournalEntry,
    Location, Merchant, Movement, Notification, Outlet, PartIssue, Price,
    ProductModel, Promotion, PurchaseOrder, Receipt, ReceiptLine,
    RepairEstimate, RepairJob, Reservation, ReturnInspection, ReturnRecord,
    RolePermission, Sale, SaleLine, Shift, ShiftClosing, Sku, StockCount,
    StoreCredit, Supplier, SupplierCase, Tender, Terminal, TradeAppraisal,
    TradeIntake, TradeOffer, Transfer, User, WarrantyClaim,
    WarrantyEntitlement, WarrantyPolicy,
)


async def seed_database(db: AsyncSession | None = None) -> None:
    own_session = db is None
    if own_session:
        db = AsyncSessionLocal()
    assert db is not None

    try:
        # 1. Seed Role Permissions (idempotent)
        existing_rp = (await db.execute(select(RolePermission))).scalars().all()
        if not existing_rp:
            for role_code, mods in DEFAULT_RBAC_MATRIX.items():
                for mod_code, flags in mods.items():
                    db.add(RolePermission(
                        role_code=role_code,
                        module_code=mod_code,
                        can_view=flags["view"],
                        can_create=flags["create"],
                        can_update=flags["update"],
                        can_delete=flags["delete"],
                        can_approve=flags["approve"],
                        can_cancel=flags["cancel"],
                        can_export=flags["export"],
                        can_manage=flags["manage"],
                    ))
            await db.flush()

        # 2. Check if Merchant already exists
        merchant = (await db.execute(select(Merchant).where(Merchant.code == "EPMS-KH"))).scalar_one_or_none()
        if merchant:
            if own_session:
                await db.commit()
            return

        now = datetime.now(timezone.utc)
        merchant = Merchant(
            code="EPMS-KH",
            name="EPMS-BMC Electronics & Phone Shop",
            name_km="ហាងទូរស័ព្ទ និងគ្រឿងអេឡិចត្រូនិច EPMS-BMC",
            base_currency="USD",
            secondary_currency="KHR",
            timezone="Asia/Phnom_Penh",
            phone="+855 23 888 990",
            email="ops@epms-bmc.com.kh",
            address="No. 168 Monivong Blvd, Daun Penh, Phnom Penh, Cambodia",
            tax_rate=Decimal("0.0000"),
        )
        db.add(merchant)
        await db.flush()
        mid = merchant.id

        # 3. Outlets
        pp01 = Outlet(
            merchant_id=mid, code="PP01", display_name="Phnom Penh Flagship",
            display_name_km="សាខាភ្នំពេញ (មុនីវង្ស)", zone="Asia/Phnom_Penh",
            base_currency="USD", phone="+855 23 888 991",
            address="168 Monivong Blvd, Phnom Penh", status="ACTIVE",
        )
        sr01 = Outlet(
            merchant_id=mid, code="SR01", display_name="Siem Reap Central",
            display_name_km="សាខាសៀមរាប", zone="Asia/Phnom_Penh",
            base_currency="USD", phone="+855 63 777 882",
            address="Sivutha Blvd, Siem Reap", status="ACTIVE",
        )
        bb01 = Outlet(
            merchant_id=mid, code="BB01", display_name="Battambang Square",
            display_name_km="សាខាបាត់ដំបង", zone="Asia/Phnom_Penh",
            base_currency="USD", phone="+855 53 666 773",
            address="Street 3, Battambang", status="ACTIVE",
        )
        db.add_all([pp01, sr01, bb01])
        await db.flush()

        # 4. Terminals
        t_pp1 = Terminal(merchant_id=mid, outlet_id=pp01.id, register_no="PP01-POS-01", printer_profile="THERMAL_80MM", drawer_profile="DUAL_USD_KHR", active=True, status="PAIRED")
        t_pp2 = Terminal(merchant_id=mid, outlet_id=pp01.id, register_no="PP01-POS-02", printer_profile="THERMAL_80MM", drawer_profile="DUAL_USD_KHR", active=True, status="PAIRED")
        t_sr1 = Terminal(merchant_id=mid, outlet_id=sr01.id, register_no="SR01-POS-01", printer_profile="THERMAL_80MM", drawer_profile="DUAL_USD_KHR", active=True, status="PAIRED")
        db.add_all([t_pp1, t_pp2, t_sr1])
        await db.flush()

        # 5. Staff Users (Password: Password123!)
        pw = hash_password("Password123!")
        staff_defs = [
            ("admin", "Sokha Mean (Admin)", "admin@epms-bmc.com.kh", "ADM", pp01.id),
            ("supervisor", "Dara Vann (Supervisor)", "supervisor@epms-bmc.com.kh", "SUP", pp01.id),
            ("cashier", "Sreymom Keo (Cashier)", "cashier@epms-bmc.com.kh", "CASH", pp01.id),
            ("sales", "Vicheka Chann (Sales)", "sales@epms-bmc.com.kh", "SALES", pp01.id),
            ("stock", "Bora Heng (Stock)", "stock@epms-bmc.com.kh", "STOCK", pp01.id),
            ("buyer", "Rithy Nhem (Buyer)", "buyer@epms-bmc.com.kh", "BUY", pp01.id),
            ("catalog", "Nary Lim (Catalogue)", "catalog@epms-bmc.com.kh", "CAT", pp01.id),
            ("service", "Piseth Mao (Service)", "service@epms-bmc.com.kh", "SERVICE", pp01.id),
            ("tech", "Kosal Chea (Technician)", "tech@epms-bmc.com.kh", "TECH", pp01.id),
            ("finance", "Malis Tep (Finance)", "finance@epms-bmc.com.kh", "FIN", pp01.id),
            ("auditor", "Sovann Prak (Auditor)", "auditor@epms-bmc.com.kh", "AUD", sr01.id),
        ]
        users: dict[str, User] = {}
        for login_name, full_name, email, role_code, oid in staff_defs:
            u = User(
                merchant_id=mid, outlet_id=oid, default_outlet_id=oid,
                login_name=login_name, full_name=full_name, email=email,
                role_code=role_code, password_hash=pw, active=True, status="ACTIVE",
            )
            db.add(u)
            users[login_name] = u
        await db.flush()

        for u in users.values():
            db.add(Grant(
                merchant_id=mid, outlet_id=u.default_outlet_id, user_id=u.id,
                role_code=u.role_code, effective_from=now - timedelta(days=30),
                status="ACTIVE", reason="Initial role assignment",
            ))

        # 6. Inventory Locations
        loc_pp_disp = Location(merchant_id=mid, outlet_id=pp01.id, code="PP01-DISP", label="PP01 Display Cabinet", purpose="DISPLAY", sellable=True)
        loc_pp_back = Location(merchant_id=mid, outlet_id=pp01.id, code="PP01-BACK", label="PP01 Back Room Vault", purpose="BACKROOM", sellable=True)
        loc_pp_demo = Location(merchant_id=mid, outlet_id=pp01.id, code="PP01-DEMO", label="PP01 Live Demo Table", purpose="DEMO", sellable=False)
        loc_pp_ret = Location(merchant_id=mid, outlet_id=pp01.id, code="PP01-RET", label="PP01 Returns Quarantine", purpose="RETURNS", sellable=False)
        loc_pp_shop = Location(merchant_id=mid, outlet_id=pp01.id, code="PP01-WORK", label="PP01 Repair Workshop", purpose="WORKSHOP", sellable=False)
        loc_sr_disp = Location(merchant_id=mid, outlet_id=sr01.id, code="SR01-DISP", label="SR01 Display Cabinet", purpose="DISPLAY", sellable=True)
        db.add_all([loc_pp_disp, loc_pp_back, loc_pp_demo, loc_pp_ret, loc_pp_shop, loc_sr_disp])
        await db.flush()

        # 7. Product Models & SKUs
        m_ip16 = ProductModel(merchant_id=mid, brand="Apple", model_code="IPH16P", category="Smartphone", name_en="iPhone 16 Pro", name_km="ទូរស័ព្ទ iPhone 16 Pro")
        m_s25u = ProductModel(merchant_id=mid, brand="Samsung", model_code="GALS25U", category="Smartphone", name_en="Galaxy S25 Ultra", name_km="ទូរស័ព្ទ Galaxy S25 Ultra")
        m_mba4 = ProductModel(merchant_id=mid, brand="Apple", model_code="MBA13M4", category="Laptop", name_en="MacBook Air 13 M4", name_km="កុំព្យូទ័រ MacBook Air 13 M4")
        m_case = ProductModel(merchant_id=mid, brand="Apple", model_code="MSCASE16P", category="Accessory", name_en="MagSafe Silicone Case", name_km="សំបកទូរស័ព្ទ MagSafe")
        m_cable = ProductModel(merchant_id=mid, brand="Anker", model_code="ANKUSBC", category="Accessory", name_en="Anker USB-C 100W Cable", name_km="ខ្សែសាក Anker USB-C 100W")
        m_part = ProductModel(merchant_id=mid, brand="Apple", model_code="SCR-IP16P", category="Spare Part", name_en="iPhone 16 Pro OLED Display Assembly", name_km="អេក្រង់ OLED iPhone 16 Pro")
        db.add_all([m_ip16, m_s25u, m_mba4, m_case, m_cable, m_part])
        await db.flush()

        s_ip16_256 = Sku(merchant_id=mid, model_id=m_ip16.id, sku="IP16P-256-TI-KH", name_en="iPhone 16 Pro 256GB Desert Titanium", name_km="iPhone 16 Pro 256GB ពណ៌ទីតាញ៉ូម", storage_size="256GB", colour="Desert Titanium", region="KH/A", tracking_mode="IMEI", reorder_min=3, default_price_usd=Decimal("1099.00"), default_cost_usd=Decimal("910.00"))
        s_ip16_512 = Sku(merchant_id=mid, model_id=m_ip16.id, sku="IP16P-512-BK-KH", name_en="iPhone 16 Pro 512GB Black Titanium", name_km="iPhone 16 Pro 512GB ពណ៌ខ្មៅ", storage_size="512GB", colour="Black Titanium", region="KH/A", tracking_mode="IMEI", reorder_min=2, default_price_usd=Decimal("1299.00"), default_cost_usd=Decimal("1080.00"))
        s_s25u_256 = Sku(merchant_id=mid, model_id=m_s25u.id, sku="S25U-256-GR-KH", name_en="Galaxy S25 Ultra 256GB Titanium Gray", name_km="Galaxy S25 Ultra 256GB ពណ៌ប្រផេះ", storage_size="256GB", colour="Titanium Gray", region="KH", tracking_mode="IMEI", reorder_min=3, default_price_usd=Decimal("1149.00"), default_cost_usd=Decimal("940.00"))
        s_mba4 = Sku(merchant_id=mid, model_id=m_mba4.id, sku="MBA13M4-16-512-SL", name_en="MacBook Air 13 M4 16GB/512GB Silver", name_km="MacBook Air 13 M4 16GB/512GB ពណ៌ប្រាក់", storage_size="512GB", colour="Silver", region="LL/A", tracking_mode="SERIAL", reorder_min=2, default_price_usd=Decimal("1299.00"), default_cost_usd=Decimal("1050.00"))
        s_case = Sku(merchant_id=mid, model_id=m_case.id, sku="ACC-MSCASE-16P-BK", name_en="MagSafe Case iPhone 16 Pro Black", name_km="សំបក MagSafe iPhone 16 Pro ខ្មៅ", colour="Black", tracking_mode="QUANTITY", reorder_min=10, default_price_usd=Decimal("39.00"), default_cost_usd=Decimal("18.00"))
        s_cable = Sku(merchant_id=mid, model_id=m_cable.id, sku="ACC-ANK-USBC-2M", name_en="Anker 100W USB-C Braided Cable 2m", name_km="ខ្សែសាក Anker 100W 2ម៉ែត្រ", colour="Black", tracking_mode="QUANTITY", reorder_min=15, default_price_usd=Decimal("19.00"), default_cost_usd=Decimal("7.50"))
        s_part = Sku(merchant_id=mid, model_id=m_part.id, sku="PRT-OLED-IP16P", name_en="OLED Screen Assembly iPhone 16 Pro", name_km="អេក្រង់ OLED iPhone 16 Pro", tracking_mode="QUANTITY", reorder_min=4, default_price_usd=Decimal("240.00"), default_cost_usd=Decimal("145.00"))
        skus = [s_ip16_256, s_ip16_512, s_s25u_256, s_mba4, s_case, s_cable, s_part]
        db.add_all(skus)
        await db.flush()

        # Barcodes & Compatibility
        db.add_all([
            Barcode(merchant_id=mid, sku_id=s_case.id, barcode="8801643000101", package_units=1),
            Barcode(merchant_id=mid, sku_id=s_cable.id, barcode="8801643000202", package_units=1),
            Barcode(merchant_id=mid, sku_id=s_cable.id, barcode="8801643000205", package_units=5),
            Barcode(merchant_id=mid, sku_id=s_part.id, barcode="8801643000303", package_units=1),
            Compatibility(merchant_id=mid, accessory_id=s_case.id, model_id=m_ip16.id, fit_code="EXACT_FIT", note="Verified MagSafe alignment for iPhone 16 Pro"),
            Compatibility(merchant_id=mid, accessory_id=s_cable.id, model_id=m_ip16.id, fit_code="UNIVERSAL_USBC", note="USB-C PD fast charge"),
            Compatibility(merchant_id=mid, accessory_id=s_cable.id, model_id=m_s25u.id, fit_code="UNIVERSAL_USBC", note="Super Fast Charging 45W"),
        ])

        # Prices, Bundles, Promotions
        for s in skus:
            db.add(Price(merchant_id=mid, outlet_id=pp01.id, sku_id=s.id, channel="COUNTER", currency="USD", amount=s.default_price_usd))
            db.add(Price(merchant_id=mid, outlet_id=sr01.id, sku_id=s.id, channel="COUNTER", currency="USD", amount=s.default_price_usd))

        db.add(Bundle(
            merchant_id=mid, outlet_id=pp01.id, code="BND-IP16P-START",
            name_en="iPhone 16 Pro + MagSafe Case Starter Bundle",
            name_km="ឈុត iPhone 16 Pro និងសំបក MagSafe",
            contents=[{"sku_id": s_ip16_256.id, "qty": 1}, {"sku_id": s_case.id, "qty": 1}],
            amount=Decimal("1119.00"), allocation_basis="PROPORTIONAL", currency="USD",
        ))
        db.add(Promotion(
            merchant_id=mid, outlet_id=pp01.id, code="KHNY-2027",
            name="Khmer New Year Flagship Promo ($25 Off)",
            criteria={"min_subtotal": 500}, discount_type="FIXED", discount=Decimal("25.00"),
            stackable=False, starts_at=now - timedelta(days=15), ends_at=now + timedelta(days=90),
        ))

        # FX Rates
        db.add_all([
            FxRate(merchant_id=mid, source_currency="USD", target_currency="KHR", rate=Decimal("4100.0000"), effective_at=now - timedelta(days=1)),
            FxRate(merchant_id=mid, source_currency="KHR", target_currency="USD", rate=Decimal("0.0002"), effective_at=now - timedelta(days=1)),
        ])

        # 8. Suppliers, POs, Receipts
        sup1 = Supplier(merchant_id=mid, supplier_code="SUP-FALCON", trading_name="Falcon Mobile Distribution Cambodia", currency="USD", approved=True, contact_name="Sopheak Meas", phone="+855 23 900 101", email="orders@falconmobile.kh")
        sup2 = Supplier(merchant_id=mid, supplier_code="SUP-ANKER", trading_name="Mekong Tech Accessories Co.", currency="USD", approved=True, contact_name="Ratanak Touch", phone="+855 23 900 202", email="supply@mekongtech.kh")
        db.add_all([sup1, sup2])
        await db.flush()

        po1 = PurchaseOrder(
            merchant_id=mid, outlet_id=pp01.id, po_number="PO-2027-0001", supplier_id=sup1.id,
            currency="USD", ordered_lines=[{"sku": s_ip16_256.sku, "qty": 6, "unit_cost": 910.0}],
            freight_cost=Decimal("60.00"), total=Decimal("5520.00"), approved_by=users["supervisor"].id, status="APPROVED",
        )
        db.add(po1)
        await db.flush()

        rcpt1 = Receipt(
            merchant_id=mid, outlet_id=pp01.id, receipt_number="GRN-2027-0001",
            purchase_id=po1.id, supplier_id=sup1.id, delivery_ref="DLV-FALCON-8801",
            received_by=users["stock"].id, freight_cost=Decimal("60.00"), status="POSTED",
        )
        db.add(rcpt1)
        await db.flush()

        # 9. Serialized Devices (with valid Luhn IMEIs including leading zero + dual SIM + serial-only MacBook)
        device_specs = [
            ("DEV-2027-0001", s_ip16_256, loc_pp_disp, "MERCHANT", "NEW", Decimal("920.00"), "AVAILABLE", [("IMEI", "013948001234569", 1), ("IMEI", "013948001234577", 2)]),
            ("DEV-2027-0002", s_ip16_256, loc_pp_disp, "MERCHANT", "NEW", Decimal("920.00"), "AVAILABLE", [("IMEI", "356938035643809", 1), ("IMEI", "356938035643817", 2)]),
            ("DEV-2027-0003", s_ip16_512, loc_pp_disp, "MERCHANT", "NEW", Decimal("1080.00"), "AVAILABLE", [("IMEI", "354409112233445", 1)]),
            ("DEV-2027-0004", s_s25u_256, loc_pp_disp, "MERCHANT", "NEW", Decimal("940.00"), "AVAILABLE", [("IMEI", "359112233445561", 1), ("IMEI", "359112233445579", 2)]),
            ("DEV-2027-0005", s_mba4, loc_pp_disp, "MERCHANT", "NEW", Decimal("1050.00"), "AVAILABLE", [("SERIAL", "C02M4KH88101", 1)]),
            ("DEV-2027-0006", s_ip16_256, loc_pp_demo, "MERCHANT", "DEMO", Decimal("910.00"), "DEMO", [("IMEI", "358240051111110", 1)]),
            ("DEV-2027-0007", s_s25u_256, loc_sr_disp, "MERCHANT", "NEW", Decimal("940.00"), "AVAILABLE", [("IMEI", "357891002233441", 1)]),
            ("DEV-2027-0008", s_ip16_256, loc_pp_shop, "CUSTOMER", "USED_GOOD", Decimal("0.00"), "IN_REPAIR", [("IMEI", "352099001761481", 1)]),
        ]
        seeded_devices: list[Device] = []
        for ucode, sku_obj, loc_obj, owner, grade, cost, st_code, id_list in device_specs:
            d = Device(
                merchant_id=mid, outlet_id=loc_obj.outlet_id, sku_id=sku_obj.id,
                unit_code=ucode, owner_kind=owner, condition_grade=grade,
                cost=cost, currency="USD", location_id=loc_obj.id, status_code=st_code,
                resale_cleared=(owner == "MERCHANT" and st_code == "AVAILABLE"),
            )
            db.add(d)
            await db.flush()
            seeded_devices.append(d)
            for kind, val, slot in id_list:
                db.add(Identifier(merchant_id=mid, outlet_id=loc_obj.outlet_id, device_id=d.id, kind=kind, normalized_value=val, slot_no=slot, active=True, reviewed_by=users["stock"].id))
            if owner == "MERCHANT":
                db.add(Balance(merchant_id=mid, outlet_id=loc_obj.outlet_id, location_id=loc_obj.id, sku_id=sku_obj.id, device_id=d.id, on_hand=1, reserved=0, moving_avg_cost=cost))
                db.add(ReceiptLine(merchant_id=mid, outlet_id=loc_obj.outlet_id, receipt_id=rcpt1.id, sku_id=sku_obj.id, device_id=d.id, quantity=1, unit_cost=cost, landed_cost=cost, supplier_serial_ref=id_list[0][1]))
            db.add(DeviceEvent(merchant_id=mid, outlet_id=loc_obj.outlet_id, device_id=d.id, event_type="REGISTERED", source_ref=rcpt1.receipt_number, actor_id=users["stock"].id, new_state=st_code))

        # Quantity accessory & spare part balances
        db.add_all([
            Balance(merchant_id=mid, outlet_id=pp01.id, location_id=loc_pp_disp.id, sku_id=s_case.id, on_hand=42, reserved=0, moving_avg_cost=Decimal("18.0000")),
            Balance(merchant_id=mid, outlet_id=pp01.id, location_id=loc_pp_disp.id, sku_id=s_cable.id, on_hand=65, reserved=0, moving_avg_cost=Decimal("7.5000")),
            Balance(merchant_id=mid, outlet_id=pp01.id, location_id=loc_pp_shop.id, sku_id=s_part.id, on_hand=6, reserved=0, moving_avg_cost=Decimal("145.0000")),
            Balance(merchant_id=mid, outlet_id=sr01.id, location_id=loc_sr_disp.id, sku_id=s_cable.id, on_hand=8, reserved=0, moving_avg_cost=Decimal("7.5000")),
        ])

        # 10. Customers, Consents, Reservation, Deposit, Store Credit
        cust1 = Customer(merchant_id=mid, outlet_id=pp01.id, customer_no="CUS-0001", display_name="Vannak Sok", phone="012 889 101", email="vannak@example.com", locale="km")
        cust2 = Customer(merchant_id=mid, outlet_id=pp01.id, customer_no="CUS-0002", display_name="Sophea Chan", phone="077 445 202", email="sophea@example.com", locale="en")
        cust3 = Customer(merchant_id=mid, outlet_id=sr01.id, customer_no="CUS-0003", display_name="Lin Wei", phone="096 551 303", email="linwei@example.com", locale="zh")
        db.add_all([cust1, cust2, cust3])
        await db.flush()

        db.add_all([
            Consent(merchant_id=mid, outlet_id=pp01.id, customer_id=cust1.id, purpose="SERVICE_UPDATES", channel="SMS", allowed=True),
            Consent(merchant_id=mid, outlet_id=pp01.id, customer_id=cust1.id, purpose="MARKETING", channel="SMS", allowed=False),
            StoreCredit(merchant_id=mid, outlet_id=pp01.id, customer_id=cust1.id, source_ref="TRD-2027-0001", amount=Decimal("100.00"), currency="USD", remaining=Decimal("100.00"), operation_key="seed-credit-001"),
        ])

        resv1 = Reservation(merchant_id=mid, outlet_id=pp01.id, reservation_no="RES-2027-0001", customer_id=cust2.id, sku_id=s_ip16_512.id, promised_price=Decimal("1299.00"), currency="USD", expires_at=now + timedelta(days=7), status="ACTIVE")
        db.add(resv1)
        await db.flush()
        db.add(Deposit(merchant_id=mid, outlet_id=pp01.id, reservation_id=resv1.id, amount=Decimal("150.00"), currency="USD", event_ref="DEP-2027-0001", entry_type="COLLECTED"))

        # 11. Warranty Policies
        pol_ip = WarrantyPolicy(merchant_id=mid, sku_id=s_ip16_256.id, provider_type="MANUFACTURER", duration_months=12, coverage="12-month official Apple hardware warranty", version=1)
        pol_s25 = WarrantyPolicy(merchant_id=mid, sku_id=s_s25u_256.id, provider_type="MANUFACTURER", duration_months=12, coverage="12-month Samsung Cambodia warranty", version=1)
        pol_store = WarrantyPolicy(merchant_id=mid, sku_id=s_mba4.id, provider_type="STORE", duration_months=12, coverage="12-month EPMS-BMC store hardware warranty", version=1)
        db.add_all([pol_ip, pol_s25, pol_store])
        await db.flush()

        # 12. Open Shift & Historical Closed Shift + 12 Months of Realistic Sales & Balanced Journals
        sh_open = Shift(merchant_id=mid, outlet_id=pp01.id, shift_no="SHF-2027-0002", terminal_id=t_pp1.id, cashier_id=users["cashier"].id, currency="USD", opening=Decimal("200.00"), opened_at=now - timedelta(hours=3), status="OPEN")
        sh_closed = Shift(merchant_id=mid, outlet_id=pp01.id, shift_no="SHF-2027-0001", terminal_id=t_pp1.id, cashier_id=users["cashier"].id, currency="USD", opening=Decimal("200.00"), opened_at=now - timedelta(days=1, hours=8), closed_at=now - timedelta(days=1), status="CLOSED")
        db.add_all([sh_open, sh_closed])
        await db.flush()
        db.add(ShiftClosing(merchant_id=mid, outlet_id=pp01.id, shift_id=sh_closed.id, expected=Decimal("1348.00"), counted=Decimal("1348.00"), variance=Decimal("0.00"), reviewed_by=users["supervisor"].id, status="APPROVED"))

        rng = random.Random(42)
        sample_skus = [s_ip16_256, s_s25u_256, s_mba4, s_case, s_cable]
        first_sale_line_id: str | None = None
        first_sold_device_id: str | None = None

        for i in range(1, 25):
            days_ago = int((24 - i) * 14)
            sale_dt = now - timedelta(days=days_ago, hours=rng.randint(1, 8))
            inv_no = f"INV-2026-{i:04d}" if days_ago > 10 else f"INV-2027-{i:04d}"
            primary_sku = sample_skus[i % 3]
            acc_sku = s_case if i % 2 == 0 else s_cable
            disc = Decimal("20.00") if i % 3 == 0 else Decimal("0.00")
            sub = primary_sku.default_price_usd + acc_sku.default_price_usd
            tot = sub - disc
            cost_tot = primary_sku.default_cost_usd + acc_sku.default_cost_usd

            sold_dev = Device(
                merchant_id=mid, outlet_id=pp01.id if i % 3 != 0 else sr01.id,
                sku_id=primary_sku.id, unit_code=f"DEV-HIST-{i:04d}",
                owner_kind="CUSTOMER", condition_grade="NEW",
                cost=primary_sku.default_cost_usd, currency="USD",
                status_code="SOLD", resale_cleared=False,
            )
            db.add(sold_dev)
            await db.flush()
            db.add(Identifier(merchant_id=mid, outlet_id=sold_dev.outlet_id, device_id=sold_dev.id, kind="IMEI" if primary_sku.tracking_mode == "IMEI" else "SERIAL", normalized_value=f"3599000010{i:05d}", slot_no=1, active=True))

            s_rec = Sale(
                merchant_id=mid, outlet_id=sold_dev.outlet_id, invoice_number=inv_no,
                shift_id=sh_open.id if i == 24 else sh_closed.id,
                terminal_id=t_pp1.id, customer_id=cust1.id if i % 2 == 0 else cust2.id,
                cashier_id=users["cashier"].id, currency="USD",
                subtotal=sub, discount=disc, tax=Decimal("0.00"), total=tot, total_cost=cost_tot,
                outlet_snapshot={"code": "PP01", "name": "Phnom Penh Flagship"},
                status="POSTED", created_at=sale_dt, updated_at=sale_dt,
            )
            db.add(s_rec)
            await db.flush()

            sl1 = SaleLine(
                merchant_id=mid, outlet_id=sold_dev.outlet_id, sale_id=s_rec.id,
                sku_id=primary_sku.id, device_id=sold_dev.id,
                description_en=primary_sku.name_en, description_km=primary_sku.name_km,
                serial_snapshot=f"3599000010{i:05d}", quantity=1,
                unit_price=primary_sku.default_price_usd, allocated_discount=disc,
                net=primary_sku.default_price_usd - disc, cost=primary_sku.default_cost_usd,
                created_at=sale_dt, updated_at=sale_dt,
            )
            sl2 = SaleLine(
                merchant_id=mid, outlet_id=sold_dev.outlet_id, sale_id=s_rec.id,
                sku_id=acc_sku.id, description_en=acc_sku.name_en, description_km=acc_sku.name_km,
                quantity=1, unit_price=acc_sku.default_price_usd, allocated_discount=Decimal("0.00"),
                net=acc_sku.default_price_usd, cost=acc_sku.default_cost_usd,
                created_at=sale_dt, updated_at=sale_dt,
            )
            db.add_all([sl1, sl2])
            await db.flush()

            if first_sale_line_id is None:
                first_sale_line_id = sl1.id
                first_sold_device_id = sold_dev.id

            method = "KHQR" if i % 2 == 0 else "CASH"
            td = Tender(
                merchant_id=mid, outlet_id=sold_dev.outlet_id, sale_id=s_rec.id,
                method=method, currency="USD", received=tot, applied=tot,
                change_amount=Decimal("0.00"), fx_rate_snapshot=Decimal("1.0000"),
                base_applied_usd=tot, provider_ref=f"KHQR-{i:06d}" if method == "KHQR" else None,
                status="POSTED", created_at=sale_dt, updated_at=sale_dt,
            )
            db.add(td)
            if method == "CASH" and i == 24:
                db.add(CashEntry(merchant_id=mid, outlet_id=pp01.id, shift_id=sh_open.id, tender_id=td.id, signed_amount=tot, reason_code="SALE_CASH", event_ref=inv_no))

            # Balanced double-entry journal for revenue & COGS
            pdate = sale_dt.date()
            db.add_all([
                JournalEntry(merchant_id=mid, outlet_id=sold_dev.outlet_id, source_ref=inv_no, account_code="1010" if method == "CASH" else "1020", account_name="Cash on Hand" if method == "CASH" else "KHQR Clearing Bank", debit=tot, credit=Decimal("0.00"), currency="USD", posting_date=pdate, status="POSTED"),
                JournalEntry(merchant_id=mid, outlet_id=sold_dev.outlet_id, source_ref=inv_no, account_code="4010", account_name="Retail Device & Accessory Sales", debit=Decimal("0.00"), credit=tot, currency="USD", posting_date=pdate, status="POSTED"),
                JournalEntry(merchant_id=mid, outlet_id=sold_dev.outlet_id, source_ref=inv_no, account_code="5010", account_name="Cost of Goods Sold", debit=cost_tot, credit=Decimal("0.00"), currency="USD", posting_date=pdate, status="POSTED"),
                JournalEntry(merchant_id=mid, outlet_id=sold_dev.outlet_id, source_ref=inv_no, account_code="1200", account_name="Merchandise Inventory", debit=Decimal("0.00"), credit=cost_tot, currency="USD", posting_date=pdate, status="POSTED"),
            ])

            # Warranty entitlement
            ent = WarrantyEntitlement(
                merchant_id=mid, outlet_id=sold_dev.outlet_id, sale_line_id=sl1.id,
                device_id=sold_dev.id, policy_id=pol_ip.id,
                starts_on=pdate, ends_before=date(pdate.year + 1, pdate.month, min(pdate.day, 28)),
                status="ACTIVE",
            )
            db.add(ent)

        # 13. Sample Warranty Claim, Supplier Case, Repair Job, Trade-in, Transfer, Stocktake, Notifications
        await db.flush()
        first_ent = (await db.execute(select(WarrantyEntitlement).limit(1))).scalar_one_or_none()
        if first_ent and first_sold_device_id:
            w_claim = WarrantyClaim(merchant_id=mid, outlet_id=pp01.id, claim_no="CLM-2027-0001", entitlement_id=first_ent.id, device_id=first_sold_device_id, symptom_text="Intermittent FaceID sensor failure under normal use", decision_code="SUPPLIER_RMA", reviewer_id=users["service"].id, status="IN_REVIEW")
            db.add(w_claim)
            await db.flush()
            db.add(SupplierCase(merchant_id=mid, outlet_id=pp01.id, claim_id=w_claim.id, supplier_id=sup1.id, case_ref="RMA-FALCON-2027-01", original_device_id=first_sold_device_id, shipped_at=now - timedelta(days=2), status="DISPATCHED"))

        # Repair Job on customer handset DEV-2027-0008
        rep_dev = seeded_devices[-1]
        job1 = RepairJob(
            merchant_id=mid, outlet_id=pp01.id, job_no="REP-2027-0001",
            customer_id=cust1.id, device_id=rep_dev.id, technician_id=users["tech"].id,
            fault_note="Cracked OLED glass; touch unresponsive on lower quadrant",
            accessories=["SIM Tray", "Protective Case"], custody_list=["Device", "SIM Tray"],
            due_at=now + timedelta(days=2), settled=False, delivered=False, status="IN_REPAIR",
        )
        db.add(job1)
        await db.flush()
        db.add(RepairEstimate(merchant_id=mid, outlet_id=pp01.id, job_id=job1.id, revision=1, parts=Decimal("240.00"), labor=Decimal("35.00"), total=Decimal("275.00"), decision_ref="CUST-ACK-001", status="APPROVED"))
        db.add(PartIssue(merchant_id=mid, outlet_id=pp01.id, job_id=job1.id, sku_id=s_part.id, quantity=1, returned_qty=0, cost=Decimal("145.00"), source_ref="REP-2027-0001", status="ISSUED"))
        db.add(JobEvent(merchant_id=mid, outlet_id=pp01.id, job_id=job1.id, actor_id=users["service"].id, event_code="INTAKE_RECEIVED"))

        # Trade-in Intake & Appraisal
        trd_dev = Device(merchant_id=mid, outlet_id=pp01.id, sku_id=s_ip16_256.id, unit_code="DEV-TRD-0001", owner_kind="CUSTOMER", condition_grade="USED_A", cost=Decimal("0.00"), status_code="TRADE_IN_CUSTODY", resale_cleared=False)
        db.add(trd_dev)
        await db.flush()
        db.add(Identifier(merchant_id=mid, outlet_id=pp01.id, device_id=trd_dev.id, kind="IMEI", normalized_value="353918051234562", slot_no=1, active=True))
        ti1 = TradeIntake(merchant_id=mid, outlet_id=pp01.id, intake_no="TRD-2027-0002", customer_id=cust2.id, device_id=trd_dev.id, owner_statement_ref="OWN-DECL-2027-02", intake_note="Clean body, battery health 91%", status="APPRAISED")
        db.add(ti1)
        await db.flush()
        ta1 = TradeAppraisal(merchant_id=mid, outlet_id=pp01.id, intake_id=ti1.id, examiner_id=users["buyer"].id, condition_grade="GRADE_A", checklist={"screen": "PASS", "battery": "91%", "biometrics": "PASS"}, ownership_cleared=True, proposed_value=Decimal("640.00"), status="APPROVED")
        db.add(ta1)
        await db.flush()
        db.add(TradeOffer(merchant_id=mid, outlet_id=pp01.id, appraisal_id=ta1.id, amount=Decimal("640.00"), currency="USD", expires_at=now + timedelta(days=3), status="PENDING"))

        # Transfer & Stock Count
        db.add(Transfer(merchant_id=mid, outlet_id=pp01.id, transfer_number="TRF-2027-0001", origin_id=loc_pp_disp.id, target_id=loc_sr_disp.id, manifest=[{"sku": s_cable.sku, "qty": 10}], dispatched_by=users["stock"].id, dispatched_at=now - timedelta(hours=5), status="IN_TRANSIT"))
        db.add(StockCount(merchant_id=mid, outlet_id=pp01.id, count_no="CNT-2027-0001", location_id=loc_pp_disp.id, scope_type="FULL_BLIND", owner_id=users["auditor"].id, blind_mode=True, status="OPEN"))

        # Notifications & Initial Audit Event
        db.add_all([
            Notification(merchant_id=mid, outlet_id=pp01.id, severity="WARNING", title="Low Stock Alert: SR01 Anker USB-C Cable", message="Available quantity (8) is below reorder threshold (15) at Siem Reap Central.", link="/ops/balances"),
            Notification(merchant_id=mid, outlet_id=pp01.id, severity="INFO", title="In-Transit Transfer TRF-2027-0001", message="10 units dispatched from PP01 awaiting receipt at SR01.", link="/ops/transfers"),
            Notification(merchant_id=mid, outlet_id=pp01.id, severity="INFO", title="Repair Job REP-2027-0001 Estimate Approved", message="Customer accepted revision 1 ($275.00). Ready for OLED replacement.", link="/rep/workspace"),
            AuditEvent(merchant_id=mid, outlet_id=pp01.id, actor_ref="system", source_ref="EPMS-KH", event_type="SYSTEM_SEEDED", reason="Initial SRS baseline data seeded"),
        ])

        db.add(DocumentSequence(merchant_id=mid, doc_type="SALE", year=2027, last_number=24))
        await db.commit()
    finally:
        if own_session:
            await db.close()


if __name__ == "__main__":
    asyncio.run(seed_database())
    print("EPMS-BMC database seeded successfully.")
