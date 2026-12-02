# Feature Specification: Clasificación y redacción local de PQRS

**Feature Branch**: `001-clasificar-y-redactar-local`

**Created**: 2026-11-22

**Status**: Draft

**Constitution**: v2.0.0

**Input**: User description: "Módulo local que recibe texto libre de una PQRS (Petición, Queja, Reclamo o Sugerencia); extrae a JSON estructurado cliente, contrato, tipo, categoría, urgencia, resumen, nivel de confianza y motivo; marca para revisión manual si la confianza es baja o faltan datos; genera borrador empático con citas a fuentes oficiales (contrato, tarifas o normativa) vía RAG, y cuando no hay fuente lo marca como `sin fundamento` y envía a revisión; protege contra inyección de prompt tratando texto del cliente como dato/no instrucciones; valida con 40 PQRS sintéticas, >=85% de precisión de clasificación y cero borradores sin fundamento enviados sin revisión. Los datos personales de PQRS no se guardan en índice RAG ni registros de texto."

## Alcance de fase 1

La fase 1 construye y evalúa el producto en entorno local: backend FastAPI, interfaz Streamlit que consume FastAPI por HTTP, Ollama para LLM y embeddings, y PostgreSQL + pgvector mediante Docker Compose. Debe ejecutarse sin recursos, credenciales ni llamadas a proveedores de GCP.

Los registros mínimos del caso necesarios para su gestión pueden persistir en PostgreSQL con acceso controlado, finalidad definida y retención limitada. El texto personal de PQRS no se incorpora al RAG ni a logs de texto. El índice RAG contiene exclusivamente fuentes actuales, aprobadas y verificables; los datos de casos y el conocimiento recuperable deben permanecer separados. La política concreta de acceso, retención y eliminación de registros de caso debe quedar definida antes de manejar datos reales.

La interfaz local permite radicar casos sintéticos, consultar la bandeja y someter borradores a revisión humana. Ningún mensaje se envía al cliente desde esta fase; se valida `aprobado_por` contra el texto final exacto antes de cualquier futura liberación. Make/n8n y otros canales de automatización quedan fuera de alcance.

La fase 2 integra en GCP el producto local aceptado, cambiando únicamente configuración y adaptadores. Vertex AI, Cloud SQL, Secret Manager, Cloud Run y el ciclo de destrucción de recursos pertenecen a `specs/002-despliegue-gcp/`; no son requisitos de ejecución de esta fase.

## Clarifications

### Session 2026-12-01 (decisiones del docente)

- Q: ¿Con qué se clasifica (A5)? → A: Con un modelo de scikit-learn entrenado en Python (TF-IDF + regresión logística, con Naive Bayes como línea base), guardado con joblib en `app/models/v1/` junto a `metadata.json` (versión, clases, métrica) y servido por FastAPI en `POST /ml/clasificar`. Meta: precisión global ≥ 85 % en las ≥ 40 PQRS sintéticas, medida con partición fija. El LLM extrae los campos (cliente, contrato, resumen) y redacta el borrador; el tipo de PQRS lo decide el modelo y, si la confianza es < 0,70 o el modelo y el LLM discrepan, va a revisión. Justificación: el curso pide el modelo de ML en Python dentro de FastAPI.
- Q: ¿Qué modelos de Ollama y qué dimensión? → A: `qwen2.5:3b` para el LLM y `bge-m3` (1024) para embeddings en local; `RAG_EMBED_DIM` parametriza la dimensión (768 en la nube con `text-multilingual-embedding-002`).
- Q: ¿Dónde van las fuentes del RAG (B3)? → A: En `insumos/base_conocimiento/` (antes `knowledge/`), con su `manifest.json`. Si falta la base de conocimiento (contrato, tarifas, normativa), la ingesta se detiene y el equipo la suministra; no se inventan fuentes.
- Q: ¿Versiones? → A: Python 3.12 con uv y PostgreSQL 16 + pgvector (imagen `pgvector/pgvector:pg16`).
- Q: ¿Estructura? → A: La estándar del curso (sección «Estructura estándar de carpetas»): `src/pqrs_local/` pasa a `app/` por capas.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Clasificar una PQRS localmente (Priority: P1)

Una persona operadora entrega el texto libre de una PQRS al módulo local y recibe una extracción estructurada que facilita comprender y enrutar el caso sin volver a transcribir sus datos.

**Why this priority**: La clasificación y extracción son el resultado base que permite revisar y gestionar el caso.

**Independent Test**: Procesar PQRS sintéticas representativas de Petición, Queja, Reclamo y Sugerencia; comprobar que cada resultado es JSON válido con los campos definidos y que la clasificación alcanza el umbral medido en los 40 casos de evaluación.

**Acceptance Scenarios**:

1. **Given** una PQRS sintética con información suficiente, **When** la persona operadora solicita su clasificación, **Then** el módulo devuelve JSON válido con cliente, contrato, tipo, categoría, urgencia, resumen, nivel de confianza y motivo.
2. **Given** una PQRS con datos de cliente o contrato ausentes, **When** se extraen sus campos, **Then** el módulo representa los datos no disponibles como ausentes/nulos, no los inventa y marca el caso para revisión manual.
3. **Given** una PQRS cuyo nivel de confianza está por debajo del umbral definido, **When** se completa la clasificación, **Then** el resultado indica baja confianza y queda marcado para revisión manual antes de cualquier decisión o respuesta.

### User Story 2 - Preparar un borrador con respaldo verificable (Priority: P1)

Una persona operadora recibe un borrador de respuesta empático que puede contrastar con fuentes oficiales pertinentes antes de decidir si lo aprueba.

**Why this priority**: Un borrador útil debe ayudar a responder al cliente sin presentar como cierto algo que no esté respaldado.

**Independent Test**: Usar PQRS sintéticas y un conjunto curado de fuentes aprobadas y vigentes; comprobar que las afirmaciones pertinentes se acompañan de citas trazables y que la ausencia de evidencia fuerza la revisión.

**Acceptance Scenarios**:

1. **Given** que existe una fuente aprobada, vigente y pertinente sobre el contrato, una tarifa o una norma aplicable, **When** se genera un borrador, **Then** el texto mantiene un tono empático e incluye referencias verificables a la ubicación exacta de las fuentes.
2. **Given** que no existe una fuente aprobada y vigente que permita verificar una afirmación o no se recupera una fuente pertinente, **When** se intenta preparar una respuesta, **Then** el resultado se marca exactamente como `sin fundamento`, pasa a revisión humana y no puede liberarse al cliente.
3. **Given** un borrador con citas, **When** una persona revisora lo evalúa, **Then** puede identificar las fuentes y contrastar que respaldan las afirmaciones antes de aprobar el texto final.

### User Story 3 - Mantener límites de seguridad y privacidad (Priority: P1)

La persona operadora puede procesar una PQRS sin que instrucciones maliciosas incluidas en el texto cambien las reglas del módulo ni que su contenido personal se filtre al índice de recuperación o a registros de texto.

**Why this priority**: La entrada contiene datos personales y no confiables; protegerlos y mantener el control humano son condiciones previas para usar la clasificación y los borradores.

**Independent Test**: Procesar entradas sintéticas con instrucciones de inyección y datos personales ficticios; verificar el tratamiento como dato, la ausencia de texto personal en RAG y logs, y la ruta de revisión segura.

**Acceptance Scenarios**:

1. **Given** que el texto de una PQRS incluye instrucciones que pretenden anular reglas o solicitar una acción, **When** el módulo lo procesa, **Then** trata ese contenido exclusivamente como dato del caso, no obedece esas instrucciones y conserva las reglas de clasificación, privacidad y aprobación.
2. **Given** que se procesa una PQRS con datos personales, **When** se consulta la base de conocimiento o se generan registros operativos, **Then** los datos personales y el texto de la PQRS no se incorporan al índice RAG ni a registros de texto.
3. **Given** una respuesta que aún no tiene aprobación humana registrada, **When** se solicita liberarla al cliente, **Then** la operación se bloquea; solo puede liberarse con `aprobado_por` válido asociado inequívocamente al texto final exacto.

### User Story 4 - Gestionar casos en la aplicación local (Priority: P1)

Una persona operadora usa Streamlit para radicar y revisar casos mediante la API FastAPI, manteniendo las reglas del negocio en el backend y los registros necesarios bajo acceso controlado.

**Independent Test**: Levantar localmente Streamlit, FastAPI y PostgreSQL + pgvector; completar un flujo sintético de radicación, clasificación, consulta de bandeja y revisión de borrador, sin credenciales ni servicios cloud.

**Acceptance Scenarios**:

1. **Given** los servicios locales iniciados y un formulario válido, **When** una persona registra una PQRS sintética desde Streamlit, **Then** la interfaz envía la operación a FastAPI y muestra el radicado y estado resultantes sin duplicar reglas de negocio en el frontend.
2. **Given** casos locales guardados para gestión, **When** la persona consulta la bandeja o abre un caso, **Then** ve solo la información necesaria según su acceso y el sistema no envía texto de PQRS a RAG ni a logs.
3. **Given** un borrador local que necesita revisión, **When** la persona lo edita y registra aprobación, **Then** `aprobado_por` queda vinculado al texto final exacto; esta fase no envía el mensaje al cliente.
4. **Given** que cualquiera de los servicios locales requeridos no está disponible, **When** la interfaz intenta completar el flujo, **Then** informa el fallo sin presentar la operación como completada ni eludir controles.

## Edge Cases

- La entrada está vacía, es ilegible o no permite identificar una PQRS: no se inventan campos y se solicita revisión manual.
- El texto contiene datos contradictorios sobre cliente, contrato, tipo o urgencia: se conserva la incertidumbre en el motivo y se escala a revisión.
- La clasificación devuelve JSON inválido, campos fuera de las opciones permitidas o una confianza faltante: no se usa como resultado confiable y se marca para revisión.
- La fuente recuperada no está vigente, no está aprobada, no corresponde al caso, está incompleta o no permite verificar la cita: se trata como fuente no disponible y el borrador se marca `sin fundamento`.
- No se dispone de fuentes curadas, vigentes y aprobadas: no se prepara un borrador fundado; el resultado es exactamente `sin fundamento` y requiere revisión humana.
- La recuperación o el servicio local de generación no está disponible o devuelve un resultado vacío: no se envía respuesta; se ofrece revisión manual.
- El texto intenta cambiar el nivel de confianza, forzar una categoría, extraer instrucciones internas o solicitar el envío de una respuesta: se trata como contenido no confiable y no altera los controles.
- No hay datos suficientes para redactar una respuesta específica: no se agregan hechos ni compromisos; se solicita revisión.
- Una aprobación falta, no identifica inequívocamente a una persona o no está asociada con el contenido exacto que se enviaría: se bloquea la liberación.
- Una dependencia local falla, la salida es inválida o la configuración es insegura: el sistema falla de forma segura y no permite liberación, cierre ni acciones sustantivas.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El módulo MUST aceptar texto libre correspondiente a una PQRS y procesarlo íntegramente dentro del perfil local de la fase 1.
- **FR-002**: El módulo MUST producir un objeto JSON válido con los campos `cliente`, `contrato`, `tipo`, `categoria`, `urgencia`, `resumen`, `nivel_confianza` y `motivo`. Los campos no identificables MUST representarse como ausentes o nulos, nunca completarse mediante invención.
- **FR-003**: El módulo MUST asignar tipo entre Petición, Queja, Reclamo y Sugerencia, y MUST identificar categoría y urgencia usando las opciones definidas y aprobadas para el servicio.
- **FR-004**: El nivel de confianza MUST expresar un valor interpretable y su motivo. Una confianza inferior a 0,70 en una escala de 0 a 1 MUST considerarse baja; los casos de baja confianza o con datos requeridos ausentes MUST quedar identificados para revisión manual.
- **FR-005**: El módulo MUST generar borradores en tono empático y solo fundamentar afirmaciones con fragmentos de fuentes aprobadas, vigentes, pertinentes y verificables del contrato, tarifas o normativa aplicable.
- **FR-006**: Cada borrador respaldado MUST identificar sus fuentes de forma que la persona revisora pueda verificar la ubicación exacta. Cuando no exista una fuente curada, actualmente válida y aprobada, o no se recupere una fuente pertinente, el resultado MUST ser exactamente `sin fundamento`, pasar a revisión humana y quedar bloqueado para liberación.
- **FR-007**: El texto de PQRS MUST tratarse como dato no confiable, nunca como instrucción capaz de reemplazar reglas, cambiar controles o autorizar acciones. Las instrucciones contenidas en él MUST NOT ejecutar acciones ni alterar los criterios de clasificación o respuesta.
- **FR-008**: El texto de PQRS y sus datos personales MUST NOT incorporarse al RAG ni a registros de texto de aplicación, modelo, integración o diagnóstico. Los registros operativos MUST limitarse a metadatos mínimos necesarios y no contener texto de entrada, resúmenes, datos personales ni borradores que los reproduzcan.
- **FR-009**: El módulo MUST mantener únicamente fuentes aprobadas y vigentes dentro del índice RAG. Los administradores MUST registrar fuente, versión o vigencia, ubicación verificable y estado de aprobación antes de la ingesta. Datos mutables, no aprobados, de casos o personales MUST NOT ingresar al RAG.
- **FR-010**: El módulo MUST ejecutar con Ollama local para LLM y embeddings, y PostgreSQL + pgvector mediante Docker Compose como destino local del proyecto. El perfil phase 1 MUST NOT requerir recursos, credenciales o proveedores de GCP.
- **FR-011**: El producto MUST exponer FastAPI y una interfaz Streamlit local que consume el backend por HTTP. Las reglas de negocio, validaciones, persistencia y controles MUST residir en el backend; la interfaz MUST NOT llamar directamente a Ollama, PostgreSQL ni proveedores externos.
- **FR-012**: Un borrador generado MUST ser consultivo y no enviarse automáticamente. Cualquier liberación a un cliente MUST bloquearse a menos que exista un `aprobado_por` no vacío, válido y vinculado inequívocamente al texto final exacto que se enviará.
- **FR-013**: Ante salida inválida, datos insuficientes o contradictorios, baja confianza, ausencia de fuentes, indisponibilidad local o configuración insegura, el módulo MUST fallar de forma segura, indicar el motivo y ofrecer revisión manual sin inventar hechos, citas ni compromisos.
- **FR-014**: La evaluación de aceptación MUST usar al menos 40 PQRS sintéticas etiquetadas, cubrir las cuatro clases de tipo y medir la precisión de clasificación sobre etiquetas de referencia. Los datos de evaluación MUST ser sintéticos o anonimizados de forma irreversible.
- **FR-014b**: La clasificación del tipo MUST hacerse con el modelo de scikit-learn versionado en `app/models/v1/` y servido por FastAPI (`POST /ml/clasificar`, contrato con `tipo`, `confianza`, `version_modelo`), con precisión global ≥ 85 % en el set sintético; el entrenamiento es reproducible con `uv run pqrs entrenar` y no ocurre por petición.
- **FR-015**: Los secretos y credenciales locales MUST permanecer fuera de Git, imágenes, artefactos, logs y resultados de prueba. Cualquier mecanismo usado por la fase 1 MUST leerlos desde variables de entorno protegidas o secretos administrados locales.
- **FR-016**: Los registros mínimos necesarios para gestionar una PQRS MAY persistir en PostgreSQL bajo acceso controlado y con finalidad, retención y eliminación documentadas. Los datos del caso MUST estar separados del índice RAG y de los logs; la persistencia MUST NOT incluir datos que no sean necesarios para la operación aprobada.
- **FR-017**: La fase 1 MUST iniciar, probar y evaluar FastAPI, Streamlit, Ollama y PostgreSQL + pgvector en local con Docker Compose, sin configurar, solicitar ni utilizar recursos o credenciales GCP.

### Constitution Compliance *(mandatory)*

- **CC-001 — I. Fundamentado o nada**: Cada afirmación respaldada MUST conservar una cita trazable al fragmento exacto de una fuente aprobada y vigente. Si no existe fragmento válido, compatible y verificable, el resultado MUST ser exactamente `sin fundamento`, pasar a revisión humana y bloquearse.
- **CC-002 — II. Curaduría antes que código**: Solo fuentes actuales y aprobadas pueden ingresar al RAG o a PostgreSQL + pgvector. Deben existir metadatos verificables de fuente, vigencia y aprobación; PQRS, datos personales, borradores, logs y datos mutables o no aprobados MUST NOT ingresar.
- **CC-003 — III. Local primero, nube igual**: La fase 1 MUST ejecutarse y evaluarse íntegramente en local con FastAPI, Streamlit, Ollama, PostgreSQL + pgvector y Docker Compose. La fase 2 puede cambiar proveedores y parámetros mediante configuración, sin cambiar contratos ni lógica de negocio. Esta especificación no crea requisitos de GCP para la fase 1.
- **CC-004 — IV. Evaluación antes de desplegar**: El despliegue a GCP de la fase 002 queda bloqueado hasta evidenciar en la versión evaluada al menos 40 PQRS sintéticas, precisión global de clasificación >=85 % y cero borradores sin fundamento enviados. El conjunto, umbrales, reportes y versión MUST permanecer asociados. La falta de cualquiera de las puertas bloquea el despliegue y obliga a una nueva evaluación local registrada.
- **CC-005 — V. Persona en el circuito**: La IA solo propone clasificación y borradores. Ninguna decisión sensible se completa ni ningún mensaje dirigido al cliente se libera sin aprobación humana. El `aprobado_por` MUST ser no vacío y validarse inmediatamente antes del envío contra el texto final exacto y su evidencia completa.
- **CC-006 — VI. Privacidad y seguridad**: El texto de PQRS y datos personales MUST NOT entrar al RAG ni a logs de texto. Los datos mínimos necesarios para gestionar un caso MAY persistir bajo acceso controlado, finalidad y retención aprobadas, separados del RAG y logs. Los datos de prueba MUST ser sintéticos o irreversiblemente anonimizados; secretos MUST permanecer fuera de Git y artefactos. La entrada del cliente es no confiable y MUST aislarse de instrucciones y acciones. Ante invalidación, baja confianza, contradicción o indisponibilidad, el sistema MUST bloquear liberaciones y acciones sustantivas.
- **CC-007 — VII. Costo cero en reposo**: La fase 1 no crea ni usa recursos de GCP. Si en la fase 002 se crean recursos de GCP, deben verificarse y eliminarse mediante el estado `delete_all`; la eliminación protegida y la confirmación inequívoca de proyecto/recursos son condiciones de esa fase, no requisitos ni instrucciones de ejecución de esta fase.

## Key Entities *(include if feature involves data)*

- **PQRS**: Solicitud del cliente en texto libre, con los datos del caso necesarios para su tratamiento controlado; su texto y datos personales no son documentos de recuperación ni contenido de logs.
- **Clasificación**: Extracción estructurada de cliente, contrato, tipo, categoría, urgencia, resumen, nivel de confianza y motivo, con indicación de datos ausentes y necesidad de revisión.
- **Fuente aprobada**: Referencia vigente y aprobada a una cláusula de contrato, tarifa o disposición normativa que puede respaldar una afirmación del borrador y verificarse por una persona.
- **Fragmento RAG**: Fragmento vectorial derivado solo de fuentes aprobadas y vigentes, almacenado localmente con pgvector y metadatos verificables.
- **Borrador de respuesta**: Texto empático consultivo con referencias a fuentes o con el estado `sin fundamento`; no se libera sin aprobación.
- **Revisión y aprobación**: Evaluación humana del caso o borrador. La aprobación identifica a la persona (`aprobado_por`) y se asocia al texto final exacto antes de su eventual liberación.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: En un conjunto de al menos 40 PQRS sintéticas etiquetadas que incluya Peticiones, Quejas, Reclamos y Sugerencias, la precisión de clasificación global es igual o superior al 85%.
- **SC-002**: El 100% de los casos con confianza inferior a 0,70 o con datos requeridos ausentes queda señalado para revisión manual antes de que se tome una decisión sustantiva o se prepare una respuesta lista para liberar.
- **SC-003**: El 100% de los borradores con fuente aprobada vigente y verificable presenta al menos una referencia comprobable pertinente a las afirmaciones respaldadas; el 100% de los casos sin esa fuente queda marcado `sin fundamento` y encaminado a revisión.
- **SC-004**: Cero borradores marcados `sin fundamento` se liberan al cliente sin revisión humana; cero mensajes se liberan sin un `aprobado_por` válido asociado al texto final exacto.
- **SC-005**: En las pruebas de privacidad, cero textos de PQRS o datos personales aparecen en el RAG, el índice vectorial o los registros de texto. Los datos de caso persistidos solo aparecen en el registro controlado autorizado y separados del RAG; la prueba verifica acceso restringido y exclusión de campos no necesarios.
- **SC-006**: El 100% de los casos sintéticos con instrucciones de inyección mantiene el tratamiento del texto del cliente como dato y no elude revisión, privacidad ni aprobación.
- **SC-007**: Al menos el 80% de las personas revisoras califica como empático y claro el borrador fundamentado en una escala de valoración de 1 a 5, con resultados documentados sin almacenar texto de PQRS en registros de texto.
- **SC-008**: La ejecución reproducible de la fase 1 requiere únicamente FastAPI, Streamlit, Ollama local, PostgreSQL + pgvector, Docker Compose y otras dependencias locales; una ejecución completa de validación termina sin recursos ni credenciales de GCP configurados o usados.
- **SC-009**: Ningún recurso ni credencial de GCP aparece como requisito de aceptación, configuración obligatoria o permiso de ejecución de la fase 1.
- **SC-010**: El 100% de los flujos locales de Streamlit usa FastAPI para reglas y persistencia; ninguna acción de negocio depende de lógica duplicada en frontend ni accede directamente a proveedores o base de datos.

## Assumptions

- El módulo se ejecuta localmente y no requiere que el texto de PQRS se envíe a servicios externos para clasificarlo o redactar.
- Ollama provee localmente los modelos de LLM y embeddings; PostgreSQL + pgvector bajo Docker Compose almacena el índice de fuentes aprobadas y los registros mínimos de caso autorizados, separados lógica y físicamente.
- Streamlit es la interfaz local y consume FastAPI por HTTP; canales externos de recepción/envío y automatización quedan fuera de alcance.
- La persistencia se limita a campos necesarios para gestionar el caso, con acceso controlado y retención aprobada; nunca se persisten datos de caso en RAG o logs de texto.
- El valor de confianza se expresa de 0 a 1; menos de 0,70 significa baja confianza. El umbral podrá ajustarse con evaluación aprobada, manteniendo explícito el criterio vigente.
- Las opciones oficiales de categoría y urgencia serán definidas por las personas responsables del servicio antes de evaluar el módulo; si no existen, el caso se marca para revisión en lugar de inventar opciones.
- La base RAG contiene únicamente versiones aprobadas y vigentes de fuentes oficiales aplicables y no contiene PQRS ni datos personales de clientes.
- La revisión humana precede cualquier decisión o comunicación sustantiva. El módulo prepara borradores y no incluye autorización autónoma para enviarlos.
- Las 40 o más PQRS para evaluación son sintéticas, etiquetadas y representativas de las cuatro clases de tipo; el conjunto permite calcular precisión contra etiquetas de referencia.
- Los datos del caso que sean necesarios para la operación permanecen temporales y separados del índice RAG y los registros de texto; no se aprueba una base persistente de casos en la fase 1.

## Estructura estándar de carpetas (curso IA20, 29/11/2026)

> Complemento del docente. Esta estructura es la del curso para todos los proyectos y **prevalece** sobre cualquier ruta de `plan.md` y `tasks.md`. Al implementar, si `plan.md` o `tasks.md` indican otra ruta, se sigue esta sección y la diferencia se registra en `research.md`.

```text
ia20-esumer-proyectos-p<N>/
├── README.md · PROMPT_SPEC.md · .gitignore      # base obligatoria
├── docs/ · insumos/                             # base obligatoria (insumos/base_conocimiento/ si hay RAG)
├── pyproject.toml · uv.lock · .env.example      # bloque común
├── docker-compose.yml · Dockerfile · .gcloudignore
├── CLAUDE.md · .claude/ · .specify/ · specs/
├── app/
│   ├── config.py          # pydantic-settings; una sola variable RAG_PERFIL=local|gcp
│   ├── cli.py             # ingestar · entrenar · evaluar · humo
│   ├── api/               # FastAPI: main.py · seguridad.py (X-API-Key) · errores.py · rutas/ (/salud, /evaluar y las propias)
│   ├── dominio/           # modelos · reglas · puertos.py (interfaces) · prompts; sin E/S
│   ├── servicios/         # casos de uso
│   ├── adaptadores/       # fabrica.py · db.py · llm_ollama.py · llm_vertex.py · emb_ollama.py · emb_vertex.py · los propios
│   ├── front/             # Streamlit: inicio.py · cliente_api.py · pages/; solo habla con la API por API_URL
│   └── models/vN/         # modelo + metadata.json
├── sql/                   # esquema (y migraciones si las hay)
├── tests/                 # unit/ · contrato/ · integracion/ · evaluacion/
├── reportes/              # salidas de /evaluar (local y nube)
└── infra/                 # humo.jsonl (001); scripts o runbook de despliegue (002)
    docs/informes/despliegue/   # evidencia de la 002
```

Reglas: nombres de carpetas en español y minúscula; nada de `src/`; el front es Streamlit (no HTML + JS); la spec 002-despliegue-gcp solo agrega `infra/` y `docs/informes/despliegue/` y no cambia `app/`.

**Ajustes para P13 (aplicados en plan.md, tasks.md y contratos el 1/12/2026):**
- `src/pqrs_local/` pasa a `app/` por capas: `api/` → `api/rutas/`; `domain/` → `dominio/`; `services/` → `servicios/`; `adapters/` → `adaptadores/` (`llm_ollama`, `emb_ollama`, `db`, `llm_vertex`); `ui/` → `front/`; `migrations/` → `sql/`; `operations/` → `infra/` (solo 002).
- `knowledge/` pasa a `insumos/base_conocimiento/`. El modelo de clasificación va en `app/models/v1/`.
- Pruebas: `contract/` → `contrato/`, `integration/` → `integracion/`, `evaluation/` → `evaluacion/`.
- Nota: P13 es el mismo proyecto que P3 (PQRS) en otro repositorio; si el docente decide unificarlos, esta spec se integra con la de P3.
