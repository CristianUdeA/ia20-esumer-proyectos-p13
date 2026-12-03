"""Carga y ejecución del clasificador entrenado."""

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib

from pqrs_local.services.ml_training import DEFAULT_OUTPUT
from pqrs_local.services.ml_training import _with_controlled_signals


class ModelUnavailableError(RuntimeError):
    """El artefacto local no existe o no se puede cargar."""


@lru_cache(maxsize=1)
def load_model(model_dir: str = str(DEFAULT_OUTPUT)) -> tuple[Any, dict[str, Any]]:
    directory = Path(model_dir)
    model_path = directory / "modelo.joblib"
    metadata_path = directory / "metadata.json"
    if not model_path.is_file() or not metadata_path.is_file():
        raise ModelUnavailableError("El modelo local no está entrenado")
    try:
        model = joblib.load(model_path)
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    except (OSError, ValueError, EOFError) as exc:
        raise ModelUnavailableError("El modelo local no se pudo cargar") from exc
    return model, metadata


def classify_type(text: str) -> tuple[str, float, str]:
    model, metadata = load_model()
    probabilities = model.predict_proba([_with_controlled_signals(text)])[0]
    index = int(probabilities.argmax())
    label = str(model.classes_[index])
    return label, float(probabilities[index]), str(metadata["version_modelo"])
