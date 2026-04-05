import re
from typing import Iterable


SENSITIVE_PATTERNS = [
    re.compile(r"\b(?:password|secret|api[_ -]?key|token)\b", re.IGNORECASE),
    re.compile(r"\b\d{16}\b"),
    re.compile(r"\b[A-Z]{2}\d{6,}\b"),
]

PII_PATTERNS = [
    re.compile(r"\b\d{10,12}\b"),
    re.compile(r"[\w.%-]+@[\w.-]+\.[A-Za-z]{2,}"),
]


class Guardrails:
    def is_sensitive(self, text: str) -> bool:
        return any(pattern.search(text) for pattern in SENSITIVE_PATTERNS)

    def redact_pii(self, text: str, placeholder: str = "[REDACTED]") -> str:
        redacted = text
        for pattern in PII_PATTERNS:
            redacted = pattern.sub(placeholder, redacted)
        return redacted

    def filter_context(self, chunks: Iterable[str]) -> list[str]:
        return [chunk for chunk in chunks if not self.is_sensitive(chunk)]
