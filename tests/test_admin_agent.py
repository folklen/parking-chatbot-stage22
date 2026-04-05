
from app.admin_agent import AdministratorAgentService
from app.models import ReservationData
from app.sqlite_store import ParkingSQLiteStore


def build_reservation():
    return ReservationData(
        first_name="Jane",
        last_name="Doe",
        car_number="AA1234BB",
        reservation_start="2026-02-20 10:00",
        reservation_end="2026-02-20 18:00",
    )


def test_admin_request_is_created_for_completed_reservation(tmp_path):
    store = ParkingSQLiteStore(str(tmp_path / "parking.db"))
    agent = AdministratorAgentService(store)
    reservation_id = store.save_reservation(build_reservation())

    request = agent.create_request(reservation_id, build_reservation())

    saved = store.get_admin_request(request.request_id)
    assert saved is not None
    assert saved["reservation_id"] == reservation_id
    assert saved["status"] == "PENDING"


def test_admin_response_updates_request_and_reservation_status(tmp_path):
    store = ParkingSQLiteStore(str(tmp_path / "parking.db"))
    agent = AdministratorAgentService(store)
    reservation_id = store.save_reservation(build_reservation())
    request = agent.create_request(reservation_id, build_reservation())

    status = agent.apply_admin_response(request.request_id, "REFUSE - no EV slots left")

    updated_request = store.get_admin_request(request.request_id)
    updated_reservation = store.get_reservation(reservation_id)
    assert status == "REFUSED"
    assert updated_request["status"] == "REFUSED"
    assert updated_reservation["status"] == "REFUSED"
