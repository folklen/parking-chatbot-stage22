
from pathlib import Path

from app.admin_agent import AdministratorAgentService
from app.chatbot import ParkingChatbotService
from app.config import Settings
from app.guardrails import Guardrails
from app.knowledge_base import FAISSRetriever, InMemoryRetriever, KnowledgeBaseService, chunk_markdown_file
from app.langgraph_flow import ParkingFlow
from app.models import ReservationData
from app.reservation import ReservationService
from app.sqlite_store import ParkingSQLiteStore


def build_demo_flow() -> ParkingFlow:
    settings = Settings()
    store = ParkingSQLiteStore(settings.sqlite_path)
    documents = chunk_markdown_file(settings.static_data_path)

    try:
        retriever = FAISSRetriever(documents, index_path=settings.static_index_path)
    except Exception:
        retriever = InMemoryRetriever(documents)

    kb = KnowledgeBaseService(retriever, Guardrails())
    admin_agent = AdministratorAgentService(store, channel=settings.admin_channel)
    chatbot = ParkingChatbotService(
        kb,
        ReservationService(),
        sqlite_store=store,
        admin_agent=admin_agent,
    )
    return ParkingFlow(chatbot)


if __name__ == "__main__":
    Path("data").mkdir(exist_ok=True)
    flow = build_demo_flow()

    info_result = flow.invoke("What are your working hours and current availability?")
    print("INFO RESPONSE")
    print(info_result.answer)
    print()

    reservation = ReservationData(
        first_name="John",
        last_name="Doe",
        car_number="AA1234BB",
        reservation_start="2026-02-20 10:00",
        reservation_end="2026-02-20 18:00",
    )
    booking_result = flow.invoke("I want to reserve a parking space", reservation=reservation)
    print("USER -> RESERVATION RESPONSE")
    print(booking_result.answer)
    print()

    if booking_result.admin_request_id:
        admin_result = flow.invoke_admin(booking_result.admin_request_id, "APPROVE - slot is available.")
        print("ADMIN -> USER RESULT")
        print(admin_result.answer)
