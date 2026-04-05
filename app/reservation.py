import re
from typing import Dict, List

from app.models import ReservationData


FIELD_QUESTIONS: Dict[str, str] = {
    "first_name": "Please provide your first name.",
    "last_name": "Please provide your last name.",
    "car_number": "Please provide your car number / plate.",
    "reservation_start": "Please provide the reservation start date and time.",
    "reservation_end": "Please provide the reservation end date and time.",
}


class ReservationService:
    def validate_plate(self, plate: str) -> bool:
        return bool(re.fullmatch(r"[A-Z0-9-]{5,10}", plate.upper()))

    def missing_fields(self, data: ReservationData) -> List[str]:
        missing = []
        for field_name in FIELD_QUESTIONS:
            if not getattr(data, field_name):
                missing.append(field_name)
        return missing

    def next_question(self, data: ReservationData) -> str:
        missing = self.missing_fields(data)
        return FIELD_QUESTIONS[missing[0]] if missing else "All reservation details are collected."
