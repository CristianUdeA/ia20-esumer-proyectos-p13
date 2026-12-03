"""Aplicación transaccional de migraciones SQL locales e idempotentes."""

from pathlib import Path
import re

from app.adaptadores.db import postgres_connection


MIGRATIONS_DIR = Path(__file__).resolve().parents[2] / "sql"


def apply_migrations() -> list[str]:
    applied: list[str] = []
    with postgres_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "CREATE TABLE IF NOT EXISTS public.schema_migrations "
                "(version TEXT PRIMARY KEY, applied_at TIMESTAMPTZ NOT NULL DEFAULT now())"
            )
            cursor.execute("SELECT version FROM public.schema_migrations")
            completed = {row[0] for row in cursor.fetchall()}
            for migration in sorted(MIGRATIONS_DIR.glob("[0-9][0-9][0-9]_*.sql")):
                version = migration.name
                if not re.fullmatch(r"\d{3}_[a-z0-9_]+\.sql", version):
                    raise ValueError("Nombre de migración inválido")
                if version in completed:
                    continue
                cursor.execute(migration.read_text(encoding="utf-8"))
                cursor.execute(
                    "INSERT INTO public.schema_migrations (version) VALUES (%s)",
                    (version,),
                )
                applied.append(version)
    return applied
