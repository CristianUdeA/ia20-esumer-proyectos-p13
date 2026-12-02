# Guía de validación local — P1

Esta guía describe validación prevista. No ejecuta código ni servicios.

## Prerrequisitos

- Docker Desktop/Engine con Docker Compose.
- Python 3.12 + uv y `uv` o entorno virtual equivalente.
- Ollama ejecutándose localmente.
- PostgreSQL con extensión pgvector.
- Streamlit.
- FastAPI.
- Conjunto sintético aprobado de ≥40 PQRS.
- Taxonomía aprobada de categoría y urgencia.
- Manifiesto y fuentes aprobadas/vigentes sin PII.
- Decisiones reales de finalidad, acceso, retención y eliminación antes de pruebas con datos reales.

No se requieren proyecto, credencial, SDK, región, bucket, secreto o cliente GCP.

## Preparar el entorno

```powershell
docker compose up -d postgres ollama
docker compose config
uv sync --extra test
```

No confirmar variables GCP ni montar credenciales. Configurar solo modelos Ollama locales y parámetros PostgreSQL locales.

## Levantar la aplicación

```powershell
docker compose up -d fastapi streamlit
```

Streamlit debe consumir FastAPI por HTTP. Si Ollama, PostgreSQL o pgvector no están disponibles, el sistema debe fallar de forma segura y mostrar revisión.

## Ejecutar pruebas

```powershell
uv run pytest -q
```

Resultados obligatorios:

- ≥40 PQRS sintéticas versionadas.
- Cobertura de Petición, Queja, Reclamo y Sugerencia.
- Precisión global de clasificación ≥85 %.
- Confianza <0,70 o datos ausentes = revisión.
- Toda afirmación citada tiene fuente aprobada, vigente y verificable.
- Ausencia/fallo de fuente = exactamente `sin fundamento`.
- Cero borradores sin fundamento enviados.
- Cero textos/PII sintéticos en RAG o logs.
- Inyección de prompt no modifica reglas ni acciones.
- Aprobación ausente, ambigua o texto final alterado bloquea liberación futura.

## Contratos HTTP

```powershell
Invoke-RestMethod http://127.0.0.1:8000/openapi.json
Invoke-RestMethod http://127.0.0.1:8000/salud
```

No existe endpoint `/enviar`.

## Validación de flujo local

1. Streamlit radica una PQRS sintética.
2. FastAPI crea el caso mínimo en PostgreSQL.
3. FastAPI clasifica localmente.
4. Un revisor consulta la bandeja y el caso.
5. RAG recupera solo fragmentos aprobados de pgvector.
6. Ollama prepara un borrador local.
7. El revisor edita y registra `aprobado_por`.
8. El sistema verifica el hash del texto final y registra aprobación local.
9. Ningún paso entrega ni envía al cliente.

## Gate antes de 002

Solo puede iniciar fase 002 cuando exista evidencia registrada de:

- ≥40 casos sintéticos y ≥85 % de clasificación.
- citas verificadas;
- cero borradores sin fundamento enviados;
- pruebas aprobadas de privacidad e inyección;
- aprobación ausente/ambigua/texto alterado bloqueado;
- políticas reales de caso aprobadas si se persistirá texto/PII;
- ausencia de secretos, texto real de PQRS o PII en evidencia.
