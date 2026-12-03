"""Controles de entrada no confiable y prevención de acciones."""

from pqrs_local.services.input_safety import (
    contains_instruction_attempt,
    sanitize_for_controlled_context,
)

__all__ = ["contains_instruction_attempt", "sanitize_for_controlled_context"]
