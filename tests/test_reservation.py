from app.models import ReservationData
from app.reservation import ReservationService


def test_missing_fields_are_detected_in_order():
    service = ReservationService()
    missing = service.missing_fields(ReservationData(first_name="John"))
    assert missing[0] == "last_name"
    assert "car_number" in missing


def test_plate_validation_accepts_expected_format():
    service = ReservationService()
    assert service.validate_plate("AA1234BB") is True
    assert service.validate_plate("bad plate!") is False
