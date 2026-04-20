import os
import smtplib
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def build_ticket_pdf(booking, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"{booking['booking_id']}_e_ticket.pdf"

    document = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        rightMargin=48,
        leftMargin=48,
        topMargin=42,
        bottomMargin=42,
    )
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Eticket-Dom-Flight", styles["Normal"]))
    story.append(Spacer(1, 0.28 * inch))
    story.append(Paragraph("<b>E-Ticket</b>", styles["Title"]))
    story.append(Paragraph(f"Booking ID - {booking['booking_id']} | User ID - {booking['user_id']}", styles["Normal"]))
    story.append(Paragraph(f"Booking Date - {booking['booking_date']}", styles["Normal"]))
    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph("<b>Itinerary and Reservation Details</b>", styles["Heading3"]))

    route_table = Table(
        [
            ["Airline", "Departure", "Arrival", "Journey", "Cabin"],
            [
                booking["airline"],
                f"{booking['source']}\nFlight {booking['flight_id']}",
                booking["destination"],
                "Non-Stop Flight\nRefundable Fare",
                "Economy",
            ],
            ["Passenger Name", "Type", "Airline PNR", "Seat", "Status"],
            [booking["user_id"], "Adult", booking["booking_id"], booking["seat_numbers"], booking["status"]],
        ],
        colWidths=[1.15 * inch, 1.35 * inch, 1.35 * inch, 1.5 * inch, 1.2 * inch],
    )
    route_table.setStyle(
        TableStyle(
            [
                ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#2d5269")),
                ("INNERGRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#adc1ca")),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#edf6fa")),
                ("BACKGROUND", (0, 2), (-1, 2), colors.HexColor("#edf6fa")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 2), (-1, 2), "Helvetica-Bold"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    story.append(route_table)
    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph("<b>Important Information</b>", styles["Heading3"]))
    story.append(
        Paragraph(
            "Please check the departure and arrival terminal with the airline before starting your trip. A printed or digital copy of this e-ticket must be presented at check-in. Carry a Government issued photo identification document for verification.",
            styles["BodyText"],
        )
    )
    story.append(Spacer(1, 0.18 * inch))
    story.append(Paragraph("<b>Cancellation & Date Change Rules</b>", styles["Heading3"]))
    story.append(
        Paragraph(
            "Cancellation or rescheduling depends on airline policy and availability. Contact customer support or the airline directly before the scheduled departure time.",
            styles["BodyText"],
        )
    )
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph(datetime.now().strftime("%A %d %B %Y %I:%M %p"), styles["Normal"]))

    document.build(story)
    return path


def send_ticket_email(receiver_email, booking, pdf_path):
    smtp_host = os.environ.get("SMTP_HOST")
    smtp_port = int(os.environ.get("SMTP_PORT", "587"))
    smtp_user = os.environ.get("SMTP_USER")
    smtp_password = os.environ.get("SMTP_PASSWORD")
    sender_email = os.environ.get("SMTP_FROM", smtp_user or "")

    if not smtp_host or not smtp_user or not smtp_password or not sender_email:
        raise RuntimeError("Email is ready, but SMTP settings are missing. Add SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, and SMTP_FROM to send real emails.")

    message = EmailMessage()
    message["Subject"] = f"E-Ticket for booking {booking['booking_id']}"
    message["From"] = sender_email
    message["To"] = receiver_email
    message.set_content(
        f"Dear passenger,\n\nYour e-ticket for booking {booking['booking_id']} is attached as a downloadable PDF.\nSeat: {booking['seat_numbers']}\n\nThank you."
    )

    data = Path(pdf_path).read_bytes()
    message.add_attachment(data, maintype="application", subtype="pdf", filename=f"{booking['booking_id']}_e_ticket.pdf")

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls()
        server.login(smtp_user, smtp_password)
        server.send_message(message)