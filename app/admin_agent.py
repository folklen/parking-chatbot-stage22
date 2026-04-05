
from __future__ import annotations

import re

from langchain_core.prompts import PromptTemplate

from app.models import AdminRequest, ReservationData
from app.sqlite_store import ParkingSQLiteStore


ADMIN_MESSAGE_TEMPLATE = PromptTemplate.from_template(
    """
You are the parking administrator assistant.
Prepare a concise reservation approval request for a human administrator.

Reservation ID: {reservation_id}
Customer: {first_name} {last_name}
Car number: {car_number}
Period: {reservation_start} -> {reservation_end}
Available spaces right now: {available_spaces}

Ask the administrator to answer with APPROVE or REFUSE plus a short reason.
""".strip()
)


class AdministratorAgentService:
    """Second agent responsible for escalation to the human administrator."""

    def __init__(self, sqlite_store: ParkingSQLiteStore, channel: str = "rest_api"):
        self.sqlite_store = sqlite_store
        self.channel = channel

    def create_request(self, reservation_id: int, reservation: ReservationData) -> AdminRequest:
        message = ADMIN_MESSAGE_TEMPLATE.format(
            reservation_id=reservation_id,
            first_name=reservation.first_name,
            last_name=reservation.last_name,
            car_number=reservation.car_number,
            reservation_start=reservation.reservation_start,
            reservation_end=reservation.reservation_end,
            available_spaces=self.sqlite_store.get_available_space_count(),
        )
        request_id = self.sqlite_store.create_admin_request(
            reservation_id=reservation_id,
            channel=self.channel,
            message=message,
        )
        return AdminRequest(
            request_id=request_id,
            reservation_id=reservation_id,
            channel=self.channel,
            message=message,
            status="PENDING",
        )

    def parse_admin_decision(self, raw_response: str) -> tuple[str, str]:
        cleaned = raw_response.strip()
        lowered = cleaned.lower()

        if re.search(r"\b(approve|approved|confirm|confirmed|accept|accepted)\b", lowered):
            return "APPROVED", cleaned
        if re.search(r"\b(refuse|refused|reject|rejected|decline|declined)\b", lowered):
            return "REFUSED", cleaned

        raise ValueError("Administrator response must contain APPROVE or REFUSE.")

    def apply_admin_response(self, request_id: int, raw_response: str) -> str:
        status, comment = self.parse_admin_decision(raw_response)
        self.sqlite_store.resolve_admin_request(request_id=request_id, status=status, admin_comment=comment)
        return status

    def build_user_notification(self, request_id: int) -> str:
        request = self.sqlite_store.get_admin_request(request_id)
        if not request:
            return "No administrator decision is available for this request."

        if request["status"] == "APPROVED":
            return (
                f"Your reservation #{request['reservation_id']} was approved by the administrator. "
                "You may proceed to final confirmation."
            )
        if request["status"] == "REFUSED":
            return (
                f"Your reservation #{request['reservation_id']} was refused by the administrator. "
                f"Reason: {request['admin_comment']}"
            )
        return f"Your reservation #{request['reservation_id']} is still waiting for administrator review."
