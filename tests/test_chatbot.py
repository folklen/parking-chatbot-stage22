
from app.admin_agent import AdministratorAgentService
from app.chatbot import ParkingChatbotService
from app.guardrails import Guardrails
from app.knowledge_base import InMemoryRetriever, KnowledgeBaseService
from app.models import ReservationData
from app.reservation import ReservationService
from app.sqlite_store import ParkingSQLiteStore


def build_service():
    store = ParkingSQLiteStore(":memory:")
    kb = KnowledgeBaseService(
        InMemoryRetriever([
            "Parking is open from 06:00 to 23:00",
            "Price is 3 EUR per hour",
        ]),
        Guardrails(),
    )
    admin_agent = AdministratorAgentService(store)
    return ParkingChatbotService(kb, ReservationService(), sqlite_store=store, admin_agent=admin_agent)


def test_info_request_returns_contextual_answer():
    service = build_service()
    state = service.answer_information_request("What is the price?")
    assert "Hourly price" in state.answer or "Price is 3 EUR per hour" in state.answer


def test_reservation_request_creates_admin_request_when_complete():
    service = build_service()
    reservation = ReservationData(
        first_name="John",
        last_name="Doe",
        car_number="AA1234BB",
        reservation_start="2026-02-20 10:00",
        reservation_end="2026-02-20 18:00",
    )
    state = service.answer_reservation_request("I want to reserve a slot", reservation)
    assert state.requires_human_confirmation is True
    assert state.admin_request_id is not None
    assert "escalated to the administrator" in state.answer
