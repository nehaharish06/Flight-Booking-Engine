from pathlib import Path

from flight_engine import process_bookings


def write_file(path, content):
    Path(path).write_text(content, encoding="utf-8")


def create_files(tmp_path, bookings_content):
    flights_path = tmp_path / "flights.csv"
    bookings_path = tmp_path / "bookings.csv"
    output_dir = tmp_path / "outputs"
    write_file(
        flights_path,
        "flight_id,airline,source,destination,seat_capacity\nF001,AirIndia,Delhi,Mumbai,3\nF002,Indigo,Hyderabad,Bangalore,2\n",
    )
    write_file(bookings_path, bookings_content)
    return flights_path, bookings_path, output_dir


def test_invalid_flight_rejected(tmp_path):
    flights_path, bookings_path, output_dir = create_files(
        tmp_path,
        "booking_id,flight_id,user_id,seats_booked,booking_date\nB001,F999,U001,1,2024-11-01\n",
    )
    result = process_bookings(flights_path, bookings_path, output_dir)
    assert result.bookings[0]["status"] == "REJECTED"
    assert result.bookings[0]["reason"] == "Flight does not exist"


def test_negative_seats_rejected(tmp_path):
    flights_path, bookings_path, output_dir = create_files(
        tmp_path,
        "booking_id,flight_id,user_id,seats_booked,booking_date\nB001,F001,U001,-1,2024-11-01\n",
    )
    result = process_bookings(flights_path, bookings_path, output_dir)
    assert result.bookings[0]["status"] == "REJECTED"
    assert result.bookings[0]["reason"] == "Seats booked must be greater than zero"


def test_seat_allocation(tmp_path):
    flights_path, bookings_path, output_dir = create_files(
        tmp_path,
        "booking_id,flight_id,user_id,seats_booked,booking_date\nB001,F001,U001,2,2024-11-01\n",
    )
    result = process_bookings(flights_path, bookings_path, output_dir)
    assert result.bookings[0]["status"] == "CONFIRMED"
    assert result.bookings[0]["seat_numbers"] == "1A, 1B"


def test_waitlist_logic(tmp_path):
    flights_path, bookings_path, output_dir = create_files(
        tmp_path,
        "booking_id,flight_id,user_id,seats_booked,booking_date\nB001,F001,U001,4,2024-11-01\n",
    )
    result = process_bookings(flights_path, bookings_path, output_dir)
    assert result.bookings[0]["status"] == "WAITLIST"
    assert result.bookings[0]["reason"] == "Requested seats exceed availability"


def test_remaining_seats_calculation(tmp_path):
    flights_path, bookings_path, output_dir = create_files(
        tmp_path,
        "booking_id,flight_id,user_id,seats_booked,booking_date\nB001,F001,U001,2,2024-11-01\nB002,F001,U002,1,2024-11-02\n",
    )
    result = process_bookings(flights_path, bookings_path, output_dir)
    flight = next(item for item in result.flight_summary if item["flight_id"] == "F001")
    assert flight["remaining_seats"] == "0"
    assert result.bookings[1]["seat_numbers"] == "1C"