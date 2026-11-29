# Tasks: Despliegue en Google Cloud con perfil GCP

**Entrada**: `specs/002-despliegue-gcp/plan.md`, `specs/002-despliegue-gcp/spec.md`, `specs/002-despliegue-gcp/research.md`, `specs/002-despliegue-gcp/data-model.md`, `specs/002-despliegue-gcp/quickstart.md` y `specs/001-clasificar-y-redactar-local/contracts/openapi.yaml`

**Estado**: el documento `specs/002-despliegue-gcp/spec.md` continúa con estado `Draft`. Este archivo organiza trabajo futuro; no modifica la spec, no aprueba puertas, no cambia código de aplicación y no ejecuta despliegues.

**Pruebas**: test-first. Las tareas futuras deben escribir y ejecutar primero las pruebas indicadas, confirmar que fallan por comportamiento aún no implementado y solo después implementar el mínimo que las haga pasar.

**Convención**: las tareas de planificación/prerrequisitos no tienen historia. Las tareas de implementación y prueba sí llevan `[US1]`, `[US2]` o `[US3]`. Las tareas `[P]` afectan archivos distintos y no dependen de tareas incompletas del mismo lote.

## Phase 1: Prerrequisitos de especificación y planificación

**Propósito**: resolver qué decisión y qué responsabilidad permiten avanzar. Esta fase es obligatoria y no constituye implementación.

**PUERTA 0 — APROBACIÓN EXPLÍCITA ANTES DE IMPLEMENTAR, RECURSOS, SECRETOS O DESPLIEGUE**

- [ ] T001 Obtener, registrar y verificar la aprobación formal de la persona responsable para mantener `specs/002-despliegue-gcp/spec.md` como `Draft` hasta aprobar el alcance, y registrar una decisión explícita para las puertas D-01 a D-10 de `specs/002-despliegue-gcp/plan.md`. Trazabilidad: D-01–D-10, FR-001–FR-012, CC-001–CC-005. Estado bloqueante: ninguna tarea desde T015 puede iniciar hasta que exista aprobación o excepción registrada; si falta aprobación, detener aquí.
- [ ] T002 Resolver y registrar en `specs/002-despliegue-gcp/plan.md` las decisiones D-01/D-02 sobre Ollama local, Gemini/Vertex, payload permitido y prohibición de texto/PII/resumen/borrador en proveedores externos. Trazabilidad: FR-003, FR-005, FR-007, CC-003, CC-005. Esta tarea no modifica código ni configura proveedores.
- [ ] T003 Resolver y registrar en `specs/002-despliegue-gcp/plan.md` y `specs/002-despliegue-gcp/data-model.md` la decisión D-03 sobre finalidad, campos, acceso, retención, borrado, backups y separación física/lógica de Cloud SQL, RAG y registros de casos. Trazabilidad: FR-004, FR-007, CC-003. Hasta aprobación, no definir persistencia de casos ni RAG personal.
- [ ] T004 Resolver y registrar en `specs/002-despliegue-gcp/plan.md` la decisión D-04 sobre topología Cloud Run, URLs, autenticación, autorización, exposición, checks de salud y relación FastAPI/Streamlit. Trazabilidad: FR-001, FR-002, FR-011, SC-001.
- [ ] T005 Resolver y registrar en `specs/002-despliegue-gcp/plan.md` y `specs/002-despliegue-gcp/contracts/runtime-and-operations.md` las decisiones D-05/D-06/D-07 sobre contrato HTTP existente, `text-multilingual-embedding-002`, ciclo de vida del índice, versión de Python y Docker. No modificar el OpenAPI de fase 001 sin decisión y revisión de compatibilidad. Trazabilidad: FR-003, FR-005, FR-011, CC-002, CC-005.
- [ ] T006 Resolver y registrar en `specs/002-despliegue-gcp/plan.md` las decisiones D-08/D-09 sobre inventario sin valores de secretos, IAM mínimo, identidades runtime, proyecto/región, presupuesto, cuotas y semántica no destructiva de desplegar/apagar/encender. Trazabilidad: FR-006, FR-009, FR-010, SC-004, SC-006.
- [ ] T007 Crear una matriz de trazabilidad final en `specs/002-despliegue-gcp/tasks.md` que relacione FR-001–FR-012, CC-001–CC-005 y SC-001–SC-007 con tareas test-first y tareas de implementación. Trazabilidad: todos los FR, CC y SC.
- [ ] T008 Revisar el contrato base vigente en `specs/001-clasificar-y-redactar-local/contracts/openapi.yaml`; documentar en `specs/002-despliegue-gcp/contracts/runtime-and-operations.md` que no existe `/enviar` ni liberación y que cualquier integración futura debe conservar `aprobado_por` y el digest exacto. Definir, junto con D-10, qué identidad se considera autorizada sin crear un canal de envío. Trazabilidad: FR-008, CC-001, CC-004.

**Gate de salida**: no continuar a ninguna tarea T015 o posterior hasta que T001–T006 tengan aprobación explícita de la persona responsable y T007–T008 estén completos. Este gate no autoriza automáticamente GCP, secretos ni despliegue.

## Phase 2: Fundacional test-first y configuración aislada

**Propósito**: preparar pruebas locales que fallen antes de la implementación, usando dobles y datos sintéticos sin clientes, credenciales ni red reales.

- [ ] T009 [P] Ampliar `tests/conftest.py` con dobles de Ollama, Vertex/Gemini, embeddings, PostgreSQL/pgvector, Secret Manager, IAM y Cloud Run; bloquear toda creación de cliente o red real. Trazabilidad: FR-003, FR-004, FR-006, FR-011, CC-004.
- [ ] T010 [P] Identificar y fijar la versión del corpus de aceptación sintético de fase 001 (`tests/evaluation/fixtures/pqrs_acceptance_40.csv`) para la comparación entre perfiles; crear fixtures adicionales no personales para fuentes aprobadas, vectores, aprobaciones válidas/inválidas y marcadores de fuga en `tests/evaluation/fixtures/`. Trazabilidad: FR-007, FR-012, CC-003, SC-002, SC-005.
- [ ] T011 [P] Escribir pruebas unitarias de configuración en `tests/unit/test_profile_selection.py` para perfil ausente, desconocido, local y gcp, con fallo cerrado y sin fallback silencioso. Trazabilidad: FR-003, FR-011, CC-004, SC-007.
- [ ] T012 [P] Escribir pruebas unitarias de equivalencia en `tests/unit/test_profile_equivalence.py` que comparen clasificación, borrador, `sin fundamento`, revisión y bloqueos entre perfiles usando el mismo corpus sintético. Trazabilidad: FR-005, FR-012, CC-005, SC-002.
- [ ] T013 [P] Escribir pruebas negativas de proveedor/credencial en `tests/unit/test_gcp_failures.py` para Vertex, Cloud SQL, embeddings y Secret Manager indisponibles o mal configurados. Trazabilidad: FR-011, CC-004, SC-007.
- [ ] T014 Ejecutar las pruebas fundacionales en `tests/unit/test_profile_selection.py`, `tests/unit/test_profile_equivalence.py` y `tests/unit/test_gcp_failures.py` y verificar que fallen por los adaptadores/configuración aún ausentes, no por errores de colección. Trazabilidad: FR-003, FR-011, CC-004.

**Checkpoint**: no avanzar a implementación de perfiles, contenedores, bases ni GCP hasta confirmar las aprobaciones T001–T006 y las fallas test-first esperadas de T014.

## Phase 3: User Story 1 - Desplegar FastAPI y Streamlit en Cloud Run (Priority: P1) 🎯 MVP

**Meta**: empaquetar y publicar una interfaz y una API saludables, sin incorporar secretos ni activos innecesarios.

**Prueba independiente**: en entorno de prueba autorizado, ejecutar build y smoke local/cloud con dobles; comprobar `/salud`, FastAPI y Streamlit, ausencia de secretos y fallo observable ante un componente no saludable.

### Tests para US1 — escribir primero

- [ ] T015 [P] [US1] Escribir contrato de contenedor e inicio en `tests/unit/test_container_contract.py` para escucha `0.0.0.0:$PORT`, variables no secretas y fallo si faltan componentes aprobados. Trazabilidad: FR-001, FR-002, FR-011, SC-001.
- [ ] T016 [P] [US1] Escribir prueba de imagen en `tests/unit/test_image_contents.py` que rechace secretos, credenciales, datos sintéticos de PQRS, cachés o dependencias exclusivas de desarrollo. Trazabilidad: FR-002, FR-006, FR-007, SC-004.
- [ ] T017 [P] [US1] Escribir prueba de health/readiness diferenciada en `tests/contract/test_cloud_run_health.py` para FastAPI, Streamlit y dependencias, con estados `ready`, `unavailable` y `not_configured` sin contenido personal. Trazabilidad: FR-001, FR-011, CC-004, SC-001.
- [ ] T018 [P] [US1] Escribir smoke test sintético de punta a punta en `tests/integration/test_gcp_smoke.py` con dobles para clasificación, borrador y UI, sin llamar servicios GCP reales. Trazabilidad: FR-001, FR-012, SC-001, SC-005.
- [ ] T019 [US1] Ejecutar `pytest -q tests/unit/test_container_contract.py tests/unit/test_image_contents.py tests/contract/test_cloud_run_health.py tests/integration/test_gcp_smoke.py` y verificar fallos por Docker, Streamlit y contrato cloud aún ausentes. Trazabilidad: FR-001, FR-002, SC-001.

### Implementación futura de US1

- [ ] T020 [P] [US1] Añadir dependencias aprobadas de interfaz en `pyproject.toml` y fijar la matriz Python/Docker aprobada por D-07. Trazabilidad: FR-002, FR-011.
- [ ] T021 [P] [US1] Crear la interfaz Streamlit aprobada en `streamlit_app.py` consumiendo solamente contratos FastAPI existentes y sin persistir texto personal en la UI. Trazabilidad: FR-001, FR-007, CC-003.
- [ ] T022 [US1] Crear `Dockerfile` multietapa optimizado para FastAPI y Streamlit, usuario no root, escucha `0.0.0.0:$PORT`, exclusión de secretos y dependencias de prueba/dev. Trazabilidad: FR-002, FR-006, SC-004.
- [ ] T023 [P] [US1] Crear `.dockerignore` en la raíz del repositorio excluyendo `.env`, claves, cachés, venv, fixtures de evaluación y artefactos de desarrollo que no deban entrar a la imagen. Verificar los datos sintéticos requeridos por pruebas, sin incluir datos personales. Trazabilidad: FR-002, FR-006, SC-004.
- [ ] T024 [US1] Integrar arranque y salud de FastAPI/Streamlit según la topología aprobada D-04 en `src/pqrs_local/main.py`, `src/pqrs_local/api/routes.py` y `streamlit_app.py`. Trazabilidad: FR-001, FR-011, SC-001.
- [ ] T025 [P] [US1] Crear contrato OpenAPI versionado solo si D-04/D-05 exige cambios, en `specs/002-despliegue-gcp/contracts/openapi.yaml`, sin añadir `/enviar`. Trazabilidad: FR-008, CC-001.
- [ ] T026 [US1] Validar el contenedor con pruebas locales de build y smoke y pasar `tests/unit/test_container_contract.py`, `tests/unit/test_image_contents.py`, `tests/contract/test_cloud_run_health.py` y `tests/integration/test_gcp_smoke.py`. Trazabilidad: FR-001, FR-002, FR-011, FR-012.

**Checkpoint US1**: FastAPI y Streamlit deben ser saludables o reportar degradación observable con dobles; no publicar ni desplegar en GCP hasta la aprobación y gates operativos posteriores.

## Phase 4: User Story 2 - Perfil GCP preservando Ollama local y reglas de negocio (Priority: P1)

**Meta**: separar proveedores y configuración de la lógica local sin cambiar clasificación, fundamento, revisión ni aprobación.

**Prueba independiente**: ejecutar el mismo corpus sintético local/GCP y comparar estados relevantes y controles; verificar selección de Ollama local, Gemini/Vertex GCP y `text-multilingual-embedding-002` aprobado.

### Tests para US2 — escribir primero

- [ ] T027 [P] [US2] Escribir pruebas de contrato de perfil en `tests/unit/test_profile_adapters.py` para `RAG_PERFIL=local|gcp`, ausencia/valor desconocido y ausencia de fallback. Trazabilidad: FR-003, FR-011, CC-004.
- [ ] T028 [P] [US2] Escribir pruebas de adaptadores con dobles en `tests/unit/test_ollama_adapter.py` y `tests/unit/test_vertex_adapter.py`, verificando proveedores y payload mínimo permitido. Trazabilidad: FR-003, FR-005, FR-007, CC-003.
- [ ] T029 [P] [US2] Escribir prueba de embeddings en `tests/unit/test_embedding_adapter.py` para el modelo exacto aprobado, dimensión y manifiesto versionado sin mezclar índices. Trazabilidad: FR-003, FR-005, FR-012.
- [ ] T030 [P] [US2] Escribir prueba de persistencia local en `tests/unit/test_compose_postgres.py` para PostgreSQL/pgvector local y ausencia de texto personal en RAG/logs. Trazabilidad: FR-004, FR-007, CC-003.
- [ ] T031 [P] [US2] Escribir prueba de equivalencia GCP/local en `tests/integration/test_profile_equivalence.py` usando la versión aprobada del corpus `tests/evaluation/fixtures/pqrs_acceptance_40.csv` y dobles, sin comparar igualdad literal de texto generado; reportar aciertos/total por regla o estado relevante. Trazabilidad: FR-005, FR-012, CC-005, SC-002.
- [ ] T032 [P] [US2] Escribir pruebas negativas de fuente, clasificación y generación en `tests/unit/test_gcp_negative_paths.py` para fuentes ausentes, salida inválida, proveedor indisponible y revisión obligatoria. Trazabilidad: FR-011, CC-002, CC-004, SC-007.
- [ ] T033 [US2] Ejecutar las pruebas de US2 y verificar que fallan antes de agregar el selector, Ollama, Vertex, embeddings o base. Trazabilidad: FR-003–FR-005, FR-011, CC-002–CC-005.

### Implementación futura de US2

- [ ] T034 [P] [US2] Implementar el modelo y validación de `RAG_PERFIL` local/gcp sin fallback en `src/pqrs_local/config.py` y `src/pqrs_local/domain/models.py`. Trazabilidad: FR-003, FR-011, CC-004.
- [ ] T035 [P] [US2] Crear el adaptador Ollama local en `src/pqrs_local/adapters/ollama.py`, aislado detrás de una interfaz y con controles de red/logs aprobados. Trazabilidad: FR-003, FR-007.
- [ ] T036 [P] [US2] Completar el adaptador Vertex/Gemini en `src/pqrs_local/adapters/vertex_ai.py`, usando solamente Gemini y payloads controlados aprobados por D-01/D-02. Trazabilidad: FR-003, FR-005, FR-007, CC-003.
- [ ] T037 [P] [US2] Implementar el adaptador de embeddings en `src/pqrs_local/adapters/embeddings.py` con `text-multilingual-embedding-002` aprobado y metadatos modelo/dimensión/versiones. Trazabilidad: FR-003, FR-005, SC-002.
- [ ] T038 [US2] Implementar la fábrica de perfiles en `src/pqrs_local/services/profile.py` y conectar FastAPI sin cambiar los servicios de clasificación, borrado o aprobación. Trazabilidad: FR-003, FR-005, CC-005.
- [ ] T039 [P] [US2] Mantener PostgreSQL/pgvector local en `docker-compose.yml` y configurarlo detrás de una interfaz común sin datos personales ni recursos GCP. Trazabilidad: FR-004, FR-007, CC-003.
- [ ] T040 [P] [US2] Crear el adaptador Cloud SQL PostgreSQL/pgvector en `src/pqrs_local/adapters/cloud_sql.py` solo después de D-03, sin crear tablas de casos personales ni mezclar índices. Trazabilidad: FR-004, FR-007, CC-003.
- [ ] T041 [P] [US2] Conectar RAG y vectores versionados en `src/pqrs_local/services/rag.py` y `src/pqrs_local/adapters/pgvector_store.py`, admitiendo únicamente fuentes aprobadas. Trazabilidad: FR-007, CC-002, CC-003.
- [ ] T042 [US2] Conservar en `src/pqrs_local/services/drafting.py`, `src/pqrs_local/services/draft_policy.py` y `src/pqrs_local/api/routes.py` estados, citas, `sin fundamento`, revisión y bloqueo existentes. Trazabilidad: FR-005, FR-008, CC-002.
- [ ] T043 [US2] Ejecutar las pruebas US2 y completar la equivalencia de perfiles en `tests/unit/test_profile_adapters.py`, `tests/unit/test_profile_equivalence.py` y `tests/integration/test_profile_equivalence.py`. Trazabilidad: FR-003, FR-005, FR-012, CC-005, SC-002.

**Checkpoint US2**: ambos perfiles pasan equivalencia sintética y controles; GCP solo recibe payloads aprobados, RAG solo contiene conocimiento aprobado y no existe cambio de lógica de negocio.

## Phase 5: User Story 3 - Operación segura, idempotente y privada (Priority: P1)

**Meta**: desplegar, apagar y encender de manera repetible con Secret Manager/IAM mínimo y conservación de datos persistentes.

**Prueba independiente**: ejecutar deploy/apagado/arranque dos veces en entorno autorizado y con dobles; verificar convergencia, ausencia de secretos/fugas y bloqueo positivo/negativo de aprobación.

### Tests para US3 — escribir primero

- [ ] T044 [P] [US3] Escribir pruebas unitarias de aprobación en `tests/unit/test_gcp_approval.py` para aprobador ausente, inválido, ambiguo y digest distinto en el perfil GCP. Trazabilidad: FR-008, CC-001, SC-003.
- [ ] T045 [P] [US3] Escribir prueba de privacidad GCP en `tests/unit/test_gcp_privacy.py` que inspeccione payloads, logs, RAG, imágenes y almacenamiento con marcadores sintéticos únicos. Trazabilidad: FR-007, CC-003, SC-005.
- [ ] T046 [P] [US3] Escribir pruebas Secret Manager/IAM en `tests/unit/test_gcp_secrets.py` para secreto ausente, identidad sin permiso, rotación y ausencia total de valores en salida/log. Trazabilidad: FR-006, CC-003, SC-004.
- [ ] T047 [P] [US3] Escribir pruebas de scripts de infraestructura en `tests/unit/test_deploy_scripts.py` para segunda ejecución, recursos parciales, apagado activo y conservación de Cloud SQL/Secret Manager. Trazabilidad: FR-009, FR-010, SC-006.
- [ ] T048 [P] [US3] Escribir pruebas de integración de indisponibilidad en `tests/integration/test_gcp_negative_paths.py` para Cloud SQL, Vertex, Secret Manager, red, configuración e IAM. Trazabilidad: FR-011, CC-004, SC-007.
- [ ] T049 [US3] Ejecutar las pruebas US3 y verificar que fallen por scripts, secretos, protección e integración GCP aún no implementados. Trazabilidad: FR-006–FR-011, CC-001, CC-003, CC-004.

### Implementación futura de US3

- [ ] T050 [P] [US3] Completar `src/pqrs_local/adapters/google_credentials.py` para leer Secret Manager mediante identidad/ADC aprobada y nunca registrar, mostrar o persistir valores secretos. Trazabilidad: FR-006, SC-004.
- [ ] T051 [P] [US3] Definir política de IAM mínimo e inventario no secreto en `infra/gcp/iam.yaml` y `infra/gcp/secrets.yaml` después de D-08; no incluir valores. Trazabilidad: FR-006, SC-004.
- [ ] T052 [P] [US3] Implementar las guardas de aprobación GCP en `src/pqrs_local/services/approval.py` para rechazar `aprobado_por` ausente, inválido o disociado del digest exacto antes de cualquier liberación futura. Trazabilidad: FR-008, CC-001, CC-004, SC-003.
- [ ] T053 [P] [US3] Completar guardas de privacidad e inyección en `src/pqrs_local/services/input_safety.py` y `src/pqrs_local/observability/privacy.py`, sin registrar texto/PII ni resumirlo a logs. Trazabilidad: FR-007, CC-003, CC-004.
- [ ] T054 [US3] Crear infraestructura declarativa GCP con Cloud Run, Cloud SQL/pgvector, redes, Secret Manager e IAM aprobados en `infra/gcp/`, sin IDs, secretos ni valores sensibles versionados. Trazabilidad: FR-004, FR-006, FR-009, FR-010.
- [ ] T055 [US3] Crear script idempotente de despliegue en `scripts/deploy_gcp.ps1` que valide aprobación, variables no secretas, recursos parciales y readiness; repetirlo debe converger sin duplicar ni destruir datos. Trazabilidad: FR-009, SC-001, SC-006.
- [ ] T056 [US3] Crear script idempotente de apagado en `scripts/shutdown_gcp.ps1` que detenga únicamente recursos de ejecución aprobados y conserve Cloud SQL, secretos y configuración. Trazabilidad: FR-010, SC-006.
- [ ] T057 [US3] Crear script idempotente de arranque en `scripts/start_gcp.ps1` que restaure servicios, espere salud y no reconstruya bases, secretos ni índices. Trazabilidad: FR-010, SC-006.
- [ ] T058 [P] [US3] Crear entrada Compose local de PostgreSQL/pgvector en `docker-compose.yml` y perfiles de variables no secretas en `.env.example`, sin requerir GCP ni credenciales en el perfil local. Trazabilidad: FR-004, FR-006.
- [ ] T059 [US3] Ejecutar las pruebas US3, la suite completa y las comprobaciones negativas con dobles; no ejecutar recursos GCP reales en este lote sin autorización separada. Trazabilidad: FR-006–FR-012, CC-001, CC-003, CC-004, SC-003–SC-007.

**Checkpoint US3**: scripts y perfiles pasan idempotencia y privacidad con dobles; credenciales y datos solo aparecen en canales aprobados; ninguna liberación puede eludir `aprobado_por` y digest.

## Phase 6: Evidencia, operación cloud autorizada y documentación

**Propósito**: registrar solo después de aprobación separada y ejecución segura; esta fase no autoriza ningún recurso ni secreto por sí misma.

- [ ] T060 [P] Documentar los pasos locales por perfil, variables no secretas, Docker/Compose y comandos de prueba en `specs/002-despliegue-gcp/quickstart.md`. Trazabilidad: FR-003, FR-004, SC-001.
- [ ] T061 [P] Crear el runbook de operación GCP en `docs/runbook-despliegue-gcp.md` con aprobación previa, proyecto/región, despliegue, apagado, arranque, reversión, presupuesto y no borrado de datos. Trazabilidad: FR-009, FR-010, FR-011, SC-001, SC-006.
- [ ] T062 [P] Documentar inventario y rotación de secretos, identidad, permisos, auditoría y respuesta a secretos ausentes en `docs/secretos-gcp.md`. Trazabilidad: FR-006, CC-003, SC-004.
- [ ] T063 [P] Registrar identificador/versión del corpus aprobado, matriz de equivalencia con numerador/denominador, casos sintéticos, resultados de privacidad y aprobación en `specs/002-despliegue-gcp/evidence/` sin texto real de PQRS ni datos personales. Trazabilidad: FR-007, FR-012, CC-003, SC-002, SC-003, SC-005.
- [ ] T064 Ejecutar dos veces en un entorno GCP autorizado las operaciones de despliegue, apagado y arranque —solo después de T001–T008 y T054–T059, más autorización cloud separada— y registrar resultados sintéticos, salud y conservación de recursos en `specs/002-despliegue-gcp/evidence/gcp-operations.md`. Trazabilidad: FR-009, FR-010, SC-006.
- [ ] T065 Ejecutar smoke y equivalencia GCP autorizados contra datos sintéticos —solo después de T001–T008, T026, T043 y T059, más autorización cloud separada— y registrar resultados sin secretos ni texto personal en `specs/002-despliegue-gcp/evidence/gcp-validation.md`. Trazabilidad: FR-001, FR-003, FR-011, FR-012, SC-001, SC-002, SC-007.
- [ ] T066 Ejecutar el runbook después de T064–T065, validar monitoreo mínimo y reversión documentada, y confirmar en `docs/runbook-despliegue-gcp.md` que ninguna prueba cloud transfirió PQRS/PII a RAG/logs. Trazabilidad: FR-007, FR-011, CC-003, CC-004.

## Phase 7: Pulido y comprobación final

**Propósito**: cerrar calidad, privacidad, trazabilidad y consistencia sin cambiar especificación ni lógica de negocio.

- [ ] T067 [P] Revisar que todas las variables, nombres de modelos y rutas coincidan con `specs/002-despliegue-gcp/quickstart.md`, `specs/001-clasificar-y-redactar-local/contracts/openapi.yaml` y el código sin valores sensibles. Trazabilidad: FR-003, FR-005, FR-006.
- [ ] T068 [P] Revisar que no existan claves, tokens, IDs reales ni contenido de PQRS en imágenes, repositorio, logs, fixtures y documentación; registrar el resultado sin incluir hallazgos sensibles en `specs/002-despliegue-gcp/evidence/privacy-validation.md`. Trazabilidad: FR-006, FR-007, CC-003, SC-004, SC-005.
- [ ] T069 Ejecutar la suite completa mediante `venv/Scripts/python.exe -m pytest -q` con `PYTHONPATH=src`, asegurando dobles cloud activos y rechazo de red real. Trazabilidad: todos los FR y CC aplicables.
- [ ] T070 Verificar en `src/pqrs_local/api/routes.py` y `specs/001-clasificar-y-redactar-local/contracts/openapi.yaml` que no exista ruta de envío y que todo canal futuro conserve aprobación y digest exactos. Trazabilidad: FR-008, CC-001.
- [ ] T071 Reconciliar `specs/002-despliegue-gcp/spec.md`, `plan.md`, `research.md`, `data-model.md`, `quickstart.md` y `tasks.md`, conservando el estado `Draft` hasta aprobación formal. Trazabilidad: principio I, FR-001–FR-012.
- [ ] T072 Preparar el reporte final de evidencia sin datos personales en `specs/002-despliegue-gcp/evidence/validation-summary.md` y confirmar qué criterios SC están probados, pendientes o bloqueados. Trazabilidad: SC-001–SC-007.

## Dependencias y orden de ejecución

- **Gate 0 (T001–T008)**: bloquea todas las tareas T015 y posteriores. Aprobar la arquitectura, datos, secretos, topología, identidad de aprobación y operación es prerrequisito para GCP, implementación y despliegue.
- **Phase 1 → Phase 2**: T001–T008 antes de los dobles y pruebas fundacionales; T009–T014 siguen test-first.
- **US1**: T015–T019 preceden T020–T026. Streamlit no debe implementarse ni desplegarse antes de la topología D-04.
- **US2**: T027–T033 preceden T034–T043. Ollama/Vertex/embeddings se implementan detrás de perfiles; Cloud SQL no inicia sin D-03 y el índice no mezcla modelos.
- **US3**: T044–T049 preceden T050–T059. Secret Manager/IAM y scripts no deben existir ni ejecutarse antes de D-08/D-09.
- **Documentación cloud**: T060–T063 pueden redactarse en paralelo; T064–T066 dependen de sus prerrequisitos indicados, de T054–T059 cuando aplique y de autorización GCP separada.
- **La suite final** depende de T069 y no sustituye aprobación humana ni ejecución cloud autorizada.

## Matriz resumida de trazabilidad

| Requisito | Tareas principales |
|---|---|
| FR-001–FR-002 | T015–T026, T060–T066 |
| FR-003–FR-005 | T002, T005, T011–T012, T027–T043 |
| FR-004, FR-007 | T003, T030, T039–T041, T058 |
| FR-006 | T006, T016, T050–T051, T062, T068 |
| FR-008 | T008, T044, T052, T070 |
| FR-009–FR-010 | T006, T047, T054–T057, T064 |
| FR-011–FR-012 | T013, T018, T032, T048, T065 |
| CC-001 | T008, T044, T052, T070 |
| CC-002 | T005, T032, T041–T042 |
| CC-003 | T003, T010, T041, T045, T053, T068 |
| CC-004 | T011, T013, T017, T032, T048, T053 |
| CC-005 | T012, T034–T038, T043 |
| SC-001 | T017–T018, T024, T061, T065 |
| SC-002 | T010, T031, T043, T063, T065 |
| SC-003 | T044, T052, T063 |
| SC-004 | T016, T046, T050, T068 |
| SC-005 | T018, T045, T063, T068 |
| SC-006 | T047, T055–T057, T064 |
| SC-007 | T013, T032, T048, T065 |

## Oportunidades de paralelismo

- T002–T006 pueden resolverse en paralelo una vez registrada T001, si responsables distintos poseen autoridad sobre datos, arquitectura, modelos, secretos y operación.
- Después del gate, T009–T013 pueden crearse en paralelo en archivos distintos.
- En US1, T015–T018 se pueden escribir en paralelo; T020–T023 son también paralelos después de aprobar dependencias y topología.
- En US2, T027–T032 son pruebas paralelas; T034–T037 y T039–T041 pueden implementarse en paralelo en archivos separados después de D-01–D-03.
- En US3, T044–T048 son pruebas paralelas; T050–T053 y T055–T058 se pueden ejecutar en lotes distintos si no comparten archivos.
- T060–T063 permiten documentación paralela; las pruebas cloud T064–T066 requieren autorización y ejecución secuencial.

## Estrategia MVP

1. Resolver T001–T008 y conservar el estado `Draft`.
2. Preparar el bloque fundacional test-first T009–T014 sin tocar aplicación ni GCP.
3. MVP controlado = US1: contenedor FastAPI/Streamlit saludable con dobles y sin secretos.
4. Agregar US2 solo después de aprobar proveedores, datos y modelo de embeddings.
5. Agregar US3 solo después de aprobar IAM, Secret Manager, Cloud SQL y operación.
6. Ejecutar cloud/producción únicamente en Fase 6, después de autorización separada y sin datos reales.

## Verificación constitucional

- Ninguna tarea declara completa una aprobación por inferencia; el gate T001 exige decisión explícita de la persona responsable.
- Ningún texto/PII, resumen o borrador se escribe en RAG/logs ni se envía a Vertex sin excepción aprobada.
- Todo borrador que no tenga fuente verificable conserva `sin fundamento`, revisión y bloqueo.
- Cualquier liberación futura exige `aprobado_por` válido asociado al digest del texto final exacto.
- Configuración inválida o proveedor/base/secreto/red no disponibles producen estado observable y fallo seguro.
- Los scripts deben ser idempotentes y nunca destruir Cloud SQL, secretos, índices ni configuración persistente al apagar.
- La ejecución cloud queda bloqueada hasta aprobar D-01–D-10 y disponer de autorización, proyecto, presupuesto y datos sintéticos.
