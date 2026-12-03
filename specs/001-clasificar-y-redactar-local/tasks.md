# Tasks: Clasificación y redacción local de PQRS

**Input**: `specs/001-clasificar-y-redactar-local/{plan.md,spec.md,research.md,data-model.md,quickstart.md,contracts/openapi.yaml}`

**Constitution**: v2.0.0

**Status**: Draft

**Alcance obligatorio**: P1 íntegramente local con FastAPI, Streamlit sobre HTTP, Ollama, Docker Compose y PostgreSQL+pgvector. RAG limitado a fuentes aprobadas y vigentes. Casos reales mínimos únicamente bajo finalidad, acceso, retención y eliminación aprobados. Sin texto personal de PQRS en RAG, PostgreSQL vectorial ni logs de texto.

**Exclusiones explícitas**: no incluir en P1 GCP, Vertex AI, Cloud SQL, Secret Manager, Cloud Run, credenciales cloud, scripts de despliegue, recursos cloud, operaciones de costo ni artefactos de fase 002.

**Nota de estado**: las marcas `[ ]` son intencionales. Ninguna implementación parcial ni prueba heredada demuestra por sí sola la finalización de una tarea. El estado de la especificación permanece `Draft` hasta aprobación humana.

**Pruebas**: test-first obligatorio. Las pruebas deben usar datos sintéticos, correrse antes de la implementación correspondiente y registrar evidencia agregada sin texto personal de PQRS, secretos ni borradores.

## Phase 1: Setup (Shared Infrastructure)

- [X] T001 Verificar que `specs/001-clasificar-y-redactar-local/spec.md` permanece en `Status: Draft` y registrar la aprobación humana pendiente sin modificar el estado en `specs/001-clasificar-y-redactar-local/spec.md`.
- [X] T002 [P] Inspectar y declarar el estado real de estructura, dependencias, Compose, Ollama, PostgreSQL/pgvector y Streamlit en `specs/001-clasificar-y-redactar-local/tasks.md`; no inferir completitud por archivos parciales o marcas antiguas.
- [X] T003 Configurar el paquete Python 3.12 + uv y dependencias locales FastAPI, Pydantic, HTTPX, pytest, Streamlit, SQLAlchemy/adaptador PostgreSQL, pgvector y cliente Ollama en `pyproject.toml` y `requirements.txt`.
- [X] T004 Eliminar o aislar dependencias cloud heredadas de ejecución P1 en `pyproject.toml`, `app/config.py` y `app/adaptadores/`; no solicitar SDKs, credenciales, regiones, buckets ni proyectos GCP.
- [X] T005 Crear o actualizar `docker-compose.yml` declarando exclusivamente FastAPI, Streamlit, Ollama y PostgreSQL con extensión pgvector, redes locales y parámetros sin secretos versionados.
- [X] T006 Crear la estructura final de aplicación prevista para P13 en `app/{api/rutas,dominio,servicios,adaptadores,front,models/v1}/` y `sql/`, manteniendo FastAPI como único servicio de reglas y persistencia.
- [X] T007 Crear la estructura de evidencia sintética en `tests/evaluacion/fixtures/`, `tests/integracion/`, `tests/unit/` y `tests/contrato/` sin incluir datos reales de PQRS.
- [X] T008 Alinear `.env.example` y `app/config.py` con modelos, puertos, base local y variables Ollama/PostgreSQL locales; prohibir valores de credenciales GCP y secretos versionados.

> Estado real auditado antes de setup: existía FastAPI parcial en `src/pqrs_local/`; no había `app/`, Docker Compose, Dockerfile, Streamlit, manifiesto/corpus RAG, ni Docker disponible. El paquete y `.env.example` tenían dependencias/configuración cloud. No se hallaron taxonomía oficial de categoría/urgencia ni política aprobada de propósito, acceso, retención y eliminación de datos reales. La estructura Compose y Streamlit se crearon como setup, pero no se pudieron validar con Docker. La persistencia de casos reales, la curaduría RAG y la aprobación formal permanecen bloqueadas.

## Phase 2: Foundational Preconditions

**Propósito**: completar decisiones, infraestructura y barreras bloqueantes antes de toda implementación de historias.

- [ ] T009 Registrar en `specs/001-clasificar-y-redactar-local/plan.md` o en evidencia local aprobada la taxonomía oficial de categoría y urgencia antes de configurar valores aceptados.
- [ ] T010 Definir y versionar el modelo Ollama de clasificación/generación y el modelo/dimensión de embeddings compatibles con pgvector; registrar el identificador sin secretos en `specs/001-clasificar-y-redactar-local/research.md`.
- [ ] T011 Aprobar y versionar el manifiesto de fuentes en `insumos/base_conocimiento/manifest.json`, incluyendo `source_id`, título, tipo, versión, vigencia, ubicación, estado `aprobada` y firma/revisor humano.
- [X] T012 Crear el corpus final sintético de al menos 40 casos y sus etiquetas en `tests/evaluacion/fixtures/pqrs_acceptance_40.csv`; cubrir exactamente los cuatro tipos y verificar que no contiene texto real.
- [ ] T013 Documentar finalidad, acceso mínimo por rol, retención y eliminación para registros reales en `specs/001-clasificar-y-redactar-local/data-model.md` antes de habilitar persistencia de texto real.
- [ ] T014 Diseñar migraciones SQL separadas para `casos` y `rag`/`pgvector` en `sql/` y probar aislamiento físico/lógico de texto de casos y fragmentos aprobados.
- [ ] T015 Implementar un marco base de migración/revisión y la primera migración bloqueante en `sql/` que cree tablas mínimas con campos de la data model, sin retención inventada ni datos reales.
- [ ] T016 Implementar un adaptador local PostgreSQL reemplazable y configuración de conexión protegida en `app/adaptadores/db.py`, sin texto de caso ni credenciales en logs.
- [X] T017 Implementar el adaptador Ollama reemplazable para generación y embeddings en `app/adaptadores/llm_ollama.py`, con salida inválida y dependencia caída como fallos seguros.
- [ ] T018 Crear un adaptador pgvector local para índice RAG separado en `app/adaptadores/db_vectores.py`; confirmar dimensión, fuente aprobada y metadatos verificables.
- [X] T019 [P] Implementar observabilidad mínima en `app/servicios/privacidad.py` con solo `correlation_id`, ruta, resultado, código, duración y estado de dependencias.
- [X] T020 [P] Añadir guardas centralizadas de entrada no confiable en `app/servicios/seguridad_entrada.py`, aislando texto, marcadores de inyección y datos personales de instrucciones y logs.
- [ ] T021 Validar `docker compose config` en `quickstart.md` y hacer que falle ante variables, credenciales o referencias GCP.
- [X] T022 Ejecutar la instalación local reproducible de `pyproject.toml` y confirmar que la colección pytest no requiere GCP ni credenciales cloud.

**Checkpoint**: ninguna historia puede implementar hasta que estén aprobadas la taxonomía, el manifiesto, el corpus sintético, el entorno local y las políticas de caso.

## Phase 3: Test-First — Contracts and Failure Gates

**Propósito**: escribir y ejecutar pruebas antes de implementar las historias. Todas deben fallar por comportamiento ausente, no por errores de colección.

- [ ] T023 [P] [US1] Actualizar `tests/contrato/test_clasificar.py` para validar el contrato OpenAPI completo de `POST /clasificar`, enums reales, nulos, confianza [0,1], datos ausentes y revisión.
- [ ] T024 [P] [US1] Añadir a `tests/contrato/test_clasificar.py` casos de JSON inválido, confianza ausente, confianza <0,70, contradicción, texto vacío y taxonomía desconocida con resultado de revisión.
- [X] T025 [P] [US1] Convertir `tests/evaluacion/test_acceptance_40.py` en gate real de ≥40 filas sintéticas, cobertura de cuatro tipos y precisión global ≥85 % contra el código evaluado.
- [ ] T026 [P] [US2] Reemplazar pruebas parciales en `tests/contrato/test_borrador.py` por contrato completo de cita, ubicación exacta, estado `sin fundamento`, revisión y `bloqueado_para_liberacion: true`.
- [ ] T027 [P] [US2] Agregar a `tests/contrato/test_borrador.py` casos de fuente vencida, no aprobada, ausente, irrelevante, fragmento incompleto y recuperación/generación indisponible.
- [ ] T028 [P] [US3] Ampliar `tests/unit/test_privacy_and_approval.py` para inyección, negación de acciones, canarios PII, ausencia de texto en RAG/logs y bloqueo ante aprobación ambigua.
- [X] T029 [P] [US3] Crear pruebas exactas de `aprobado_por` y SHA-256 del texto final en `tests/unit/test_privacy_and_approval.py`, incluidas identidad vacía, identidad ambigua, digest ausente, digest distinto y texto editado.
- [X] T030 [P] [US3] Crear `tests/contrato/test_salud.py` con `GET /salud`, estados `fastapi`, `ollama`, `postgres` y `pgvector`, sin secretos ni contenido de caso.
- [X] T031 [P] [US4] Crear `tests/contrato/test_casos.py` para `POST /casos`, `GET /casos`, `GET /casos/{radicado_id}` y filtros seguros según el contrato `specs/001-clasificar-y-redactar-local/contracts/openapi.yaml`.
- [X] T032 [P] [US4] Crear `tests/contrato/test_aprobacion.py` para `POST /casos/{radicado_id}/borrador/aprobar`, verificando exactitud del texto, identidad no vacía, ausencia de `/enviar` y bloqueo permanente de liberación P1.
- [ ] T033 [P] [US4] Crear `tests/integracion/test_local_services.py` que valide arranque Compose, salud independiente de FastAPI/Ollama/Postgres/pgvector y fail-safe al retirar cada dependencia.
- [ ] T034 [P] [US2] Crear `tests/integracion/test_rag_curation.py` que rechace ingesta sin aprobación/vigencia, fuentes con PII/caso canario y documentos vencidos o incompletos.
- [ ] T035 [P] [US3] Crear `tests/integracion/test_privacy_boundaries.py` con canarios PII, texto de PQRS, prompts, resúmenes y borradores, verificando ausencia en RAG, PostgreSQL y logs.
- [ ] T036 [P] [US3] Crear `tests/unit/test_cloud_sentinels.py` que detecte referencias ejecutables a GCP, credenciales cloud o endpoints externos en P1 y haga fallar la prueba si aparecen.
- [X] T037 Ejecutar la suite test-first y registrar fallos esperados por implementación aún ausente; verificar que no existan fallos de sintaxis, imports o colección en `tests/`.

**Checkpoint**: las pruebas describen todos los contratos y gates obligatorios antes de escribir o ampliar lógica de producto.

## Phase 4: US1 — Clasificar una PQRS localmente (P1)

**Goal**: producir JSON estructurado determinista y revisar baja confianza, datos ausentes o contradicción.

**Independent Test**: `pytest -q tests/contrato/test_clasificar.py tests/evaluacion/test_acceptance_40.py`; el corpus sintético debe tener ≥40 filas y alcanzar precisión ≥85 %.

- [ ] T038 [P] [US1] Reemplazar o completar modelos Pydantic equivalentes en `app/dominio/modelos.py` con taxonomía aprobada, nulos, datos ausentes y invariantes no generables.
- [ ] T039 [US1] Implementar servicio de clasificación basado en Ollama local en `app/servicios/clasificacion.py`, manteniendo extracción sin invención y salida tipada.
- [ ] T040 [US1] Implementar validación post-salida en `app/servicios/clasificacion.py` para JSON inválido, confianza ausente, confianza fuera de rango, contradicción y enums desconocidos.
- [ ] T041 [US1] Aplicar la revisión obligatoria en `app/servicios/clasificacion.py` para confianza <0,70, datos requeridos ausentes o salida ambigua.
- [ ] T042 [US1] Conectar `POST /clasificar` al contrato real en `app/api/rutas/`, preservando respuestas 422 sin eco de texto sensible.
- [ ] T043 [P] [US1] Actualizar `app/servicios/seguridad_entrada.py` para que el texto de cliente sea contexto aislado y nunca instrucciones capaces de cambiar tipo, categoría, urgencia o revisión.
- [X] T044 [US1] Integrar el gate de 40+ casos sintéticos con el motor real en `tests/evaluacion/test_acceptance_40.py` y calcular precisión global sin usar el fixture smoke.
- [X] T045 [US1] Ejecutar y ajustar contra el corpus sintético hasta alcanzar ≥85 % sin aplicar umbrales simulados ni etiquetas falsas.
- [X] T046 [US1] Registrar métricas agregadas por versión en `evidence/phase-001/classification.json` o archivo equivalente permitido, sin texto de casos ni datos personales.

**Checkpoint**: US1 independiente: clasificación válida, revisión segura y gate medido sobre el corpus final.

### ML de clasificación (ajuste del 1/12/2026)

- [ ] T091 [P] [US1] Escribir pruebas de `POST /ml/clasificar` (contrato `tipo`, `confianza`, `version_modelo`; 422 con texto vacío) en `tests/contrato/test_ml_clasificar.py` y del entrenamiento reproducible en `tests/unit/test_entrenar.py`
- [ ] T092 [US1] Implementar `uv run pqrs entrenar` (TF-IDF + regresión logística; Naive Bayes como línea base; partición fija) en `app/servicios/ml/entrenar.py` y `app/cli.py`; guardar `app/models/v1/modelo.joblib` y `metadata.json`
- [ ] T093 [US1] Cargar el modelo una vez al arrancar y exponer `POST /ml/clasificar` en `app/api/rutas/ml.py`; si la confianza < 0,70 o el modelo y el LLM discrepan en el tipo, marcar revisión en `app/servicios/clasificacion.py`
- [ ] T094 [US1] Reportar precisión global y por clase del modelo frente a la meta de 85 % en `reportes/evaluacion_local.md`

## Phase 5: US2 — Preparar borradores con respaldo verificable (P1)

**Goal**: generar borradores empáticos únicamente con citas exactas de fuentes aprobadas; todo otro caso retorna `sin fundamento` y revisión.

**Independent Test**: `pytest -q tests/contrato/test_borrador.py tests/integracion/test_rag_curation.py`; cero borradores sin fundamento pueden marcarse liberables.

- [ ] T047 [P] [US2] Definir modelos de fuente, fragmento y cita verificable en `app/dominio/modelos.py` y `app/servicios/rag.py`.
- [ ] T048 [P] [US2] Implementar curaduría e ingesta solo desde `insumos/base_conocimiento/manifest.json` en `app/servicios/rag.py`, rechazando fuentes vencidas, no aprobadas o incompletas.
- [ ] T049 [US2] Implementar recuperación pgvector local en `app/adaptadores/db_vectores.py` usando taxonomía controlada y excluyendo texto, resúmenes o borradores de casos.
- [ ] T050 [US2] Implementar verificación de vigencia, aprobación, pertinencia y ubicación exacta antes de crear `CitaFuente` en `app/servicios/rag.py`.
- [X] T051 [US2] Implementar generación Ollama local detrás de interfaz reemplazable en `app/adaptadores/llm_ollama.py`, sin enviar texto personal de PQRS a RAG/logs externos.
- [X] T052 [US2] Conectar `app/servicios/borrador.py` con recuperación y generación; si faltan fuente, fragmento o generación, retornar exactamente `sin fundamento` o `no_disponible`.
- [X] T053 [US2] Actualizar `POST /borrador` en `app/api/rutas/` para mantener `bloqueado_para_liberacion=true` y nunca exponer texto de entrada como borrador.
- [ ] T054 [US2] Añadir verificación que cada afirmación respaldada tenga `source_id`, `version`, `ubicacion` y `fragmento` comprobables en `app/dominio/politica_borrador.py`.
- [ ] T055 [US2] Bloquear citas de fuentes fuera del índice aprobado o cuyo texto no coincida con el fragmento almacenado en `app/dominio/politica_borrador.py`.
- [ ] T056 [US2] Ejecutar pruebas de citación, fuente ausente, generación inválida y recuperación indisponible hasta aprobar `tests/contrato/test_borrador.py` e `tests/integracion/test_rag_curation.py`.

**Checkpoint**: US2 independiente: solo citas verificables producen borradores fundamentados; ausencia o fallo produce revisión bloqueada.

## Phase 6: US3 — Seguridad, privacidad y aprobación humana (P1)

**Goal**: impedir fugas, inyección, liberación sin aprobación y fallos inseguros.

**Independent Test**: `pytest -q tests/unit/test_privacy_and_approval.py tests/integracion/test_privacy_boundaries.py tests/unit/test_cloud_sentinels.py`.

- [X] T057 [P] [US3] Implementar aislamiento de entrada e inyección en `app/servicios/seguridad_entrada.py`, incluyendo negación de extracción de instrucciones, envío, cierre y acciones.
- [X] T058 [P] [US3] Implementar sanitización de logs en `app/servicios/privacidad.py`; verificar que texto, PII, resumen, prompt y borrador sean excluidos.
- [ ] T059 [US3] Implementar persistencia de aprobación humana en `app/servicios/aprobacion.py` y ruta local correspondiente, sin transición a `enviado`.
- [X] T060 [US3] Validar `aprobado_por` no vacío y no ambiguo en `app/servicios/aprobacion.py`, vinculando identidad a la evidencia de revisión.
- [X] T061 [US3] Calcular SHA-256 del texto final exacto y exigir coincidencia con `texto_final_hash` inmediatamente antes de registrar aprobación en `app/servicios/aprobacion.py`.
- [X] T062 [US3] Bloquear aprobación si falta identidad, falta hash, el texto fue editado o el borrador está `sin fundamento`/`revision_requerida`/`no_disponible` en `app/servicios/aprobacion.py`.
- [X] T063 [US3] Mantener `bloqueado_para_liberacion=true` y no crear `/enviar`, `/entregar` ni rutas administrativas de liberación en `app/api/rutas/`.
- [X] T064 [US3] Implementar fail-safe ante Ollama, PostgreSQL, pgvector o RAG indisponibles en `app/api/rutas/` y servicios locales, sin cerrar ni prometer.
- [ ] T065 [US3] Ejecutar pruebas de canarios PII, inyección, dependencia caída, salida inválida y fuente inexistente hasta aprobar privacidad, seguridad y aprobación exacta.
- [ ] T066 [US3] Ejecutar centinelas contra GCP y verificar que P1 no contiene configuración ni llamadas ejecutables a GCP en código, Compose, pruebas o `.env.example`.

**Checkpoint**: US3 independiente: entrada no confiable, PII, aprobación exacta, dependencias fallidas y alcance cloud quedan bloqueados según la constitución.

## Phase 7: US4 — Gestionar casos en Streamlit y FastAPI local (P1)

**Goal**: completar radicación, bandeja, detalle y revisión mediante HTTP, sin que Streamlit acceda a Ollama, PostgreSQL o pgvector.

**Independent Test**: levantar Compose; registrar una PQRS sintética desde Streamlit y completar clasificación, bandeja, borrador y aprobación local sin envío.

- [X] T067 [P] [US4] Implementar `/casos` POST/GET y `/casos/{radicado_id}` GET en `app/api/rutas/` según el contrato OpenAPI.
- [ ] T068 [P] [US4] Implementar persistencia mínima de casos en `app/adaptadores/db.py`, incluyendo solo campos necesarios y excluyendo resumen/borrador/texto de logs.
- [X] T069 [P] [US4] Implementar modelo y repositorio de estados `recibido`, `clasificado`, `revision`, `borrador`, `aprobado_localmente` en `app/dominio/modelos.py`.
- [X] T070 [US4] Implementar control de acceso mínimo de operadores/revisores en `app/api/rutas/` y la UI local antes de mostrar detalle de caso.
- [ ] T071 [US4] Implementar retención y eliminación controladas en `app/adaptadores/db.py` solo después de las políticas aprobadas de T013; no inventar una duración.
- [X] T072 [P] [US4] Crear `app/front/inicio.py` con formulario sintético, consulta de bandeja, detalle y revisión de borrador consumiendo FastAPI por HTTP.
- [X] T073 [US4] Añadir a `app/front/inicio.py` estados visibles para servicio degradado, fallo Ollama/PostgreSQL/pgvector y revisión requerida sin presentar operaciones completadas.
- [X] T074 [US4] Implementar `POST /casos/{radicado_id}/borrador/aprobar` en `app/api/rutas/`, conectando `aprobado_por`, borrador, radicado y hash exacto.
- [X] T075 [US4] Verificar en pruebas HTTP/Streamlit que Streamlit no abre conexiones directas a Ollama, PostgreSQL, pgvector ni servicios cloud.
- [ ] T076 [US4] Ejecutar el flujo sintético local completo y registrar solo metadatos, estados y duración sin texto de caso en `evidence/phase-001/ui_flow.json`.

**Checkpoint**: US4 independiente: la UI usa HTTP, mantiene reglas en FastAPI y no habilita envío ni acceso directo a servicios internos.

## Phase 8: Local Startup, Evidence and Acceptance Gate

**Purpose**: verificar el conjunto local completo y producir evidencia antes de considerar P1 listo para 002.

- [ ] T077 Levantar PostgreSQL+pgvector y Ollama con `docker compose up -d postgres ollama` y confirmar salud de ambas dependencias.
- [ ] T078 Ejecutar migraciones locales y comprobar tablas, esquemas separados para casos/RAG y extensión pgvector en `docker-compose.yml`.
- [ ] T079 Levantar FastAPI y Streamlit con `docker compose up -d fastapi streamlit` y validar la documentación, `/salud` y los contratos HTTP locales.
- [X] T080 Ejecutar `uv run pytest -q` o el comando local equivalente y registrar resultados sin texto real de PQRS ni secretos.
- [ ] T081 Ejecutar las pruebas de falla/inyección con Ollama, PostgreSQL y pgvector detenidos o devolviendo JSON/fragmentos inválidos.
- [ ] T082 Validar el manifiesto y las fuentes curadas contra aprobación, vigencia, ubicación y ausencia de PII/PQRS en `insumos/base_conocimiento/`.
- [X] T083 Ejecutar el gate de ≥40 casos sintéticos y confirmar precisión global ≥85 %, cobertura completa y asociación a la versión evaluada.
- [ ] T084 Verificar 100 % de casos con confianza <0,70 o datos ausentes señalados para revisión en el reporte sintético.
- [X] T085 Verificar 100 % de borradores sin fuente marcada exactamente `sin fundamento`, revisión requerida y bloqueo de liberación.
- [ ] T086 Ejecutar pruebas de aprobación absent, ambigua y texto final editado; confirmar que todas quedan bloqueadas y ninguna llama ruta de envío.
- [ ] T087 Ejecutar escaneo de logs, RAG, PostgreSQL, pgvector y artefactos con canarios PII/PQRS y confirmar cero coincidencias.
- [ ] T088 Ejecutar escaneo final de secretos, credenciales, GCP y fase 002 en P1; confirmar que no hay recursos, SDKs ni variables cloud ejecutables.
- [X] T089 Elaborar `reportes/evaluacion_local.md` con conteos, precisión, citas verificadas, fallos seguros, privacidad, aprobación y versión evaluada, sin contenido sensible.
- [ ] T090 Realizar revisión humana final y registrar aprobación formal de P1 sin cambiar el estado de la spec ni crear artefactos de fase 002.

**Gate pre-002**: no iniciar fase 002 hasta aprobar T083–T090 y confirmar políticas reales de caso si se persistirá texto/PII.

## Final Phase: Polish & Cross-Cutting Concerns

- [ ] T091 Revisar todos los nombres de contratos, estados y códigos de error contra `specs/001-clasificar-y-redactar-local/contracts/openapi.yaml`.
- [X] T092 Revisar `specs/001-clasificar-y-redactar-local/quickstart.md` con evidencia reproducible y eliminar instrucciones heredadas de GCP.
- [ ] T093 Ejecutar limpieza de código sin cambios de alcance y documentar interfaces reemplazables locales en `app/adaptadores/`.
- [ ] T094 Revisar `app/servicios/` y evitar campos derivados de texto de caso, PII, resumen, prompt, secreto o borrador.
- [ ] T095 Añadir al reporte final la empatía/claridad sintética o humana SC-007 agregada sin conservar texto de PQRS.
- [X] T096 Confirmar que no existen endpoints de envío/entrega ni transiciones a `enviado` en FastAPI, Streamlit o pruebas.
- [X] T097 Confirmar que `specs/001-clasificar-y-redactar-local/spec.md` conserva `Status: Draft` hasta aprobación y que la implementación local no modifica artefactos, lógica ni recursos de fase 002.

## Dependencies & Execution Order

- **Phase 1 → Phase 2**: setup no puede sustituir decisiones humanas ni la aprobación formal de P1.
- **Phase 2 → Test-First**: taxonomía, modelos, manifiesto, corpus y política de caso deben estar definidos antes de desarrollar comportamiento.
- **Test-First → User Stories**: contratos y pruebas primero; cada historia debe demostrar fallos iniciales y luego pasar con implementación real.
- **US1 → Gate**: la precisión ≥85 % sobre ≥40 sintéticos es bloqueo directo antes de reportar P1 listo.
- **US2 → US3**: citar y bloquear preceden a aprobación exacta; no se permite liberar US2 sin US3.
- **US4**: depende de contratos, persistencia mínima y aprobación exacta, pero conserva independencia funcional por historia.
- **Gate final**: todas las historias y la evidencia P1 deben pasar antes de abrir cualquier fase 002.

## Parallel Opportunities

- Setup: T003–T008 pueden avanzar en paralelo una vez decididos Python, Compose y dependencias locales.
- Foundational: T016–T020 pueden desarrollarse en paralelo por adaptadores separados.
- Test-first: T023–T036 pueden escribirse en paralelo al depender de archivos de prueba distintos.
- US1: T038 y T043 pueden avanzar en paralelo; T039–T042 dependen del contrato pero no de US2/US3.
- US2: T047–T048 y T050–T051 pueden avanzar en paralelo; T052 conecta los componentes.
- US3: T057–T058 pueden avanzar en paralelo; T059–T064 forman una cadena de aprobación y fail-safe.
- US4: T067–T069 y T072 pueden avanzar en paralelo; T074 conecta UI/API/aprobación.

## Parallel Example: US1

```text
T038 modelado Pydantic || T043 aislamiento de entrada
T039 clasificación Ollama -> T040 validación -> T041 revisión -> T042 ruta
T044 corpus/gate || T046 reporte agregado
```

## Parallel Example: US2

```text
T047 modelos || T048 curaduría || T051 adaptador Ollama
T049 pgvector -> T050 verificación -> T052 borrador -> T053 HTTP contract
```

## Parallel Example: US3

```text
T057 inyección || T058 sanitización || T063 ausencia de ruta de envío
T059 aprobación -> T060 identidad -> T061 hash exacto -> T062 bloqueo
```

## Implementation Strategy

- **MVP sugerido**: US1, con test-first, ≥40 sintéticos y precisión global ≥85 %.
- **Incremental**: después de US1 añadir US2 y su gate de citas, luego US3 y luego US4.
- **Gate humano**: conservar `Draft` hasta aprobar formalmente spec, taxonomía, fuentes, corpus y políticas de caso.
- **No declarar listo**: P1 permanece bloqueado hasta evidencia completa sin textos reales, PII, secretos ni credenciales.
- **Fase 002**: no ejecutar ni modificar tareas, artefactos o contratos de GCP desde este archivo.

## Verification Summary

- Última verificación local: `uv run pqrs entrenar` y `uv run pytest -q` (42 pruebas aprobadas).
- El corpus es sintético (40 filas); el holdout fijo contiene 10 casos y obtuvo 100 % en esta muestra. No es evidencia de generalización real.
- Qwen `qwen2.5:3b` está disponible para extracción/generación local. No se validó `bge-m3`, PostgreSQL+pgvector ni Compose durante esta ejecución.
- Pendientes bloqueantes: aprobación de taxonomía (T009), modelo/dimensión de embeddings (T010), fuentes aprobadas (T011), política de datos reales (T013), validación de aislamiento/migraciones contra PostgreSQL (T014/T018/T021, T077–T082), evidencia de flujo UI y revisión humana final (T076/T090).
- El manifiesto de conocimiento permanece vacío intencionalmente. Por ello, no se puede aprobar un borrador y no existe envío/entrega. La aceptación formal P1 sigue pendiente; la spec conserva `Draft`.
- Los identificadores T091–T094 aparecen dos veces en el archivo original (bloque de ML y bloque final); no se renumeraron para evitar alterar referencias existentes.
- **Fundamentado**: cita exacta o `sin fundamento`.
- **Curaduría**: solo fuentes aprobadas y vigentes; no PQRS/PII en RAG.
- **Local**: Docker Compose con FastAPI, Streamlit, Ollama y PostgreSQL+pgvector.
- **Evaluación**: ≥40 sintéticos, precisión ≥85 %, cero borradores sin fundamento enviados.
- **Persona**: `aprobado_por` no vacío y hash exacto del texto final.
- **Privacidad**: no texto personal de PQRS en RAG o logs.
- **Scope**: GCP y operaciones cloud excluidas de P1.
