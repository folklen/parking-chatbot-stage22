
from app.models import ReservationData
from app.sqlite_store import ParkingSQLiteStore


def test_sqlite_store_seeds_default_data(tmp_path):
    db_path = tmp_path / "parking.db"
    store = ParkingSQLiteStore(str(db_path))
    assert store.get_setting("working_hours") == "Every day from 06:00 to 23:00."
    assert store.get_available_space_count() == 6


def test_sqlite_store_saves_reservation(tmp_path):
    db_path = tmp_path / "parking.db"
    store = ParkingSQLiteStore(str(db_path))
    reservation = ReservationData(
        first_name="Jane",
        last_name="Doe",
        car_number="AA1234BB",
        reservation_start="2026-02-20 10:00",
        reservation_end="2026-02-20 18:00",
    )
    reservation_id = store.save_reservation(reservation)
    assert reservation_id >= 1
    assert store.get_reservation(reservation_id)["status"] == "PENDING_ADMIN_CONFIRMATION"


def test_sqlite_store_creates_and_resolves_admin_request(tmp_path):
    db_path = tmp_path / "parking.db"
    store = ParkingSQLiteStore(str(db_path))
    reservation = ReservationData(
        first_name="Jane",
        last_name="Doe",
        car_number="AA1234BB",
        reservation_start="2026-02-20 10:00",
        reservation_end="2026-02-20 18:00",
    )
    reservation_id = store.save_reservation(reservation)
    request_id = store.create_admin_request(reservation_id, "rest_api", "Please review")
    store.resolve_admin_request(request_id, "APPROVED", "approved by admin")

    request = store.get_admin_request(request_id)
    assert request["status"] == "APPROVED"
    assert store.get_reservation(reservation_id)["status"] == "APPROVED"
