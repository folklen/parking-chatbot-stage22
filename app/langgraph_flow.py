
"""Minimal LangGraph-style workflow wiring for Stage 2.

The first agent handles user interaction and RAG retrieval.
The second agent handles escalation to the human administrator and processes approve/refuse decisions.
"""

from app.chatbot import ParkingChatbotService
from app.models import ReservationData


class ParkingFlow:
    def __init__(self, chatbot_service: ParkingChatbotService):
        self.chatbot_service = chatbot_service

    def invoke(self, message: str, reservation: ReservationData | None = None):
        intent = self.chatbot_service.detect_intent(message)
        if intent == "reservation":
            return self.chatbot_service.answer_reservation_request(message, reservation or ReservationData())
        return self.chatbot_service.answer_information_request(message)

    def invoke_admin(self, request_id: int, response: str):
        return self.chatbot_service.process_admin_response(request_id=request_id, raw_response=response)
