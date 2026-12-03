"""Validación de la API key local opcional."""

import hmac
import os


def valid_api_key(supplied: str | None) -> bool:
    expected = os.getenv("PQRS_API_KEY", "")
    if not expected:
        return True
    return bool(supplied) and hmac.compare_digest(supplied, expected)
