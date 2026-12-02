# Tasks: Despliegue temporal del producto aceptado en GCP

**Input**: `specs/002-despliegue-gcp/plan.md`, `spec.md`, `research.md`, `data-model.md`, `quickstart.md` y `contracts/runtime-and-operations.md`

**Estado**: `specs/002-despliegue-gcp/spec.md` permanece en estado `Draft`. Este archivo crea una lista futura ejecutable y no aprueba gates, modifica código/especificaciones ni autoriza operaciones reales en GCP.

**Constitución**: v2.0.0.

**Alcance**: integrar solamente el FastAPI y Streamlit ya implementados y aceptados localmente en fase 1, conservando su lógica, contratos y controles. Cambiar únicamente configuración y adaptadores de Ollama/PostgreSQL/pgvector a Vertex AI/Cloud SQL/Secret Manager. No crear FastAPI, Streamlit, lógica de negocio, reglas o controles por primera vez en fase 2.

**Ciclo obligatorio**: separar autorización local, autorización cloud y ejecución; luego `autorizar -> desplegar -> verificar -> destruir -> verificar destrucción`. No existe apagado/encendido reversible ni conservación de recursos. Después de toda prueba, demostración, fallo o terminación anticipada, debe alcanzarse `delete_all` y quedar únicamente evidencia sintética local.

**Tests**: test-first obligatorio para configuración, adaptadores, paridad, privacidad, aprobación, fallos seguros y destrucción. Escribir cada prueba antes de su implementación y confirmar que falla por funcionalidad ausente.

## Phase 1: Prerrequisitos y planificación

**Propósito**: fijar alcance, responsables y decisiones sin implementar ni operar GCP.

- [ ] T001 Revisar `specs/002-despliegue-gcp/spec.md` y confirmar que el estado sigue siendo `Draft`, sin modificar su alcance ni contenido en `specs/002-despliegue-gcp/spec.md`.
- [ ] T002 Crear la matriz de puertas y responsables en `specs/002-despliegue-gcp/plan.md` separando aprobación local, autorización cloud, operación, verificación y destrucción.
- [ ] T003 Identificar en `specs/002-despliegue-gcp/plan.md` las decisiones operativas pendientes sin asumir proyecto, región, cuotas, tamaño, identidad o recursos GCP.
- [ ] T004 Verificar en implementación y pruebas que `specs/002-despliegue-gcp/contracts/runtime-and-operations.md` se cumple como ciclo único autorización→despliegue→verificación→destrucción→verificación y que apagado/encendido nunca sustituye `delete_all`.
- [ ] T005 Registrar en `specs/002-despliegue-gcp/research.md` una matriz de resolución local/GCP que preserve una sola implementación de FastAPI, Streamlit y negocio.
- [ ] T006 Documentar en `specs/002-despliegue-gcp/data-model.md` las entidades de operación temporal, allowlist exhaustiva, confirmación exacta y evidencia sintética local.
- [ ] T007 [P] Revisar `specs/001-clasificar-y-redactar-local/contracts/openapi.yaml` y fijarlo como baseline HTTP inmutable para fase 2 sin agregar rutas de liberación o envío.
- [ ] T008 [P] Revisar `specs/001-clasificar-y-redactar-local/quickstart.md` y asociar el producto candidato a versiones exactas de FastAPI y Streamlit localmente aceptados.

**Gate de salida**: no iniciar tareas de implementación hasta que T001–T008 estén documentados y exista decisión formal de continuar.

## Phase 2: Gate local y precondiciones de aceptación

**Propósito**: demostrar que el producto de fase 1 ya está implementado y aceptado antes de solicitar GCP.

- [ ] T009 Confirmar que `streamlit_app.py`, Docker Compose local, Ollama y PostgreSQL/pgvector existen como componentes reales de fase 1 antes de considerar fase 2 en `specs/002-despliegue-gcp/evidence/local-gate.md`.
- [ ] T010 Obtener y registrar la versión exacta del producto, FastAPI, Streamlit, contrato HTTP y corpus evaluado en `specs/002-despliegue-gcp/evidence/local-gate.md`.
- [ ] T011 Verificar que la evidencia local incluye al menos 40 PQRS sintéticas etiquetadas para la misma versión candidata en `specs/002-despliegue-gcp/evidence/local-gate.md`.
- [ ] T012 Verificar una precisión global de clasificación mayor o igual a 85 % en `specs/002-despliegue-gcp/evidence/local-gate.md`.
- [ ] T013 Verificar que todas las citas son válidas y trazables a fragmentos aprobados, vigentes y verificables en `specs/002-despliegue-gcp/evidence/local-gate.md`.
- [ ] T014 Verificar que cero borradores sin fundamento o afirmaciones no respaldadas fueron liberados y registrar el resultado en `specs/002-despliegue-gcp/evidence/local-gate.md`.
- [ ] T015 Verificar pruebas aprobadas de privacidad sin texto personal de PQRS en RAG, logs, artefactos o evidencia en `specs/002-despliegue-gcp/evidence/local-gate.md`.
- [ ] T016 Verificar pruebas aprobadas de aprobación exacta para aprobador ausente, ambiguo, inválido y texto final alterado en `specs/002-despliegue-gcp/evidence/local-gate.md`.
- [ ] T017 Verificar que FastAPI y Streamlit pasan salud e integración local por HTTP y registrar ambas versiones en `specs/002-despliegue-gcp/evidence/local-gate.md`.
- [ ] T018 Crear una prueba ejecutable que rechace evidencia ausente, incompleta, de otra versión o con umbral fallido en `tests/unit/test_local_acceptance_gate.py`.
- [ ] T019 Ejecutar `venv/Scripts/python.exe -m pytest -q tests/unit/test_local_acceptance_gate.py` y confirmar que falla hasta implementar la validador del gate local.
- [ ] T020 Implementar el validador puro del gate local sin acceder a GCP ni proveedores remotos en `app/servicios/evaluacion.py`.
- [ ] T021 Ejecutar el validador y la prueba de gate local hasta obtener bloqueo cerrado ante cualquier condición incompleta en `tests/unit/test_local_acceptance_gate.py`.

**Gate de salida**: toda tarea cloud permanece bloqueada hasta T009–T021, una decisión explícita de elegibilidad y evidencia versionada asociada al mismo paquete FastAPI/Streamlit.

## Phase 3: Fundación test-first y aislamiento de proveedores

**Propósito**: preparar dobles y contratos antes de implementar adaptadores o infraestructura.

- [ ] T022 [P] Ampliar `tests/conftest.py` con dobles bloqueantes de Vertex AI, Cloud SQL, embeddings, Secret Manager, Cloud Run y red, sin clientes ni credenciales reales.
- [ ] T023 [P] Fijar un corpus sintético versionado de al menos 40 PQRS en `tests/evaluacion/fixtures/` y excluir todo texto real, PII y secreto.
- [ ] T024 [P] Crear fixtures sintéticos de fuentes aprobadas, vencidas, ausentes y no aprobadas en `tests/evaluacion/fixtures/`.
- [ ] T025 [P] Crear fixtures sintéticos de aprobación válida, aprobador ausente, aprobador ambiguo y texto final alterado en `tests/evaluacion/fixtures/`.
- [ ] T026 [P] Escribir pruebas de configuración que rechacen perfil ausente, desconocido o incompleto en `tests/unit/test_profile_selection.py`.
- [ ] T027 Ejecutar `venv/Scripts/python.exe -m pytest -q tests/unit/test_profile_selection.py` y confirmar la falla inicial por selector y adaptadores aún ausentes.
- [ ] T028 [P] Escribir pruebas de equivalencia local/GCP sobre el mismo corpus sintético en `tests/integracion/test_profile_equivalence.py`.
- [ ] T029 [P] Escribir pruebas de fallos seguros de proveedores, red, identidad y Secret Manager en `tests/unit/test_gcp_failures.py`.
- [ ] T030 [P] Escribir pruebas de privacidad que detecten PII, texto de PQRS, secretos o credenciales en RAG, logs, artefactos y evidencia en `tests/unit/test_privacy_guards.py`.
- [ ] T031 Ejecutar las pruebas fundacionales y confirmar fallas test-first antes de implementar interfaces GCP en `tests/unit/test_profile_selection.py`, `tests/unit/test_gcp_failures.py` y `tests/unit/test_privacy_guards.py`.

**Checkpoint**: no crear configuración GCP, contenedores, Cloud SQL, secretos, servicios o scripts destructivos hasta pasar los gates T001–T021 y las fallas test-first esperadas.

## Phase 4: User Story 1 - Preservar y verificar el paquete local aceptado (Priority: P1) 🎯 MVP

**Goal**: asegurar que fase 2 recibe únicamente dos artefactos locales ya aceptados y no implementa Streamlit/FastAPI por primera vez.

**Independent Test**: rechazar un paquete incompleto o versión distinta y comprobar que FastAPI/Streamlit locales pasan contrato y salud por HTTP sin GCP.

### Tests for User Story 1 — escribir primero

- [ ] T032 [P] [US1] Escribir prueba de paquete que exige FastAPI, Streamlit, versión de contrato y evidencia local en `tests/unit/test_accepted_product.py`.
- [ ] T033 [P] [US1] Escribir prueba que impida implementar o duplicar lógica de Streamlit/FastAPI desde fase 2 en `tests/unit/test_phase_scope.py`.
- [ ] T034 [P] [US1] Escribir prueba de contrato HTTP contra `specs/001-clasificar-y-redactar-local/contracts/openapi.yaml` en `tests/contrato/test_local_product_contract.py`.
- [ ] T035 [US1] Ejecutar las pruebas US1 en `tests/unit/test_accepted_product.py`, `tests/unit/test_phase_scope.py` y `tests/contrato/test_local_product_contract.py` y confirmar que fallan mientras el paquete aceptado no esté registrado como entrada inmutable.

### Implementation for User Story 1

- [ ] T036 [P] [US1] Implementar el descriptor de `ProductoLocalAceptado` con versiones, contrato y evidencia en `app/dominio/accepted_product.py`.
- [ ] T037 [P] [US1] Implementar validación de continuidad de FastAPI/Streamlit y consumo HTTP de Streamlit contra FastAPI en `app/servicios/accepted_product_validator.py`.
- [ ] T038 [US1] Conectar el descriptor a la carga de perfil sin crear reglas o interfaz nueva en `app/config.py`.
- [ ] T039 [US1] Ejecutar las pruebas US1 y confirmar que un paquete incompleto o de otra versión permanece bloqueado en `tests/unit/test_accepted_product.py` y `tests/unit/test_phase_scope.py`.

**Checkpoint US1**: solo un par FastAPI/Streamlit aceptado y versionado puede continuar; no se ejecuta GCP ni se crea infraestructura.

## Phase 5: User Story 2 - Adaptar proveedores GCP sin cambiar negocio (Priority: P1)

**Goal**: implementar únicamente adaptadores/configuración para Gemini, embeddings, Cloud SQL/pgvector y Secret Manager detrás del mismo código de negocio.

**Independent Test**: con dobles, ejecutar el mismo corpus local/GCP y comparar contratos, citas, `sin fundamento`, revisión y bloqueo de aprobación.

### Tests for User Story 2 — escribir primero

- [ ] T040 [P] [US2] Escribir pruebas de `RAG_PERFIL=local|gcp`, perfil ausente y perfil desconocido en `tests/unit/test_profile_selection.py`.
- [ ] T041 [P] [US2] Escribir pruebas del adaptador Ollama local y su interfaz común en `tests/unit/test_ollama_adapter.py`.
- [ ] T042 [P] [US2] Escribir pruebas del adaptador Vertex/Gemini con payload mínimo y sin PII en `tests/unit/test_vertex_adapter.py`.
- [ ] T043 [P] [US2] Escribir pruebas del modelo exacto `text-multilingual-embedding-002` y metadatos de índice en `tests/unit/test_embedding_adapter.py`.
- [ ] T044 [P] [US2] Escribir pruebas de PostgreSQL/pgvector local y Cloud SQL sintético con exclusión de casos personales en `tests/unit/test_persistence_adapters.py`.
- [ ] T045 [P] [US2] Escribir pruebas de citación, fuente ausente/vencida/no aprobada y resultado exacto `sin fundamento` en `tests/unit/test_grounding_parity.py`.
- [ ] T046 [P] [US2] Escribir pruebas de aprobación exacta para el perfil GCP sin omisiones ni rutas alternativas en `tests/unit/test_gcp_approval.py`.
- [ ] T047 [US2] Ejecutar las pruebas US2 y confirmar que fallan por adaptadores/perfiles aún ausentes.

### Implementation for User Story 2

- [ ] T048 [P] [US2] Implementar selección estricta de perfil y fallo cerrado sin fallback silencioso en `app/config.py`.
- [ ] T049 [P] [US2] Completar el adaptador Ollama local detrás de una interfaz reemplazable en `app/adaptadores/llm_ollama.py`.
- [ ] T050 [P] [US2] Implementar el adaptador Vertex/Gemini con Gemini y payload sintético aprobado en `app/adaptadores/llm_vertex.py`.
- [ ] T051 [P] [US2] Implementar el adaptador de embeddings con `text-multilingual-embedding-002` y metadatos de modelo/dimensión en `app/adaptadores/emb_ollama.py`.
- [ ] T052 [P] [US2] Implementar el adaptador Cloud SQL PostgreSQL/pgvector limitado a conocimiento aprobado y datos sintéticos efímeros en `app/adaptadores/db.py`.
- [ ] T053 [P] [US2] Implementar referencias de Secret Manager sin almacenar valores en código, Git, logs o imágenes en `app/config.py`.
- [ ] T054 [US2] Conectar la fábrica de perfiles a servicios existentes sin modificar clasificación, borrador, taxonomía o aprobación en `app/config.py`.
- [ ] T055 [US2] Conservar citación, `sin fundamento`, revisión humana y aprobación exacta en `app/servicios/borrador.py` y `app/servicios/aprobacion.py`.
- [ ] T056 [US2] Ejecutar el corpus sintético local/GCP y registrar equivalencia sin comparar texto no determinista como fundamento para aflojar controles en `tests/integracion/test_profile_equivalence.py`.
- [ ] T057 [US2] Ejecutar las pruebas US2 y bloquear aceptación ante cualquier diferencia de contrato, cita, fundamento o aprobación en `tests/unit/test_profile_selection.py`, `tests/unit/test_grounding_parity.py` y `tests/unit/test_gcp_approval.py`.

**Checkpoint US2**: GCP usa únicamente adaptadores/configuración y dobles aprobados; ninguna divergencia funcional puede liberar contenido o omitir aprobación.

## Phase 6: User Story 3 - Deploy→verify→destroy idempotente (Priority: P1)

**Goal**: diseñar e implementar una operación temporal y destructiva que proteja proyecto, recursos ajenos y el estado `delete_all`.

**Independent Test**: con dobles y, posteriormente solo con autorización separada, desplegar sintéticamente, verificar y ejecutar destroy al menos dos veces; comprobar cero recursos objetivo y ningún cambio ajeno.

### Tests for User Story 3 — escribir primero

- [ ] T058 [P] [US3] Escribir pruebas de preautorización que bloqueen operación real sin gate local, autorización cloud, proyecto exacto o allowlist confirmada en `tests/unit/test_cloud_authorization_gate.py`.
- [ ] T059 [P] [US3] Escribir pruebas de configuración no secretal, identidad mínima y Secret Manager sin fuga de valores en `tests/unit/test_gcp_secrets.py`.
- [ ] T060 [P] [US3] Escribir pruebas de despliegue parcial e idempotencia para FastAPI/Streamlit, Cloud Run, Cloud SQL y dependencias en `tests/unit/test_deploy_idempotency.py`.
- [ ] T061 [P] [US3] Escribir pruebas de destroy con proyecto incorrecto, confirmación ambigua, allowlist incompleta y recurso ajeno en `tests/unit/test_destroy_guardrails.py`.
- [ ] T062 [P] [US3] Escribir pruebas de parcial/missing en destroy: recurso ya inexistente, lista parcial y segunda ejecución convergente en `tests/unit/test_destroy_idempotency.py`.
- [ ] T063 [P] [US3] Escribir pruebas exhaustivas de cobertura destructiva para Cloud Run, Cloud SQL, secretos/versiones, imágenes/artefactos, almacenamiento, redes, identidades y auxiliares en `tests/unit/test_destroy_allowlist.py`.
- [ ] T064 [P] [US3] Escribir pruebas de terminación anticipada y limpieza de prueba/demo/fallo en `tests/integracion/test_delete_all_lifecycle.py`.
- [ ] T065 [P] [US3] Escribir pruebas de evidencia final que excluyan PII, texto real de PQRS, secretos, credenciales e imágenes en `tests/unit/test_retained_evidence.py`.
- [ ] T066 [US3] Ejecutar las pruebas US3 en `tests/unit/test_cloud_authorization_gate.py`, `tests/unit/test_destroy_guardrails.py`, `tests/unit/test_destroy_idempotency.py` y `tests/integracion/test_delete_all_lifecycle.py` y confirmar que fallan antes de existir scripts, allowlist, inventario o destrucción.

### Implementation for User Story 3

- [ ] T066b [US3] (ajuste del 1/12/2026) Escribir `infra/apagar.sh` (min 0 y Cloud SQL `activation-policy NEVER`; evidencia en `docs/informes/apagado.md`) y `infra/encender.sh` (Cloud SQL `ALWAYS` y `/salud` con reintentos) para dejar el servicio apagado entre la clase de nube y el Demo Day; `destruir.sh` se usa solo después del Demo Day.
- [ ] T067 [P] [US3] Implementar el gate único de ejecución local/cloud con autorización separada y proyecto exacto en `infra/authorization_gate.py`.
- [ ] T068 [P] [US3] Implementar el registro de operación temporal y estado de ciclo en `infra/operation_state.py`.
- [ ] T069 [P] [US3] Implementar el modelo canónico de inventario y allowlist exhaustiva de recursos creados por fase en `infra/resource_allowlist.py`.
- [ ] T070 [P] [US3] Implementar confirmación inequívoca que vincule proyecto exacto y allowlist exacta antes de destruir en `infra/destroy_confirmation.py`.
- [ ] T071 [P] [US3] Implementar preflight que compare proyecto, autorización, inventario y propiedad inequívoca sin cambiar recursos en `infra/destroy_preflight.py`.
- [ ] T072 [US3] Implementar el despliegue declarativo de los dos artefactos locales aceptados a Cloud Run en `infra/gcp/cloud_run.yaml`.
- [ ] T073 [US3] Implementar la configuración de Cloud SQL PostgreSQL/pgvector limitada a conocimiento aprobado y datos sintéticos en `infra/gcp/cloud_sql.yaml`.
- [ ] T074 [P] [US3] Implementar referencias de Secret Manager e IAM de mínimo privilegio en `infra/gcp/secrets-and-iam.yaml`.
- [ ] T075 [P] [US3] Implementar el inventario de artefactos, imágenes, almacenamiento, red e identidades creadas por fase en `infra/gcp/resource-inventory.yaml`.
- [ ] T076 [US3] Crear un script local-only de deploy→verify que rechace autorización/gate faltantes y escriba inventario antes de usar recursos en `scripts/deploy_verify_gcp.ps1`.
- [ ] T077 [US3] Crear un script destroy idempotente por proyecto exacto y allowlist que falle cerrado ante ambigüedad y cubra todos los tipos de recurso creados en `scripts/destroy_gcp.ps1`.
- [ ] T078 [US3] Añadir manejo de fallo, interrupción y terminación anticipada que invoque destroy automáticamente y termine solo en `delete_all` en `scripts/destroy_gcp.ps1`.
- [ ] T079 [US3] Implementar verificación posterior que confirme IDs ausentes, cero recursos facturables residuales y ausencia de cambios ajenos en `scripts/verify_destroy_gcp.ps1`.
- [ ] T080 [US3] Ejecutar todas las pruebas US3 con dobles y verificar la convergencia de destroy repetido sin ejecutar GCP real en `tests/unit/test_destroy_guardrails.py`, `tests/unit/test_destroy_idempotency.py` y `tests/integracion/test_delete_all_lifecycle.py`.

**Checkpoint US3**: no queda ningún modo conservador, de apagado/encendido ni de preservación de datos; todo final termina en `delete_all`.

## Phase 7: Ejecución GCP autorizada separada

**Propósito**: reservar las operaciones reales para después de autorización explícita; estas tareas no se marcan completas ni se ejecutan por la generación de este backlog.

- [ ] T081 Obtener autorización separada, vigente y escrita para el proyecto exacto y la operación GCP en `specs/002-despliegue-gcp/evidence/gcp-authorization.md`.
- [ ] T082 Confirmar con la persona responsable el proyecto exacto, región autorizada y allowlist exhaustiva antes de desplegar en `specs/002-despliegue-gcp/evidence/gcp-authorization.md`.
- [ ] T083 Ejecutar el gate local completo y bloquear si falta evidencia, versión o alguna condición >=40/85/citas/cero liberados/privacidad/aprobación en `specs/002-despliegue-gcp/evidence/local-gate.md`.
- [ ] T084 Autorizar de forma explícita el inventario de Cloud Run, Cloud SQL, Secret Manager, imágenes/artefactos, almacenamiento, red e identidades en `specs/002-despliegue-gcp/evidence/gcp-authorization.md`.
- [ ] T085 Ejecutar solamente con datos sintéticos el ciclo desplegar→verificar con `scripts/deploy_verify_gcp.ps1` y registrar resultados agregados localmente en `specs/002-despliegue-gcp/evidence/gcp-validation.md`.
- [ ] T086 Ejecutar destroy con confirmación exacta de proyecto y allowlist usando `scripts/destroy_gcp.ps1` después de toda prueba/demo/early stop.
- [ ] T087 Ejecutar `scripts/verify_destroy_gcp.ps1` y registrar cero recursos fase-002 restantes y cero cambios fuera de la allowlist en `specs/002-despliegue-gcp/evidence/destroy-validation.md`.
- [ ] T088 Repetir destroy sobre el entorno parcial o ya vacío y confirmar convergencia, idempotencia y no recreación en `specs/002-despliegue-gcp/evidence/destroy-validation.md`.
- [ ] T089 Ejecutar una verificación final que excluya PII, secretos, credenciales, imágenes, artefactos y texto real de PQRS en `specs/002-despliegue-gcp/evidence/privacy-validation.md`.

**Gate operativo**: si T081–T084 no están vigentes y completos, no ejecutar T085–T089 ni invocar GCP.

## Phase 8: Pulido, evidencia y conservación final

**Propósito**: cerrar trazabilidad y evidencia sintética sin crear recursos ni conservar datos cloud.

- [ ] T090 [P] Actualizar `specs/002-despliegue-gcp/quickstart.md` con operaciones locales, gates y el ciclo GCP autorizado sin agregar comandos reales de despliegue.
- [ ] T091 [P] Crear `docs/runbook-despliegue-gcp.md` con autorización separada, exact project, allowlist, deploy→verify→destroy y fallo seguro en early stop.
- [ ] T092 [P] Crear `docs/secretos-gcp.md` sin valores ni identificadores reales, indicando referencias, identidad mínima y prohibición de logs/artefactos.
- [ ] T093 [P] Revisar `specs/002-despliegue-gcp/contracts/runtime-and-operations.md` contra el OpenAPI y confirmar que no se creó `/enviar` ni vía de liberación.
- [ ] T094 Ejecutar la suite completa local con dobles y prohibición de red real usando `venv/Scripts/python.exe -m pytest -q` con `PYTHONPATH=src`.
- [ ] T095 Revisar imágenes, logs, repositorio, fixtures y evidencia para confirmar ausencia de secretos, PII y texto real de PQRS en `specs/002-despliegue-gcp/evidence/privacy-validation.md`.
- [ ] T096 Registrar solo resultados agregados sintéticos de puerta local, paridad, privacidad, aprobación y destrucción en `specs/002-despliegue-gcp/evidence/validation-summary.md`.
- [ ] T097 Confirmar que el único estado de operación conservado es local sintético y que no quedan recursos, imágenes, bases, secretos o artefactos GCP en `specs/002-despliegue-gcp/evidence/destroy-validation.md`.
- [ ] T098 Auditar al cierre la coherencia de `specs/002-despliegue-gcp/spec.md`, `plan.md`, `research.md`, `data-model.md`, `quickstart.md`, `contracts/runtime-and-operations.md` y `tasks.md` sin cambiar el alcance aprobado ni salir de `Draft`.

## Dependencies & Execution Order

- **Phase 1–2**: T001–T021 deben resolverse antes de toda tarea de implementación GCP. La puerta local, las versiones y ambas componentes locales son bloqueantes.
- **Phase 3**: T022–T031 preceden adaptadores e infraestructura. Las pruebas deben fallar test-first y usar dobles.
- **US1**: T032–T035 preceden T036–T039. US1 puede completar sin GCP y no implementa Streamlit/FastAPI por primera vez.
- **US2**: T040–T047 preceden T048–T057. Todos los adaptadores se sitúan detrás de interfaces comunes y mantienen contratos.
- **US3**: T058–T066 preceden T067–T080. Inventario, allowlist y confirmación son prerequisitos de cualquier deploy real.
- **Authorized execution**: T081–T089 dependen además de las fases anteriores y de autorización cloud separada; no pueden iniciarse por una tarea de planificación.
- **Polish**: T090–T098 depende de las implementaciones y evidencias previas; no sustituye gates ni elimina la necesidad de autorización.

## Gate of Execution

- Sin gate local completo y evidencia de la misma versión: cero recursos GCP.
- Sin autorización separada y explícita: cero recursos GCP.
- Sin proyecto exacto y allowlist exhaustiva confirmada: no desplegar y no destruir.
- Ante discrepancia, ambigüedad, recurso ajeno o alcance incompleto: fallo cerrado.
- Ante cualquier prueba, demo, fallo o terminación anticipada: ejecutar destroy y verificar cero remanentes.

## Parallel Opportunities

- T007–T008 pueden ejecutarse en paralelo sobre documentos de fase 1.
- T022–T031 pueden escribirse en paralelo en fixtures y configuración de prueba.
- T032–T035 son pruebas independientes de US1.
- T040–T046 son pruebas paralelas de perfiles, proveedores, persistencia, fundamento y aprobación.
- T058–T065 son pruebas paralelas de autorización, secreto, idempotencia, allowlist y privacidad.
- T067–T075 son implementaciones paralelas en archivos distintos después de probar US3.
- T090–T093 permiten documentación paralela sin ejecutar GCP.

## User Story Task Counts

- **US1**: 8 tareas (T032–T039).
- **US2**: 18 tareas (T040–T057).
- **US3**: 23 tareas (T058–T080).

## Parallel Example: US1

```text
T032: package/product gate in tests/unit/test_accepted_product.py
T033: scope guard in tests/unit/test_phase_scope.py
T034: HTTP contract test in tests/contrato/test_local_product_contract.py
```

## Parallel Example: US2

```text
T041: Ollama adapter in tests/unit/test_ollama_adapter.py
T042: Vertex adapter in tests/unit/test_vertex_adapter.py
T043: embeddings adapter in tests/unit/test_embedding_adapter.py
T044: persistence adapters in tests/unit/test_persistence_adapters.py
T046: exact approval in tests/unit/test_gcp_approval.py
```

## Parallel Example: US3

```text
T061: destroy project/allowlist guardrails in tests/unit/test_destroy_guardrails.py
T062: partial/missing destroy in tests/unit/test_destroy_idempotency.py
T063: exhaustive resource coverage in tests/unit/test_destroy_allowlist.py
T064: early-stop delete_all lifecycle in tests/integracion/test_delete_all_lifecycle.py
T065: retained synthetic evidence in tests/unit/test_retained_evidence.py
```

## Implementation Strategy

1. Complete T001–T021: planning and local gate only.
2. Complete T022–T031: foundational test doubles.
3. Complete US1 T032–T039 as the MVP of scope preservation.
4. Complete US2 T040–T057 by adapter-only integration.
5. Complete US3 T058–T080 with deploy/verify/destroy test-first and no real cloud.
6. Do not begin T081–T089 without local gate evidence and separate GCP authorization.
7. Complete T090–T098 by retaining only local synthetic evidence.

## MVP Scope

The MVP is US1 plus the local gate: prove that only the exact accepted FastAPI/Streamlit package is admitted and that no phase-2 implementation creates missing product functionality. US2 and US3 remain blocked until this MVP and their respective gates pass.

## Constitution Verification

- I: todas las afirmaciones de borrador requieren fuente aprobada y trazable; sin fuente válida el resultado es exactamente `sin fundamento`.
- II: solo fuentes aprobadas, vigentes y verificables ingresan al RAG; PQRS, PII, borradores y logs no se indexan.
- III: el perfil GCP cambia solo proveedores/configuración y conserva el código de negocio, contratos y resultados de FastAPI/Streamlit.
- IV: despliegue bloqueado sin >=40 sintéticas, >=85 %, citas válidas, cero liberados no respaldados, privacidad y aprobación exacta para la misma versión.
- V: toda liberación futura exige `aprobado_por` válido ligado inequívocamente al texto final exacto.
- VI: datos sintéticos únicamente, sin PII ni secretos en RAG, logs, artefactos o evidencia; fallos cerrados ante proveedores/configuraciones ausentes.
- VII: deploy→verify→destroy→verify con exact project/allowlist, protección de recursos ajenos y `delete_all` incluso ante fallo/terminación anticipada.

## Notes

- [P] identifica tareas que pueden avanzar sobre archivos diferentes sin depender de una tarea incompleta del mismo lote.
- Las etiquetas `[US1]`, `[US2]` y `[US3]` aparecen exclusivamente en tareas de historia de usuario.
- Las tareas de planificación, gate local, fundación y pulido no llevan etiqueta de historia.
- No marcar tareas completas; este documento describe trabajo futuro.
- No ejecutar comandos GCP ni modificar código/especificaciones en la generación de este archivo.
