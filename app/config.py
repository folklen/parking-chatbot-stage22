
from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    static_data_path: str = os.getenv("STATIC_DATA_PATH", "data/static/parking_faq.md")
    static_index_path: str = os.getenv("STATIC_INDEX_PATH", "data/index/faiss")
    sqlite_path: str = os.getenv("SQLITE_PATH", "data/parking.db")
    top_k: int = int(os.getenv("TOP_K", "4"))
    pii_placeholder: str = "[REDACTED]"
    admin_channel: str = os.getenv("ADMIN_CHANNEL", "rest_api")
