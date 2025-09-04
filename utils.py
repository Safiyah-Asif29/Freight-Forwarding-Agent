import streamlit as st
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

def save_quotes_to_pdf(rates, shipment_details, filename: str = "shipment_quotes.pdf") -> str:
    """Generate a PDF with all carrier quotes, highlighting the selected shipping line."""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()

    elements.append(Paragraph("Shipment Quotes", styles["Title"]))
    elements.append(Spacer(1, 12))

    # Shipment details summary
    details = [
        f"<b>Origin:</b> {shipment_details['origin']}, {shipment_details['origin_country']} {shipment_details['origin_postal']}",
        f"<b>Destination:</b> {shipment_details['destination']}, {shipment_details['destination_country']} {shipment_details['destination_postal']}",
        f"<b>Weight:</b> {shipment_details['weight']} kg",
        f"<b>Dimensions:</b> {shipment_details['length']} x {shipment_details['width']} x {shipment_details['height']} cm",
        f"<b>Commodity:</b> {shipment_details['commodity']}",
        f"<b>Shipment Type:</b> {shipment_details['shipment_type']}",
        f"<b>Fragile:</b> {shipment_details['fragile']}",
        f"<b>Selected Shipping Line:</b> {shipment_details['shipping_line']}",
        f"<b>Currency:</b> {shipment_details['currency']}",
    ]
    for line in details:
        elements.append(Paragraph(line, styles['Normal']))
    elements.append(Spacer(1, 12))

    # All quotes
    data = [["Service", "Amount", "Currency", "Status"]]
    for r in rates:
        status = "✅ Selected" if shipment_details['shipping_line'].lower() in r['service'].lower() else ""
        data.append([r.get("service", "N/A"), str(r.get("amount", "N/A")), r.get("currency", "N/A"), status])

    table = Table(data)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
    ]))
    elements.append(table)

    elements.append(Spacer(1, 12))
    elements.append(Paragraph("Note: You can change your selected shipping line before booking.", styles['Italic']))

    doc.build(elements)
    return filename


def save_booking_confirmation_pdf(shipment_details, selected_rate, tracking_number, filename: str = "booking_confirmation.pdf") -> str:
    """Generate a PDF confirming the booking with selected line final rate and tracking number."""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()

    elements.append(Paragraph("Booking Confirmation", styles["Title"]))
    elements.append(Spacer(1, 12))

    details = [
        f"<b>Origin:</b> {shipment_details['origin']}, {shipment_details['origin_country']} {shipment_details['origin_postal']}",
        f"<b>Destination:</b> {shipment_details['destination']}, {shipment_details['destination_country']} {shipment_details['destination_postal']}",
        f"<b>Weight:</b> {shipment_details['weight']} kg",
        f"<b>Dimensions:</b> {shipment_details['length']} x {shipment_details['width']} x {shipment_details['height']} cm",
        f"<b>Commodity:</b> {shipment_details['commodity']}",
        f"<b>Shipment Type:</b> {shipment_details['shipment_type']}",
        f"<b>Fragile:</b> {shipment_details['fragile']}",
        f"<b>Shipping Line:</b> {selected_rate['service']}",
        f"<b>Final Cost:</b> {selected_rate['amount']} {shipment_details['currency']}",
        f"<b>Tracking Number:</b> {tracking_number}", 
    ]
    for line in details:
        elements.append(Paragraph(line, styles['Normal']))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph("✅ Booking Confirmed – Your shipment has been successfully booked.", styles['Normal']))

    doc.build(elements)
    return filename