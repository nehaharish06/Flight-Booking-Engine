import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

DATA_FLIGHTS = Path("attached_assets/flights_1776678323447.csv")
DATA_BOOKINGS = Path("attached_assets/flight_bookings_1776678323446.csv")
OUTPUT_DIR = Path("outputs")

SEAT_LETTERS = ("A", "B", "C", "D", "E", "F")


@dataclass
class BookingProcessResult:
    bookings: list[dict]
    flight_summary: list[dict]
    report_paths: dict[str, Path]


def read_csv_rows(path):
    with Path(path).open(newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def is_valid_date(value):
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def seat_label(index):
    row = (index // len(SEAT_LETTERS)) + 1
    letter = SEAT_LETTERS[index % len(SEAT_LETTERS)]
    return f"{row}{letter}"


def allocate_seats(start_index, count):
    return [seat_label(index) for index in range(start_index, start_index + count)]


def process_bookings(flights_path=DATA_FLIGHTS, bookings_path=DATA_BOOKINGS, output_dir=OUTPUT_DIR):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    flights = {row["flight_id"]: row for row in read_csv_rows(flights_path)}
    bookings = read_csv_rows(bookings_path)
    used_seats = {flight_id: 0 for flight_id in flights}
    processed = []

    for row in bookings:
        booking = dict(row)
        flight = flights.get(booking.get("flight_id", ""))
        booking["airline"] = ""
        booking["source"] = ""
        booking["destination"] = ""
        booking["seat_capacity"] = ""
        booking["available_before_booking"] = ""
        booking["remaining_seats"] = ""
        booking["seat_numbers"] = ""
        booking["status"] = "REJECTED"
        booking["reason"] = ""

        if not flight:
            booking["reason"] = "Flight does not exist"
            processed.append(booking)
            continue

        booking["airline"] = flight["airline"]
        booking["source"] = flight["source"]
        booking["destination"] = flight["destination"]
        booking["seat_capacity"] = flight["seat_capacity"]

        try:
            seats_booked = int(booking["seats_booked"])
        except ValueError:
            booking["reason"] = "Seats booked must be a number"
            processed.append(booking)
            continue

        if seats_booked <= 0:
            booking["reason"] = "Seats booked must be greater than zero"
            processed.append(booking)
            continue

        if not is_valid_date(booking["booking_date"]):
            booking["reason"] = "Booking date is invalid"
            processed.append(booking)
            continue

        capacity = int(flight["seat_capacity"])
        available = capacity - used_seats[booking["flight_id"]]
        booking["available_before_booking"] = str(available)

        if seats_booked <= available:
            seats = allocate_seats(used_seats[booking["flight_id"]], seats_booked)
            used_seats[booking["flight_id"]] += seats_booked
            booking["status"] = "CONFIRMED"
            booking["reason"] = "Seats confirmed"
            booking["seat_numbers"] = ", ".join(seats)
            booking["remaining_seats"] = str(capacity - used_seats[booking["flight_id"]])
        else:
            booking["status"] = "WAITLIST"
            booking["reason"] = "Requested seats exceed availability"
            booking["remaining_seats"] = str(available)

        processed.append(booking)

    flight_summary = []
    for flight_id, flight in flights.items():
        capacity = int(flight["seat_capacity"])
        confirmed = used_seats[flight_id]
        waitlisted = sum(
            int(item["seats_booked"])
            for item in processed
            if item["flight_id"] == flight_id and item["status"] == "WAITLIST"
        )
        flight_summary.append(
            {
                "flight_id": flight_id,
                "airline": flight["airline"],
                "source": flight["source"],
                "destination": flight["destination"],
                "seat_capacity": str(capacity),
                "confirmed_seats": str(confirmed),
                "waitlisted_seats": str(waitlisted),
                "remaining_seats": str(capacity - confirmed),
            }
        )

    booking_report = output_dir / "booking_status_report.csv"
    summary_report = output_dir / "flight_seat_summary.csv"
    write_csv(booking_report, processed)
    write_csv(summary_report, flight_summary)

    return BookingProcessResult(
        bookings=processed,
        flight_summary=flight_summary,
        report_paths={
            "booking_status_report.csv": booking_report,
            "flight_seat_summary.csv": summary_report,
        },
    )


def write_csv(path, rows):
    if not rows:
        return

    with Path(path).open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)