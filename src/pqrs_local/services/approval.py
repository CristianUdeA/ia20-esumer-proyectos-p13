"""Validación local de aprobación humana."""

import hashlib
import hmac
import re


def validate_release_approval(
    aprobado_por: str | None,
    digest_aprobado: str | None,
    texto_final: str,
) -> bool:
    """Valida identidad y coincidencia exacta del texto final."""

    if not aprobado_por or not isinstance(aprobado_por, str):
        return False
    identity = aprobado_por.strip()
    if (
        not identity
        or len(identity) > 160
        or any(char in identity for char in ",;\r\n|")
    ):
        return False
    if not digest_aprobado or not isinstance(digest_aprobado, str):
        return False
    if not re.fullmatch(r"[a-fA-F0-9]{64}", digest_aprobado):
        return False
    if not isinstance(texto_final, str) or not texto_final:
        return False

    expected = hashlib.sha256(texto_final.encode("utf-8")).hexdigest()
    return hmac.compare_digest(digest_aprobado.lower(), expected)
