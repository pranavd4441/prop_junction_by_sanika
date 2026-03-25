import os
from django.conf import settings
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import HRFlowable


def generate_risk_pdf(report):

    file_path = os.path.join(
        settings.MEDIA_ROOT,
        f"reports/risk_report_{report.id}.pdf"
    )

    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    doc = SimpleDocTemplate(file_path)
    elements = []

    styles = getSampleStyleSheet()

    # Custom Styles
    header_style = styles["Heading1"]
    normal_style = styles["Normal"]

    # ================= HEADER =================
    elements.append(Paragraph("PROPINTEL", header_style))
    elements.append(Paragraph("Property Legal Risk Assessment Report", styles["Heading2"]))
    elements.append(HRFlowable(width="100%", thickness=1))
    elements.append(Spacer(1, 0.3 * inch))

    elements.append(Paragraph(f"<b>Report ID:</b> {report.id}", normal_style))
    elements.append(Paragraph(f"<b>Generated On:</b> {report.created_at}", normal_style))
    elements.append(Paragraph(f"<b>Property ID:</b> {report.property.id}", normal_style))
    elements.append(Spacer(1, 0.3 * inch))

    # ================= PROPERTY DETAILS =================
    elements.append(Paragraph("<b>Property Details</b>", styles["Heading3"]))
    elements.append(Paragraph(f"Village: {report.property.village}", normal_style))
    elements.append(Paragraph(f"Survey No: {report.property.survey_no}", normal_style))
    elements.append(Spacer(1, 0.3 * inch))

    # ================= RISK SUMMARY =================
    elements.append(Paragraph("<b>Risk Summary</b>", styles["Heading3"]))
    elements.append(Paragraph(f"Risk Score: {report.risk_score} / 100", normal_style))
    elements.append(Paragraph(f"Risk Level: {report.risk_level}", normal_style))
    elements.append(Spacer(1, 0.3 * inch))

    # ================= RISK FACTORS =================
    elements.append(Paragraph("<b>Identified Risk Factors</b>", styles["Heading3"]))

    risk_list = []
    for factor in report.risk_factors:
        risk_list.append(ListItem(Paragraph(factor, normal_style)))

    elements.append(ListFlowable(risk_list, bulletType="bullet"))
    elements.append(Spacer(1, 0.3 * inch))

    # ================= RECOMMENDED DOCUMENTS =================
    elements.append(Paragraph("<b>Documents Required to Mitigate Risks</b>", styles["Heading3"]))

    for key, docs in report.recommended_documents.items():
        elements.append(Paragraph(f"<b>{key}</b>", normal_style))
        doc_list = []
        for doc_item in docs:
            doc_list.append(ListItem(Paragraph(doc_item, normal_style)))
        elements.append(ListFlowable(doc_list, bulletType="bullet"))
        elements.append(Spacer(1, 0.2 * inch))

    # ================= DISCLAIMER =================
    elements.append(Spacer(1, 0.3 * inch))
    elements.append(HRFlowable(width="100%", thickness=1))
    elements.append(Spacer(1, 0.2 * inch))

    elements.append(Paragraph("<b>Disclaimer</b>", styles["Heading3"]))
    elements.append(Paragraph(
        "This report is generated based on structured 7/12 records. "
        "It is an automated legal risk assessment tool and should not "
        "replace professional legal consultation.",
        normal_style
    ))

    elements.append(Spacer(1, 0.5 * inch))
    elements.append(Paragraph("© 2026 PropIntel – Legal Intelligence for Land Buyers", normal_style))

    doc.build(elements)

    report.pdf_file = f"reports/risk_report_{report.id}.pdf"
    report.save()

    return report.pdf_file.url