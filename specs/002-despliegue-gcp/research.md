# Investigación: Despliegue en Google Cloud con perfil GCP

**Fecha**: 2026-11-29  
**Alcance**: evidencia de diseño para `specs/002-despliegue-gcp`. No se accedió a secretos, cuentas ni servicios cloud; la investigación documental no autoriza despliegue. Los hallazgos del repositorio se comprobaron en `main`, con `git status` limpio.

## Estado comprobado del repositorio

- Existe FastAPI en `src/pqrs_local` con `POST /clasificar`, `POST /borrador` y `GET /salud`; la clasificación usa reglas locales. `services/rag.py` devuelve lista vacía y `adapters/vertex_ai.py`, `gcs_storage.py` y `google_credentials.py` solo contienen protocolos, stubs o lectura de una referencia de secreto.
- Existe una función `validate_release_approval` que compara `aprobado_por` y SHA-256 del texto final; no existe endpoint de envío.
- `pyproject.toml` declara Python `>=3.11`, FastAPI, Pydantic, `google-genai`, Storage y Secret Manager; no declara Streamlit, Ollama, psycopg ni pgvector. `.env.example` usa `text-embedding-004`; no hay `RAG_PERFIL`.
- No se encontraron archivos/aplicaciones Streamlit, Dockerfile, Compose, directorios/scripts `infra/` o `scripts/`, ni código o configuración PostgreSQL/Ollama. Los comandos `docker`, `ollama`, `psql` y `gcloud` no están en PATH; los módulos `streamlit`, `ollama`, `psycopg`, `pgvector` no están instalados en el venv. No se ejecutaron.
- Fase 001 (plan) describe Vertex AI, GCS y procesamiento efímero; fase 002 pide perfil local Ollama/PostgreSQL Compose y perfil cloud Cloud SQL. El código actual no implementa completamente ninguna de esas integraciones.
- La suite existente pasó: `PYTHONPATH=src .\venv\Scripts\python.exe -m pytest -q` → **20 passed, 6 warnings**. La invocación con Python global no encontró pytest; la invocación del venv sin `PYTHONPATH=src` no recolectó imports `pqrs_local`. Esto no verifica Docker, Streamlit, Ollama, PostgreSQL, Vertex ni Cloud Run.
- `.specify/scripts/setup-plan.ps1` no existe; no se pudo ejecutar setup ni obtener sus campos JSON. No se fabricaron valores de rama/paths.

## Decisiones de diseño y preguntas bloqueantes

### R1. Proveedor del perfil local y límite de datos del perfil GCP

- **Decisión documental**: conservar como destino de la spec el selector explícito `RAG_PERFIL=local|gcp`, sin fallback automático. No cambiar todavía el proveedor real.
- **Racional**: el objetivo del usuario requiere Ollama local y Vertex/Gemini en GCP; sin embargo, fase 001 diseñó clasificación local y Vertex con etiquetas controladas/extractos aprobados, y el código de hoy usa reglas locales y un stub de Vertex. La Constitución prohíbe incluir datos personales de PQRS en proveedores/integraciones y logs.
- **Supuesto seguro y reversible**: hasta aprobación, texto/PII/resumen/borrador de casos no salen a Vertex y tampoco entran a RAG/logs. Ollama puede considerarse solo si su exposición de red, almacenamiento y logs queda controlada. Si la implementación de clasificación cloud requiere enviar texto personal, detenerse y solicitar resolución formal compatible con la Constitución.
- **Alternativas consideradas**: enviar PQRS completas a Gemini (no compatible con la Constitución vigente); conservar todo el procesamiento en local y usar Vertex solo con datos controlados (alternativa segura, pero no resuelve por sí sola el alcance de Gemini para clasificación); cambiar fase 001 a Ollama (necesita aprobar y demostrar equivalencia).
- **Pendiente**: confirmar proveedor por operación, payload exacto permitido, filtrado de datos y límites de red/logs de Ollama. Gate D-01/D-02 en [plan.md](plan.md).

### R2. Persistencia y pgvector

- **Decisión documental**: modelar Cloud SQL/PostgreSQL+pgvector como destino solicitado, no como una base ya instalada ni como autorización para persistir datos de casos.
- **Racional**: la API actual no persiste y el plan 001 prevé procesamiento efímero/GCS para conocimiento; el prompt raíz pide especificar minimización, propósito, acceso, retención, borrado y backups antes de decidir almacenamiento de casos.
- **Supuesto seguro y reversible**: el índice puede contener exclusivamente fuentes aprobadas sin datos personales; no se guardan PQRS ni metadatos identificables hasta la aprobación D-03.
- **Alternativas consideradas**: solo vectores/conocimiento en PostgreSQL (no resuelve casos); registros de casos en la misma instancia con separación lógica (requiere evaluación de controles y propósito); no persistir casos (más cercano al estado actual, limita flujos persistentes).
- **Evidencia externa**: Cloud SQL documenta que solo se instalan extensiones soportadas, con `CREATE EXTENSION` y privilegios apropiados; debe confirmarse la disponibilidad/versionado de pgvector para la versión elegida antes de concretar el esquema [2].
- **Pendiente**: contenido, propósito, retención, acceso, borrado, backups/restauración, separación de índice y selección de versiones Cloud SQL/pgvector.

### R3. Streamlit y servicios Cloud Run

- **Decisión documental**: ambas capacidades son requeridas por la spec, pero no se fija si viven en un servicio Cloud Run o varios.
- **Racional**: no hay Streamlit en el repo y FastAPI constituye actualmente la única interfaz ejecutable. Cloud Run inicia un contenedor de entrada que recibe tráfico en `0.0.0.0` y el puerto de `PORT`; una instancia admite un contenedor ingress y opcionalmente sidecars [1]. Esto no determina cómo enrutar la UI hacia la API ni cómo asegurar ambas.
- **Alternativas consideradas**: servicios independientes (aislamiento y checks de salud separados; requiere configuración de URL/auth); un solo servicio con proxy/gestión de procesos (menos servicios, pero añade arranque y health coordination); interfaz no desplegada (no satisface FR-001).
- **Pendiente**: aprobar topología, rutas/URLs, exposición, autenticación, permisos, salud, límites de concurrencia y apagado. Gate D-04.

### R4. Contrato API y aprobación

- **Decisión documental**: tomar como baseline `specs/001-clasificar-y-redactar-local/contracts/openapi.yaml` y la implementación actual de `/clasificar`, `/borrador`, `/salud`; no inventar un nuevo contrato ahora.
- **Racional**: la fase 002 despliega capacidades ya existentes, pero Streamlit y el mecanismo de integración no existen y la aprobación no tiene ruta de envío. Un cambio de contrato sin topología/UI aprobada generaría incompatibilidad potencial.
- **Alternativas consideradas**: modificar hoy el OpenAPI para un endpoint de envío (descartada: fuera de alcance y riesgo de eludir aprobación); versionar un contrato UI/API cuando se decida la topología; no cambiar el contrato de negocio existente.
- **Pendiente**: revisar endpoint/salud para readiness de dependencias y establecer cómo UI autentica/consume API; cualquier liberación al cliente continúa fuera de alcance hasta verificar `aprobado_por` ligado al digest exacto.

### R5. Embeddings e incompatibilidad del índice

- **Decisión documental**: registrar `text-multilingual-embedding-002` como modelo objetivo expreso de FR-003, pero bloquear la selección final del índice y su despliegue hasta aprobar ciclo de vida y migración.
- **Racional**: fase 001 y `.env.example` usan `text-embedding-004`, mientras fase 002 pide un modelo diferente. Google documenta `text-multilingual-embedding-002` como modelo multilingüe con salida de hasta 768 dimensiones [3]. La tabla de ciclo de vida consultada marca retiro de `text-multilingual-embedding-002` y `text-embedding-004` no antes del **2027-04-01** [4], fecha cercana al contexto temporal del proyecto.
- **Supuesto seguro y reversible**: ningún vector de modelos distintos se mezcla; el manifiesto del índice futuro debe identificar modelo, dimensión y versión. Cambio de modelo requiere re-embebido/reindexado completo de fuentes aprobadas y validación de recuperación. Dimensión igual no implica compatibilidad semántica.
- **Alternativas consideradas**: usar literalmente `text-multilingual-embedding-002` con migración aprobada antes del retiro; elegir un sustituto vigente (requiere aprobación porque cambia el requisito); mantener temporalmente `text-embedding-004` (no cumple el destino 002).
- **Pendiente**: aceptar uso temporal y plan de migración o autorizar sustituto, y revisar disponibilidad/región justo antes de implementación. Gate D-06.

### R6. Versión de Python

- **Decisión documental**: conservar por ahora el manifiesto `>=3.11`; no cambiarlo durante la planificación.
- **Racional**: el código declara 3.11+, la ficha pide 3.12 y el venv actual es 3.12.6; las pruebas observadas pasaron con Python 3.12.6. Esto no demuestra compatibilidad del conjunto Streamlit/driver/database/imagen de destino.
- **Alternativas consideradas**: fijar mínimo 3.12 (alineación con ficha, puede excluir 3.11); mantener 3.11+ (requiere matriz de prueba y compatibilidad en todos los entornos).
- **Pendiente**: aprobar la versión mínima y verificar dependencias/imagen para el destino Linux. Gate D-07.

### R7. Secret Manager, identidad, operación y costos

- **Decisión documental**: ningún secreto, identidad, proyecto, región, costo, tamaño ni escala se asume. No acceder a servicios cloud.
- **Racional**: la spec pide Secret Manager y operaciones idempotentes, pero no identifica secretos, proyecto, región, permisos, recursos o semántica de apagado. El adaptador presente no obtiene valores de secretos.
- **Evidencia externa**: Google recomienda IAM de mínimo privilegio y ADC/clientes para acceder a Secret Manager; advierte sobre secretos en archivos y variables de entorno y recomienda clientes API para leerlos [5].
- **Alternativas consideradas**: runtime lee Secret Manager vía API con identidad autorizada; integración nativa Cloud Run, si aplica al secreto acordado; ambas requieren aprobación de identidades/permisos y de qué valores secretos existen.
- **Pendiente**: definir inventario de secretos sin exponer valores, identidad mínima, rotación, recursos de ejecución, “apagado” no destructivo, región, cuotas, presupuesto y autorización para pruebas. Gate D-08/D-09.

## Referencias

1. Google Cloud, **Cloud Run container contract** (puerto `PORT`, dirección `0.0.0.0`, contenedor ingress y sidecars): <https://cloud.google.com/run/docs/container-contract>
2. Google Cloud, **Cloud SQL for PostgreSQL: PostgreSQL extensions** (extensiones admitidas e instalación): <https://cloud.google.com/sql/docs/postgres/extensions>
3. Google Cloud, **Text embeddings API reference** (modelos admitidos, idiomas y dimensiones; `text-multilingual-embedding-002` hasta 768): <https://cloud.google.com/vertex-ai/generative-ai/docs/model-reference/text-embeddings-api>
4. Google Cloud, **Model versions and lifecycle** (fecha publicada para retiro de embeddings): <https://cloud.google.com/vertex-ai/generative-ai/docs/learn/model-versions>
5. Google Cloud, **Secret Manager best practices** (IAM mínimo, ADC y tratamiento de secretos): <https://cloud.google.com/secret-manager/docs/best-practices>

> La documentación y disponibilidad de modelos pueden cambiar. Verificar de nuevo el modelo, región, versiones, pgvector y requisitos Cloud Run antes de abrir cualquier tarea de implementación. Las referencias consultadas no sustituyen decisiones de datos, seguridad, costo o arquitectura del proyecto.
