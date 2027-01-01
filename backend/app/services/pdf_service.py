from datetime import datetime, timezone
import os
from typing import Any
from fpdf import FPDF


LABELS = {
    "en": {
        "receipt": "SALES RECEIPT",
        "warranty": "WARRANTY CERTIFICATE",
        "repair": "REPAIR ACKNOWLEDGMENT",
        "report": "OPERATIONAL REPORT",
        "invoice_no": "Invoice No",
        "date": "Date",
        "outlet": "Outlet",
        "cashier": "Cashier",
        "customer": "Customer",
        "item": "Item / Description",
        "serial": "Serial / IMEI",
        "qty": "Qty",
        "price": "Price",
        "net": "Net",
        "subtotal": "Subtotal",
        "discount": "Discount",
        "tax": "Tax",
        "total": "Total",
        "thank_you": "Thank you for shopping with EPMS-BMC Electronics & Phone Shop.",
        "reprint": "AUTHORIZED COPY",
    },
    "km": {
        "receipt": "វិក្កយបត្រលក់ (SALES RECEIPT)",
        "warranty": "លិខិតធានា (WARRANTY CERTIFICATE)",
        "repair": "លិខិតទទួលជួសជុល (REPAIR ACKNOWLEDGMENT)",
        "report": "របាយការណ៍ប្រតិបត្តិការ (OPERATIONAL REPORT)",
        "invoice_no": "លេខវិក្កយបត្រ",
        "date": "កាលបរិច្ឆេទ",
        "outlet": "សាខា",
        "cashier": "អ្នកគិតលុយ",
        "customer": "អតិថិជន",
        "item": "ទំនិញ",
        "serial": "លេខស៊េរី / IMEI",
        "qty": "ចំនួន",
        "price": "តម្លៃ",
        "net": "សរុប",
        "subtotal": "សរុបរង",
        "discount": "បញ្ចុះតម្លៃ",
        "tax": "ពន្ធ",
        "total": "សរុបទាំងអស់",
        "thank_you": "សូមអរគុណសម្រាប់ការទិញទំនិញនៅ EPMS-BMC។",
        "reprint": "ច្បាប់ចម្លងផ្លូវការ",
    },
    "zh": {
        "receipt": "销售收据 (SALES RECEIPT)",
        "warranty": "保修凭证 (WARRANTY CERTIFICATE)",
        "repair": "维修受理单 (REPAIR ACKNOWLEDGMENT)",
        "report": "运营报表 (OPERATIONAL REPORT)",
        "invoice_no": "发票编号",
        "date": "日期",
        "outlet": "门店",
        "cashier": "收银员",
        "customer": "客户",
        "item": "商品",
        "serial": "序列号 / IMEI",
        "qty": "数量",
        "price": "单价",
        "net": "小计",
        "subtotal": "商品合计",
        "discount": "折扣",
        "tax": "税额",
        "total": "实付总额",
        "thank_you": "感谢光临 EPMS-BMC 电子与手机专卖店。",
        "reprint": "授权副本",
    },
}


def _configure_unicode_font(pdf: FPDF, locale: str) -> str:
    """Load Khmer or CJK TrueType font when installed in container, else safe Helvetica."""
    candidates: list[str] = []
    if locale == "km":
        candidates = [
            "/usr/share/fonts/truetype/khmeros/KhmerOS.ttf",
            "/usr/share/fonts/truetype/khmeros/KhmerOSsys.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansKhmer-Regular.ttf",
        ]
    elif locale == "zh":
        candidates = [
            "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        ]
    else:
        candidates = [
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]

    for path in candidates:
        if os.path.exists(path):
            try:
                pdf.add_font("UniFont", "", path, uni=True)
                pdf.set_font("UniFont", size=10)
                return "UniFont"
            except Exception:
                continue
    pdf.set_font("Helvetica", size=10)
    return "Helvetica"


def _safe_text(text: Any, font_name: str) -> str:
    s = str(text if text is not None else "")
    if font_name == "Helvetica":
        return s.encode("latin-1", "replace").decode("latin-1")
    return s


def build_receipt_pdf(
    sale_data: dict[str, Any],
    lines: list[dict[str, Any]],
    tenders: list[dict[str, Any]],
    locale: str = "en",
    is_reprint: bool = False,
) -> bytes:
    loc = locale if locale in LABELS else "en"
    t = LABELS[loc]
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.add_page()
    font = _configure_unicode_font(pdf, loc)

    pdf.set_font(font, size=14)
    pdf.cell(0, 9, _safe_text("EPMS-BMC Electronics & Phone Shop", font), ln=1, align="C")
    pdf.set_font(font, size=11)
    title = f"{t['receipt']} {'[' + t['reprint'] + ']' if is_reprint else ''}"
    pdf.cell(0, 7, _safe_text(title.strip(), font), ln=1, align="C")
    pdf.ln(3)

    pdf.set_font(font, size=9)
    pdf.cell(95, 6, _safe_text(f"{t['invoice_no']}: {sale_data.get('invoice_number', '')}", font))
    pdf.cell(95, 6, _safe_text(f"{t['date']}: {sale_data.get('created_at', datetime.now(timezone.utc).isoformat())[:19]}", font), ln=1)
    pdf.cell(95, 6, _safe_text(f"{t['outlet']}: {sale_data.get('outlet_name', 'Phnom Penh Main')}", font))
    pdf.cell(95, 6, _safe_text(f"{t['customer']}: {sale_data.get('customer_name', 'Walk-in')}", font), ln=1)
    pdf.ln(3)

    # Table header
    pdf.set_fill_color(240, 244, 248)
    pdf.cell(76, 7, _safe_text(t["item"], font), border=1, fill=True)
    pdf.cell(44, 7, _safe_text(t["serial"], font), border=1, fill=True)
    pdf.cell(16, 7, _safe_text(t["qty"], font), border=1, align="R", fill=True)
    pdf.cell(27, 7, _safe_text(t["price"], font), border=1, align="R", fill=True)
    pdf.cell(27, 7, _safe_text(t["net"], font), border=1, align="R", fill=True, ln=1)

    for ln_item in lines:
        desc = ln_item.get("description_km") if loc == "km" and ln_item.get("description_km") else ln_item.get("description_en", "")
        pdf.cell(76, 7, _safe_text(desc[:42], font), border=1)
        pdf.cell(44, 7, _safe_text(ln_item.get("serial_snapshot") or "-", font), border=1)
        pdf.cell(16, 7, _safe_text(ln_item.get("quantity", 1), font), border=1, align="R")
        pdf.cell(27, 7, _safe_text(f"${float(ln_item.get('unit_price', 0)):,.2f}", font), border=1, align="R")
        pdf.cell(27, 7, _safe_text(f"${float(ln_item.get('net', 0)):,.2f}", font), border=1, align="R", ln=1)

    pdf.ln(4)
    pdf.cell(136, 6, "")
    pdf.cell(27, 6, _safe_text(t["subtotal"], font), align="R")
    pdf.cell(27, 6, _safe_text(f"${float(sale_data.get('subtotal', 0)):,.2f}", font), align="R", ln=1)

    pdf.cell(136, 6, "")
    pdf.cell(27, 6, _safe_text(t["discount"], font), align="R")
    pdf.cell(27, 6, _safe_text(f"-${float(sale_data.get('discount', 0)):,.2f}", font), align="R", ln=1)

    pdf.cell(136, 6, "")
    pdf.cell(27, 6, _safe_text(t["tax"], font), align="R")
    pdf.cell(27, 6, _safe_text(f"${float(sale_data.get('tax', 0)):,.2f}", font), align="R", ln=1)

    pdf.set_font(font, size=11)
    pdf.cell(136, 8, "")
    pdf.cell(27, 8, _safe_text(t["total"], font), align="R")
    pdf.cell(27, 8, _safe_text(f"${float(sale_data.get('total', 0)):,.2f}", font), align="R", ln=1)

    if tenders:
        pdf.ln(3)
        pdf.set_font(font, size=9)
        for td in tenders:
            line_txt = (
                f"Tender: {td.get('method')} ({td.get('currency')}) | "
                f"Received: {float(td.get('received', 0)):,.2f} | "
                f"Applied: {float(td.get('applied', 0)):,.2f} | "
                f"Change: {float(td.get('change_amount', 0)):,.2f}"
            )
            pdf.cell(0, 6, _safe_text(line_txt, font), ln=1)

    pdf.ln(6)
    pdf.set_font(font, size=9)
    pdf.cell(0, 6, _safe_text(t["thank_you"], font), ln=1, align="C")
    return bytes(pdf.output())


def build_report_pdf(
    report_code: str,
    title: str,
    columns: list[str],
    rows: list[dict[str, Any]],
    locale: str = "en",
) -> bytes:
    loc = locale if locale in LABELS else "en"
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.add_page()
    font = _configure_unicode_font(pdf, loc)

    pdf.set_font(font, size=13)
    pdf.cell(0, 8, _safe_text(f"EPMS-BMC — {report_code}: {title}", font), ln=1)
    pdf.set_font(font, size=8)
    pdf.cell(0, 5, _safe_text(f"Generated UTC: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} | Rows: {len(rows)}", font), ln=1)
    pdf.ln(2)

    if not columns:
        pdf.cell(0, 8, "No columns", ln=1)
        return bytes(pdf.output())

    usable_w = 277.0
    col_w = usable_w / max(1, len(columns))

    pdf.set_fill_color(235, 240, 246)
    for col in columns:
        pdf.cell(col_w, 7, _safe_text(col.replace("_", " ").title()[:22], font), border=1, fill=True)
    pdf.ln()

    for row in rows[:200]:
        for col in columns:
            val = row.get(col, "")
            pdf.cell(col_w, 6, _safe_text(str(val)[:26], font), border=1)
        pdf.ln()

    return bytes(pdf.output())
