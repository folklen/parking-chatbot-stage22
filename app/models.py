
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class ReservationData:
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    car_number: Optional[str] = None
    reservation_start: Optional[str] = None
    reservation_end: Optional[str] = None

    def is_complete(self) -> bool:
        return all(
            [
                self.first_name,
                self.last_name,
                self.car_number,
                self.reservation_start,
                self.reservation_end,
            ]
        )


@dataclass
class AdminRequest:
    request_id: int
    reservation_id: int
    channel: str
    message: str
    status: str = "PENDING"


@dataclass
class ChatState:
    user_message: str
    intent: str = "info"
    retrieved_context: List[str] = field(default_factory=list)
    answer: str = ""
    safety_blocked: bool = False
    missing_fields: List[str] = field(default_factory=list)
    reservation: ReservationData = field(default_factory=ReservationData)
    requires_human_confirmation: bool = False
    reservation_id: Optional[int] = None
    admin_request_id: Optional[int] = None
    admin_status: Optional[str] = None
