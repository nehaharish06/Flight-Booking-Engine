import os
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, send_file, url_for

from flight_engine import DATA_BOOKINGS, DATA_FLIGHTS, OUTPUT_DIR, process_bookings
from ticket_service import build_ticket_pdf, send_ticket_email

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "flight-booking-dev-secret")


def get_processed_data():
    return process_bookings(DATA_FLIGHTS, DATA_BOOKINGS, OUTPUT_DIR)


@app.route("/")
def index():
    result = get_processed_data()
    confirmed = [booking for booking in result.bookings if booking["status"] == "CONFIRMED"]
    return render_template(
        "index.html",
        bookings=result.bookings,
        flights=result.flight_summary,
        confirmed=confirmed,
        reports=result.report_paths,
        email_ready=bool(os.environ.get("SMTP_HOST")),
    )


@app.route("/process", methods=["POST"])
def process_reports():
    get_processed_data()
    flash("Booking reports generated successfully.")
    return redirect(url_for("index"))


@app.route("/download/<report_name>")
def download_report(report_name):
    allowed = {"booking_status_report.csv", "flight_seat_summary.csv"}
    if report_name not in allowed:
        flash("Report not found.")
        return redirect(url_for("index"))

    path = OUTPUT_DIR / report_name
    if not path.exists():
        get_processed_data()

    return send_file(path, as_attachment=True, download_name=report_name)


@app.route("/ticket/<booking_id>")
def download_ticket(booking_id):
    result = get_processed_data()
    booking = next((item for item in result.bookings if item["booking_id"] == booking_id), None)
    if not booking or booking["status"] != "CONFIRMED":
        flash("Only confirmed bookings can generate e-tickets.")
        return redirect(url_for("index"))

    pdf_path = build_ticket_pdf(booking, Path("tickets"))
    return send_file(pdf_path, as_attachment=True, download_name=f"{booking_id}_e_ticket.pdf")


@app.route("/send-ticket", methods=["POST"])
def send_ticket():
    booking_id = request.form.get("booking_id", "").strip()
    receiver_email = request.form.get("receiver_email", "").strip()

    if not booking_id or not receiver_email:
        flash("Please choose a booking and enter the receiver email.")
        return redirect(url_for("index"))

    result = get_processed_data()
    booking = next((item for item in result.bookings if item["booking_id"] == booking_id), None)
    if not booking or booking["status"] != "CONFIRMED":
        flash("Only confirmed bookings can be emailed.")
        return redirect(url_for("index"))

    pdf_path = build_ticket_pdf(booking, Path("tickets"))
    try:
        send_ticket_email(receiver_email, booking, pdf_path)
        flash(f"E-ticket PDF sent to {receiver_email}.")
    except RuntimeError as exc:
        flash(str(exc))

    return redirect(url_for("index"))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False)
