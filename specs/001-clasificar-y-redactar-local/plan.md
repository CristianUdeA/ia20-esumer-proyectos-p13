# Plan de implementación: Clasificar y redactar PQRS localmente

**Rama**: `001-clasificar-y-redactar-local` | **Fecha**: 2026-11-29 | **Spec**: [spec.md](spec.md)

**Entrada**: especificación actualizada y aprobable en `specs/001-clasificar-y-redactar-local/spec.md`; Constitución v2.0.0.

> **Alcance P1**: diseño y validación íntegramente locales. No se usan servicios cloud, credenciales externas ni proveedores de IA remotos. Los recursos de despliegue pertenecen exclusivamente a fases posteriores y no forman parte de P1.

## Resumen

P1 es una aplicación local formada por FastAPI, Streamlit, Ollama y PostgreSQL + pgvector mediante Docker Compose:

- FastAPI concentra clasificación, persistencia mínima, curaduría RAG, generación y controles de aprobación.
- Streamlit ofrece radicación, bandeja y revisión; consume FastAPI por HTTP y no accede directamente a Ollama, PostgreSQL ni otros proveedores.
- Ollama ejecuta localmente el modelo de generación y los embeddings; no recibe ni persiste datos reales de casos fuera del flujo controlado.
- PostgreSQL almacena registros mínimos de casos con finalidad y acceso controlados, y pgvector almacena únicamente embeddings de fuentes aprobadas.
- Todo borrador queda consultivo. No existe envío ni cierre autónomo; las decisiones sensibles requieren revisión humana.
- La puerta local antes de 002 exige al menos 40 PQRS sintéticas, ≥85 % de precisión global de clasificación, citas verificadas, cero borradores sin fundamento enviados y pruebas aprobadas de privacidad/aprobación.

## Contexto técnico

- **Lenguaje/versión**: Python 3.12 + uv.
- **Dependencias principales**: FastAPI, Pydantic, HTTPX/pytest, Streamlit, cliente Ollama local, SQLAlchemy o adaptador PostgreSQL ligero, pgvector, Docker Compose.
- **Clasificación**: scikit-learn (TF-IDF + regresión logística; Naive Bayes como línea base) entrenado en Python con `uv run pqrs entrenar`, guardado con joblib en `app/models/v1/` con `metadata.json` y servido por FastAPI en `POST /ml/clasificar`. Meta: precisión global ≥ 85 % en ≥ 40 PQRS sintéticas con partición fija; no se usa precisión simulada.
- **Generación/embeddings**: Ollama `qwen2.5:3b` (LLM, temperatura ≤ 0,2) y `bge-m3` (1024) en local; `RAG_EMBED_DIM` parametriza la dimensión (768 con `text-multilingual-embedding-002` en la 002).
- **Almacenamiento**: PostgreSQL 16 + pgvector (imagen `pgvector/pgvector:pg16`) para casos mínimos y metadatos; pgvector para fragmentos de fuentes aprobadas. Los casos y el RAG deben tener esquemas, tablas o esquemas físicos separados.
- **Pruebas**: pytest y TestClient/HTTPX; fixtures sintéticos; dobles para Ollama/PostgreSQL solo donde permitan pruebas unitarias sin ocultar integración; Compose para integración local.
- **Plataforma destino**: equipo local con Docker Compose.
- **Tipo de proyecto**: aplicación web local de API + interfaz.
- **Metas de rendimiento**: no se inventa un SLO de latencia. Medir duración como metadato sin incluir contenido de PQRS.
- **Restricciones**: umbral de confianza 0,70; tipos Petición/Queja/Reclamo/Sugerencia; categoría y urgencia solo de taxonomías aprobadas; sin texto real de PQRS en RAG/logs; sin envío de cliente; sin GCP.

## Comprobación constitucional

### Antes de la investigación — puerta de diseño

Incluye las siete comprobaciones de la Constitución v2.0.0:

| Principio/puerta | Estado | Evidencia y control |
|---|---|---|
| I. Fundamentado o nada | Pasa condicionalmente | Las afirmaciones deben citar fuente aprobada, vigente y verificable; ausencia o invalidez = `sin fundamento`, revisión y bloqueo. |
| II. Curaduría antes que código | Pasa condicionalmente | Solo fuentes aprobadas, vigentes y sin PII de casos pueden ingresar al RAG. Falta la aprobación/registro definitivo de taxonomía y manifiesto de fuentes. |
| III. Local primero | Pasa en diseño | P1 usa FastAPI, Streamlit, Ollama y PostgreSQL+pgvector en Docker Compose. 002 queda fuera y sin requisitos ejecutables en P1. |
| IV. Evaluación antes de desplegar | Pasa condicionalmente | Implementación bloqueada hasta ≥40 sintéticos, ≥85 %, citas verificadas, cero sin-fundamento enviados y privacidad/aprobación. |
| V. Persona en el circuito | Pasa en diseño | No existe `/enviar`. `aprobado_por` debe vincularse al hash/texto final exacto antes de una futura liberación. |
| VI. Privacidad y seguridad | Pasa condicionalmente | Texto/PII/resúmenes/borradores no van a RAG ni logs. Se requiere decidir propósito, acceso, retención y eliminación del caso real antes de persistir datos reales. |
| VII. Costo cero en reposo | Pasa por exclusión | P1 no crea recursos GCP ni requiere scripts cloud. Las reglas `delete_all` y destrucción pertenecen a 002 y no se ejecutan ni diseñan como integración de P1. |

**Resultado antes de investigar**: no hay una contradicción constitucional. Implementación/evaluación real permanece bloqueada por decisiones no proporcionadas: aprobación formal de la spec, taxonomía aprobada, corpus sintético final, y políticas de acceso/retención/eliminación para registros reales.

## Decisiones arquitectónicas

1. **Backend central**: FastAPI valida entrada, mantiene la lógica de clasificación, persistencia y aprobación. Streamlit no duplica reglas ni accede directamente a servicios.
2. **Clasificación local**: el texto se procesa localmente. JSON inválido, confianza <0,70, datos ausentes, contradicción o taxonomía desconocida produce revisión.
3. **Ollama**: LLM y embeddings locales detrás de interfaces reemplazables. No se usan proveedores remotos en P1.
4. **RAG curado**: PostgreSQL+pgvector contiene solo fuentes aprobadas y vigentes. Consultas derivadas de taxonomía controlada; nunca texto original, PII, resumen o borrador de casos.
5. **Caso local mínimo**: PostgreSQL puede persistir un radicado, datos operativos mínimos y estado. El texto/PII real solo es admisible después de aprobar finalidad, accesos, retención y eliminación. No se define una duración legal inventada.
6. **Revisión y aprobación**: edición humana, identificación `aprobado_por` y vínculo al hash del texto final. P1 no envía ni entrega al cliente.
7. **Observabilidad**: solo códigos, IDs opacos, duración y estado; nunca texto de entrada, PII, resumen, prompt, secreto o borrador.
8. **Fallo seguro**: dependencia local no disponible, salida inválida, fuente ausente o aprobación ambigua impide completar acciones sustantivas y escala revisión.

## Estructura del proyecto

El repositorio tiene una implementación parcial en `src/pqrs_local/` que se moverá a `app/` al implementar. No hay Docker Compose, Streamlit ni pgvector implementados todavía. El código existente contiene adaptadores/cloud-names heredados y debe alinearse en implementación futura, sin modificar esos proveedores por este plan.

```text
specs/001-clasificar-y-redactar-local/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/openapi.yaml
└── tasks.md

app/
├── main.py                 # FastAPI parcial
├── config.py               # configuración parcial heredada; debe alinearse a servicios locales
├── api/                    # rutas FastAPI parciales
├── domain/                 # modelos/enums parciales
├── services/               # clasificación, borrador, RAG stub, aprobación
└── adapters/               # stubs heredados; implementar únicamente adaptadores locales de Ollama/PostgreSQL

tests/
├── contract/
├── unit/
├── integration/
└── evaluation/fixtures/
```

**Estructura prevista al implementar** (estándar del curso, 1/12/2026):

```text
app/
├── config.py              # pydantic-settings; RAG_PERFIL=local|gcp, RAG_EMBED_DIM, API_URL, PORT
├── cli.py                 # ingestar · entrenar · evaluar · humo
├── api/                   # main.py · seguridad.py (X-API-Key) · errores.py · rutas/ (salud, pqrs, ml, evaluar)
├── dominio/               # modelos · reglas · politica_borrador · puertos.py · prompts
├── servicios/             # clasificacion · borrador · rag · aprobacion · seguridad_entrada · privacidad · evaluacion
├── adaptadores/           # fabrica.py · db.py · db_vectores.py · llm_ollama.py · emb_ollama.py · llm_vertex.py · emb_vertex.py
├── front/                 # Streamlit: inicio.py · cliente_api.py · pages/ (radicar, bandeja, revisión)
└── models/v1/             # clasificador scikit-learn (joblib) + metadata.json
sql/                       # esquema: casos y RAG separados; CREATE EXTENSION IF NOT EXISTS vector
tests/                     # unit/ · contrato/ · integracion/ · evaluacion/
reportes/                  # salidas de /evaluar
infra/                     # humo.jsonl (001); scripts de la 002
insumos/base_conocimiento/ # fuentes aprobadas + manifest.json (sin PII)
docker-compose.yml · Dockerfile · .gcloudignore · .env.example · pyproject.toml · uv.lock
```

**Estado de implementación (2026-12-02)**: la aplicación Python local ya tiene clasificación scikit-learn, extracción/generación por adaptador Ollama, API FastAPI, UI Streamlit HTTP, manifiesto vacío, curación RAG/pgvector y migración SQL. La suite local pasa y FastAPI/Streamlit/Qwen fueron verificados por HTTP. La evaluación sintética alcanza 100 % en una partición fija de 10 ejemplos; no demuestra generalización. Docker y PostgreSQL no se verificaron porque el daemon no está activo. No hay fuentes aprobadas ni se descargó `bge-m3`; por eso RAG no produce respuestas fundamentadas y la persistencia de casos reales permanece deshabilitada.

## Trazabilidad de requisitos

| Requisito | Diseño | Verificación |
|---|---|---|
| FR-001–004 | Clasificación FastAPI local, JSON tipado, confianza y revisión. | Contrato, unitarios y ≥40 fixtures sintéticos. |
| FR-005–006 | RAG aprobado, cita exacta y `sin fundamento`. | Pruebas de citación y ausencia de fuente. |
| FR-007 | Entrada como dato, aislada de instrucciones/acciones. | Inyección y negación de acciones. |
| FR-008–009 | Texto/PII fuera de RAG/logs; manifiesto de curaduría. | Centinelas y revisión de corpus. |
| FR-010 | Ollama + PostgreSQL/pgvector con Compose. | Integración local reproducible sin GCP. |
| FR-011 | Streamlit consume FastAPI; reglas solo backend. | Prueba de flujo UI/API sin acceso directo. |
| FR-012 | Sin envío; aprobación vinculada al texto exacto. | Prueba de aprobación ausente/modificada. |
| FR-013 | Abstención ante fallo, dato inválido o dependencia. | Pruebas de fallo seguro. |
| FR-014 | ≥40 casos sintéticos, cobertura de cuatro tipos. | Métrica y dataset versionado. |
| FR-015 | Secretos locales fuera de repositorio/logs. | Escaneo y prueba de configuración. |
| FR-016 | Caso mínimo PostgreSQL; política real pendiente. | Prueba de accesos/retención al aprobarla. |
| FR-017 | P1 sin GCP. | Salud, Compose y centinelas sin credenciales cloud. |

## Puertas posteriores al diseño

Antes de implementar o evaluar:

- Aprobación formal de la spec y de la persona responsable.
- Taxonomía oficial de categoría y urgencia.
- Corpus final de al menos 40 PQRS sintéticas y datos de referencia.
- ~~Confirmación de modelos~~ Cerrado el 1/12/2026: `qwen2.5:3b`, `bge-m3` (1024) y clasificador scikit-learn en `app/models/v1/`.
- Decisión explícita de finalidad, acceso y retención/eliminación para datos reales; la duración legal o de negocio no se inventa.
- Instalación de Docker Compose, PostgreSQL+pgvector, Ollama y Streamlit.

Antes de considerar P1 listo para 002:

- ≥40 sintéticos, precisión global ≥85 %.
- 100 % de casos de baja confianza/datos ausentes a revisión.
- Toda cita respaldada verificable; cero borradores sin fundamento enviados.
- Pruebas de privacidad, inyección, aprobación exacta y fallo seguro aprobadas.
- Evidencia sin texto real de PQRS, PII, secretos ni borradores.

## Re-evaluación constitucional después del diseño

| Principio | Resultado | Comprobación |
|---|---|---|
| I. Fundamentado o nada | Condicional | Contrato y modelo exigen cita o `sin fundamento`; falta validar fuentes reales. |
| II. Curaduría antes que código | Condicional | Solo fuentes aprobadas; pendientes fuente/manifiesto/aprobación efectivos. |
| III. Local primero | Pasa en diseño | P1 totalmente local; 002 excluido. |
| IV. Evaluación antes de desplegar | Condicional/bloqueante | Gate medible definido; dataset y ejecución aún no cumplen por implementación. |
| V. Persona en el circuito | Pasa en diseño | Sin envío ni liberación autónoma. |
| VI. Privacidad y seguridad | Condicional/bloqueante | Controles definidos; propósito/acceso/retención de casos reales siguen pendientes. |
| VII. Costo cero en reposo | Pasa por exclusión | P1 no crea recursos GCP; no se ejecuta ni configura GCP. |

**Resultado**: el diseño es compatible con P1 local. Falta implementación y evidencia; las decisiones pendientes se mantienen como precondiciones, no como hechos asumidos.
