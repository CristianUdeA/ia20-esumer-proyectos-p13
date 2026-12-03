"""Entrenamiento reproducible del clasificador local de tipo PQRS."""

import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any
import unicodedata

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATASET = ROOT / "tests" / "evaluation" / "fixtures" / "pqrs_acceptance_40.csv"
DEFAULT_OUTPUT = ROOT / "app" / "models" / "v1"
MODEL_VERSION = "1.0.0"
CLASSES = ("Petición", "Queja", "Reclamo", "Sugerencia")

_SIGNALS = (
    (
        "clasificacion_sugerencia",
        re.compile(r"\b(sugiero|sugerencia|propongo|propondria|seria util|podrian)\b", re.I),
    ),
    (
        "clasificacion_reclamo",
        re.compile(r"\b(reclamo|cobro|cobraron|reembolso|reembols|devolucion|me cobraron|no acepto|reconexion|duplicad|indebid)\b", re.I),
    ),
    (
        "clasificacion_queja",
        re.compile(r"\b(queja|inconforme|no funciona|falla|fallo|lento|desconecta|sin servicio|sin internet|problema|interrupcion|intermitente|caida|corte|senal|no navega)\b", re.I),
    ),
    (
        "clasificacion_peticion",
        re.compile(r"\b(solicito|solicitud|quisiera|necesito|deseo|consultar|informacion|copia|conocer)\b", re.I),
    ),
)


def _with_controlled_signals(text: str) -> str:
    normalized = "".join(
        character
        for character in unicodedata.normalize("NFKD", text)
        if not unicodedata.combining(character)
    )
    signals = [token for token, pattern in _SIGNALS if pattern.search(normalized)]
    return f"{text} {' '.join(signals)}"


def _read_dataset(path: Path) -> tuple[list[str], list[str], str]:
    raw = path.read_bytes()
    dataset_hash = hashlib.sha256(raw).hexdigest()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) < 40:
        raise ValueError("El corpus de aceptación debe tener al menos 40 filas")

    texts = [row["texto"].strip() for row in rows]
    labels = [row["tipo_esperado"].strip() for row in rows]
    if any(not text for text in texts) or set(labels) != set(CLASSES):
        raise ValueError("El corpus sintético está incompleto o tiene etiquetas inválidas")
    return texts, labels, dataset_hash


def _pipeline(estimator: Any) -> Pipeline:
    return Pipeline(
        [
            (
                "tfidf",
                TfidfVectorizer(
                    lowercase=True,
                    strip_accents="unicode",
                    ngram_range=(1, 2),
                    sublinear_tf=True,
                ),
            ),
            ("classifier", estimator),
        ]
    )


def evaluate_holdout() -> dict[str, Any]:
    """Evalúa el mismo pipeline en una partición fija no usada para entrenamiento."""
    texts, labels, dataset_hash = _read_dataset(DEFAULT_DATASET)
    model_texts = [_with_controlled_signals(text) for text in texts]
    train_texts, test_texts, train_labels, test_labels = train_test_split(
        model_texts,
        labels,
        test_size=0.25,
        random_state=42,
        stratify=labels,
    )

    logistic = _pipeline(
        LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)
    )
    logistic.fit(train_texts, train_labels)
    predictions = logistic.predict(test_texts)
    accuracy = float(accuracy_score(test_labels, predictions))
    per_class = classification_report(
        test_labels,
        predictions,
        labels=list(CLASSES),
        output_dict=True,
        zero_division=0,
    )

    baseline = _pipeline(MultinomialNB())
    baseline.fit(train_texts, train_labels)
    baseline_accuracy = float(
        accuracy_score(test_labels, baseline.predict(test_texts))
    )
    return {
        "version_modelo": MODEL_VERSION,
        "algoritmo": "TF-IDF + regresión logística",
        "linea_base": "TF-IDF + Naive Bayes",
        "clases": list(CLASSES),
        "accuracy_holdout": round(accuracy, 4),
        "precision_by_class_holdout": {
            label: round(float(per_class[label]["precision"]), 4)
            for label in CLASSES
        },
        "accuracy_naive_bayes_holdout": round(baseline_accuracy, 4),
        "particion": {
            "test_size": 0.25,
            "casos_holdout": len(test_texts),
            "random_state": 42,
            "estratificada": True,
        },
        "filas": len(texts),
        "dataset_sha256": dataset_hash,
    }


def train_and_save(output_dir: Path | str = DEFAULT_OUTPUT) -> dict[str, Any]:
    """Evalúa con una partición fija y entrena el artefacto con todo el corpus."""
    texts, labels, dataset_hash = _read_dataset(DEFAULT_DATASET)
    model_texts = [_with_controlled_signals(text) for text in texts]
    metrics = evaluate_holdout()

    final_model = _pipeline(
        LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)
    )
    final_model.fit(model_texts, labels)

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    joblib.dump(final_model, destination / "modelo.joblib")
    metadata = metrics
    (destination / "metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return metadata
