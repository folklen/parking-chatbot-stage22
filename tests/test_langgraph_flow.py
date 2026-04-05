
from app.admin_agent import AdministratorAgentService
from app.chatbot import ParkingChatbotService
from app.guardrails import Guardrails
from app.knowledge_base import InMemoryRetriever, KnowledgeBaseService
from app.langgraph_flow import ParkingFlow
from app.models import ReservationData
from app.reservation import ReservationService
from app.sqlite_store import ParkingSQLiteStore


def build_flow():
    store = ParkingSQLiteStore(":memory:")
    kb = KnowledgeBaseService(
        InMemoryRetriever(["Parking is open from 06:00 to 23:00", "Price is 3 EUR per hour"]),
        Guardrails(),
    )
    admin_agent = AdministratorAgentService(store)
    chatbot = ParkingChatbotService(kb, ReservationService(), sqlite_store=store, admin_agent=admin_agent)
    return ParkingFlow(chatbot)


def test_flow_routes_information_requests():
    flow = build_flow()
    state = flow.invoke("What is the price?")
    assert state.intent == "info"


def test_flow_routes_admin_decision():
    flow = build_flow()
    reservation = ReservationData(
        first_name="John",
        last_name="Doe",
        car_number="AA1234BB",
        reservation_start="2026-02-20 10:00",
        reservation_end="2026-02-20 18:00",
    )
    booking_state = flow.invoke("Reserve a place", reservation=reservation)
    admin_state = flow.invoke_admin(booking_state.admin_request_id, "APPROVE - looks good")
    assert admin_state.admin_status == "APPROVED"
