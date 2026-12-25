import io
import json
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def create_health_report(user, record, result):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=18*mm, leftMargin=18*mm,
                            topMargin=18*mm, bottomMargin=18*mm)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="SmallNote", parent=styles["Normal"], fontSize=8, leading=11))
    story = [
        Paragraph("Smart Health Checkup System", styles["Title"]),
        Paragraph("Personal Health Checkup Report", styles["Heading2"]),
        Spacer(1, 8),
        Paragraph(f"<b>Name:</b> {user.name} &nbsp;&nbsp; <b>Email:</b> {user.email}", styles["Normal"]),
        Paragraph(f"<b>Checkup date:</b> {record.date.strftime('%d %B %Y, %I:%M %p')}", styles["Normal"]),
        Spacer(1, 10),
        Paragraph("Health measurements", styles["Heading2"])
    ]
    rows = [
        ["Measurement", "Recorded value"],
        ["Age", f"{record.age} years"],
        ["Height", f"{record.height:g} cm"],
        ["Weight", f"{record.weight:g} kg"],
        ["BMI", f"{record.bmi:.1f} — {result['bmi_category']}"],
        ["Temperature", f"{record.temperature:g} °C" if record.temperature is not None else "Not entered"],
        ["Heart rate", f"{record.heart_rate} bpm" if record.heart_rate is not None else "Not entered"],
        ["Blood pressure", f"{record.systolic_bp}/{record.diastolic_bp} mmHg" if record.systolic_bp is not None else "Not entered"]
    ]
    table = Table(rows, colWidths=[55*mm, 110*mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#e8f4f7")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.HexColor("#123b50")),
        ("GRID", (0,0), (-1,-1), .4, colors.HexColor("#cbd8df")),
        ("PADDING", (0,0), (-1,-1), 7),
        ("VALIGN", (0,0), (-1,-1), "TOP")
    ]))
    story += [table, Spacer(1, 12), Paragraph("Selected symptoms", styles["Heading2"])]
    if result["symptoms"]:
        for symptom in result["symptoms"]:
            story.append(Paragraph(f"<b>{symptom['name']}:</b> {symptom['info']}<br/><i>General suggestion:</i> {symptom['advice']}", styles["Normal"]))
            story.append(Spacer(1, 6))
    else:
        story.append(Paragraph("No symptoms selected.", styles["Normal"]))
    story += [Paragraph("Measurement notes", styles["Heading2"])]
    for note in result["measurements"]:
        story.append(Paragraph("• " + note, styles["Normal"]))
    story.append(Paragraph("General wellness suggestions", styles["Heading2"]))
    for item in result["suggestions"]:
        story.append(Paragraph("• " + item, styles["Normal"]))
    story += [Spacer(1, 12),
              Paragraph("<b>Important disclaimer:</b> This educational report is not a medical diagnosis, does not replace professional medical advice, and does not prescribe treatment. Seek urgent medical help for an emergency or severe symptoms.", styles["SmallNote"])]
    doc.build(story)
    buffer.seek(0)
    return buffer
