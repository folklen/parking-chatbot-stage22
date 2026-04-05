from app.guardrails import Guardrails


def test_sensitive_content_is_detected():
    guardrails = Guardrails()
    assert guardrails.is_sensitive("Do not expose API_KEY to users") is True


def test_pii_is_redacted():
    guardrails = Guardrails()
    redacted = guardrails.redact_pii("Email john@example.com or call 1234567890")
    assert "john@example.com" not in redacted
    assert "1234567890" not in redacted
