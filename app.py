from flask import Flask, render_template, request, send_file, jsonify
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime
import json

app = Flask(__name__, static_folder="static", template_folder="templates")

def D(v):
    try:
        return Decimal(str(v))
    except Exception:
        return Decimal("0")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/generate_pdf", methods=["POST"])
def generate_pdf():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=18)
    styles = getSampleStyleSheet()
    elements = []

    HEADER_BLUE = colors.HexColor("#1F6FEB")
    LIGHT_BLUE = colors.HexColor("#E8F0FF")
    DARK_TEXT = colors.HexColor("#1A1A1A")

    header_style = ParagraphStyle("header", parent=styles["Normal"], fontSize=14, leading=16, textColor=DARK_TEXT)
    sub_style = ParagraphStyle("sub", parent=styles["Normal"], fontSize=9, leading=12, textColor=DARK_TEXT)
    tagline_style = ParagraphStyle("tag", parent=styles["Italic"], fontSize=9, leading=12, textColor=DARK_TEXT)

    elements.append(Spacer(1, 6))
    elements.append(Paragraph(f'<para align="center"><font size=16 color="#FFFFFF"><b>JS INDUSTRY UPVC & ALUMINUM</b></font></para>',
                              ParagraphStyle('hb', backColor=HEADER_BLUE, alignment=1, leading=18)))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph("Prop: Shaik Haseeb Pasha", sub_style))
    elements.append(Paragraph("GSTIN: 29GWQPP8560J1ZD", sub_style))
    elements.append(Paragraph("Shop No. 3, Backside Soham Electronics, 505, 2nd Main Road, Basavakalyan, Dist. Bidar, Karnataka - 585327", sub_style))
    elements.append(Spacer(1, 8))
    elements.append(Paragraph('<para alignment="left"><b>Where Quality Meets Innovation</b></para>', tagline_style))
    elements.append(Spacer(1, 12))

    invoice_no = data.get("invoice_no", "")
    date = data.get("date", "")
    customer = data.get("customer", "")
    floor = data.get("floor", "")

    info_table = [
        ["Invoice No:", invoice_no, "Date:", date],
        ["Customer:", customer, "", ""]
    ]
    t = Table(info_table, colWidths=[70, 200, 40, 120])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), LIGHT_BLUE),
        ("BOX", (0,0), (-1,-1), 0.25, colors.grey),
        ("INNERGRID", (0,0), (-1,-1), 0.25, colors.grey),
        ("ALIGN", (0,0), (-1,-1), "LEFT"),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 8))
    elements.append(Paragraph(f"<b>Floor:</b> {floor}", sub_style))
    elements.append(Spacer(1, 8))

    items = data.get("items", [])
    table_data = [["Sr.", "W(ft)", "H(ft)", "SFT/Unit", "Qty", "Total SFT", "Rate ₹", "Amount ₹", "GST %", "GST ₹", "Total ₹"]]
    for i, it in enumerate(items, start=1):
        table_data.append([
            str(i),
            it.get("width", ""),
            it.get("height", ""),
            it.get("sft_unit", ""),
            it.get("qty", ""),
            it.get("total_sft", ""),
            it.get("rate", ""),
            it.get("amount", ""),
            it.get("gst", ""),
            it.get("gst_amount", ""),
            it.get("total", "")
        ])

    grand = data.get("grand_total", "")
    table_data.append(["", "", "", "", "", "", "", "", "Grand Total", "", grand])

    col_widths = [28, 40, 40, 60, 36, 60, 50, 64, 44, 56, 64]
    table = Table(table_data, colWidths=col_widths, repeatRows=1)
    table_style = TableStyle([
        ("BACKGROUND", (0,0), (-1,0), HEADER_BLUE),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("GRID", (0,0), (-1,-1), 0.25, colors.grey),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("SPAN", (-3, -1), (-2, -1)),
        ("ALIGN", (-1, -1), (-1, -1), "RIGHT"),
    ])
    for ridx in range(1, len(table_data)):
        if ridx % 2 == 1:
            table_style.add("BACKGROUND", (0, ridx), (-1, ridx), colors.whitesmoke)
    table.setStyle(table_style)
    elements.append(table)
    elements.append(Spacer(1, 18))

    elements.append(Spacer(1, 12))
    elements.append(Paragraph("<para alignment='right'><b>Authorized Signature</b></para>", sub_style))
    elements.append(Spacer(1, 18))

    elements.append(Paragraph('<para alignment="center"><i>Thank you for choosing JS Industry. We look forward to serving you again!</i></para>', sub_style))

    doc.build(elements)

    buf.seek(0)
    filename = f"Invoice_{invoice_no or datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
    return send_file(buf, as_attachment=True, download_name=filename, mimetype="application/pdf")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
