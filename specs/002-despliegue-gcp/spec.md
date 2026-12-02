# Feature Specification: Integración y despliegue temporal en GCP

**Feature Branch**: `002-despliegue-gcp`

**Created**: 2026-11-29

**Status**: Draft

**Constitution**: v2.0.0

**Input**: User description: "Actualizar la especificación de fase 002 para integrar y verificar en GCP el producto local aprobado de fase 001, sin desarrollar allí por primera vez la interfaz ni la lógica de negocio. Cambiar únicamente configuración y adaptadores; comparar contratos y comportamiento; bloquear el despliegue hasta evidenciar aceptación local; proteger privacidad, fuentes y aprobación humana; y destruir de forma idempotente todos los recursos GCP creados para la fase después de pruebas o demostración. La destrucción exige confirmación inequívoca y una lista exacta de proyecto y recursos permitidos, nunca afecta recursos ajenos. La ejecución real en GCP requiere autorización separada."

## Alcance de fase 002

Esta fase recibe como entrada el producto de clasificación y redacción que ya exista, haya sido evaluado localmente y haya sido aceptado en fase 001. En particular, trata la interfaz local Streamlit que consume FastAPI por HTTP y el backend FastAPI local como artefactos existentes y ya aceptados; también recibe la lógica de PQRS, sus contratos funcionales y los controles del negocio como implementaciones localmente aceptadas. No es la fase donde se crean por primera vez FastAPI, Streamlit, la lógica de PQRS, sus contratos funcionales o los controles del negocio. La fase 002 solo integra y verifica la configuración y los adaptadores necesarios para desplegar ambos componentes y ejecutar en GCP el comportamiento ya aceptado localmente.

El perfil GCP puede sustituir proveedores mediante configuración (`RAG_PERFIL=gcp`): Vertex AI con Gemini y `text-multilingual-embedding-002`, Cloud SQL PostgreSQL + pgvector, y secretos administrados mediante Secret Manager. Cloud Run es el destino de ejecución. La selección de proveedores no puede bifurcar ni cambiar la lógica, los contratos, los umbrales, las decisiones humanas, el fundamento ni los resultados de negocio del perfil local.

**Puerta obligatoria previa a cualquier despliegue**: debe existir evidencia de aceptación de fase 001 asociada a la versión que se pretende integrar: al menos 40 PQRS sintéticas etiquetadas; precisión global de clasificación de al menos 85 %; citas válidas y trazables; cero borradores sin fundamento o con afirmaciones no respaldadas liberados; y pruebas aprobadas de privacidad y aprobación humana. Las pruebas de aprobación deben verificar tanto el bloqueo cuando falta `aprobado_por` o el contenido aprobado no coincide, como la aceptación únicamente del contenido final exacto asociado a una persona aprobadora. Si falta evidencia, no se autoriza ni inicia el despliegue GCP.

**Entrada dual aprobada**: la versión revisada de fase 001 aprueba FastAPI y Streamlit como el par de aplicación local y exige que Streamlit consuma FastAPI por HTTP. Por tanto, fase 002 debe incorporar y desplegar ambos componentes como artefactos existentes. FastAPI conserva las reglas de negocio, la persistencia y los controles; Streamlit conserva la interfaz de usuario y no duplica lógica de negocio. Cualquier diferencia entre el paquete local y GCP debe resolverse mediante configuración o adaptadores, no creando o redefiniendo la interfaz o la lógica por primera vez en GCP.

El ciclo requerido es **autorizar por separado → desplegar → verificar → destruir → verificar destrucción**. No se define apagado/encendido reversible ni se conservan bases de datos, secretos u otros recursos GCP para un uso posterior. Después de cada prueba o demostración, el estado requerido es `delete_all`: se eliminan todos los recursos creados por fase 002, sean o no facturables. Solo se conserva evidencia sintética, local y libre de secretos. Esta especificación no concede autorización para usar GCP ni ejecutar operaciones reales.

## Clarifications

### Session 2026-12-01 (decisión del docente)

- Q: ¿Destruir todo después de cada prueba o apagar? → A: **Apagar** entre la clase de nube y el Demo Day: Cloud Run con mínimo 0 instancias y Cloud SQL con `activation-policy NEVER` (solo se cobra el almacenamiento), con scripts `infra/apagar.sh` y `infra/encender.sh` idempotentes. La destrucción completa (`delete_all`, con la allowlist exacta de FR-014) se hace **después del Demo Day**, con el docente. Esta decisión prevalece sobre FR-013 y CC-007 en lo que se contradigan.
- Q: ¿Cómo se despliega? → A: Con scripts en `infra/` (`preparar.sh` con presupuesto de 10 USD antes que recursos, `desplegar.sh`, `verificar.sh` con `infra/humo.jsonl`, `apagar.sh`, `encender.sh` y `destruir.sh`), dos servicios de Cloud Run con la misma imagen (API FastAPI y front Streamlit con `API_URL`), Cloud SQL PostgreSQL 16 + pgvector, Vertex AI y Secret Manager. El docente los revisa y los ejecuta en Cloud Shell; el agente no ejecuta `gcloud`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Admitir solo un producto local aceptado (Priority: P1)

La persona responsable confirma que el producto de fase 001 y la versión candidata cumplen y documentan las puertas locales antes de autorizar una integración cloud.

**Why this priority**: La evaluación local es un bloqueo de la Constitución; GCP no puede utilizarse para desarrollar o validar por primera vez la funcionalidad de negocio.

**Independent Test**: Presentar evidencia versionada de aceptación local y verificar los umbrales y resultados de cada prueba requerida. Retirar o invalidar cualquiera de las evidencias y comprobar que el estado de despliegue permanece bloqueado.

**Acceptance Scenarios**:

1. **Given** evidencia local asociada a la versión candidata con al menos 40 PQRS sintéticas, precisión de clasificación >=85 %, citas trazables válidas, cero borradores no fundamentados liberados, pruebas de privacidad aprobadas y pruebas de aprobación exacta aprobadas, **When** la responsable verifica la puerta, **Then** se declara elegible para solicitar autorización separada de despliegue.
2. **Given** evidencia ausente, incompleta, fallida, de otra versión o con umbral incumplido, **When** se solicita iniciar el despliegue, **Then** este permanece bloqueado y no se crean recursos de GCP.
3. **Given** que se propone desplegar una versión local de FastAPI, Streamlit o una capacidad de negocio que no existe en el paquete aceptado o no pasó las pruebas locales, **When** se revisa el alcance, **Then** se excluye o bloquea hasta que el paquete esté formalmente implementado y aceptado localmente en fase 001.

### User Story 2 - Integrar proveedores GCP sin cambiar el producto (Priority: P1)

Tras superar la puerta y contar con autorización específica, una persona responsable ejecuta pruebas sintéticas del perfil GCP para verificar que el producto local aprobado conserva sus contratos y comportamiento de negocio al cambiar únicamente configuración y adaptadores.

**Why this priority**: La fase 002 demuestra la portabilidad a GCP del mismo producto; no crea una segunda implementación funcional.

**Independent Test**: Ejecutar los mismos casos sintéticos versionados en el perfil local aprobado y el perfil GCP autorizado; comparar contratos de entrada/salida, resultados relevantes, citas, revisión, estados `sin fundamento` y bloqueos de aprobación.

**Acceptance Scenarios**:

1. **Given** la puerta de fase 001 aprobada y autorización explícita para la ejecución cloud, **When** se configura `RAG_PERFIL=gcp`, **Then** el perfil selecciona Vertex AI (Gemini y `text-multilingual-embedding-002`) y Cloud SQL PostgreSQL + pgvector mediante adaptadores, sin reemplazar el código o los contratos de negocio aceptados.
2. **Given** el mismo conjunto de casos sintéticos aprobado, **When** se ejecuta en perfiles local y GCP, **Then** todos los contratos y comportamientos funcionales definidos por la versión local se conservan, incluidas citas, revisión humana, `sin fundamento` y el bloqueo de liberación.
3. **Given** una fuente ausente, no aprobada, vencida o no verificable, **When** se genera o verifica un borrador en GCP, **Then** no se trata como fundamentado y no puede liberarse.
4. **Given** `aprobado_por` ausente, inválido o asociado a contenido distinto del texto final, **When** se intenta liberar una respuesta, **Then** se bloquea exactamente como en el perfil local; solo el texto final exacto asociado a la aprobación humana válida supera el control.
5. **Given** falta de configuración, permisos, secreto o disponibilidad de Vertex AI, Cloud SQL o red, **When** se verifica la operación, **Then** el fallo es observable, seguro y sin exponer texto de PQRS, datos personales ni secretos; no se altera el comportamiento aprobado ni se libera contenido.

### User Story 3 - Desplegar, verificar y destruir de forma segura (Priority: P1)

Una persona autorizada realiza una prueba o demostración temporal en GCP y elimina después todos los recursos creados para fase 002, sin afectar recursos ajenos ni conservar estado cloud para una ejecución posterior.

**Why this priority**: La política de costo cero en reposo exige destrucción completa; detener servicios o conservar datos, bases de datos o secretos no satisface el requisito.

**Independent Test**: Con autorización separada y un inventario exacto de recursos de fase 002, desplegar y verificar un entorno sintético, ejecutar la destrucción al menos dos veces y comprobar que todos los recursos objetivo desaparecieron y ningún recurso fuera de la lista cambió.

**Acceptance Scenarios**:

1. **Given** que no existe autorización real independiente o la puerta local no está aprobada, **When** se solicita una operación real de GCP, **Then** no se ejecuta ni se crean recursos.
2. **Given** autorización independiente vigente, puerta local aprobada y un alcance de recursos identificado, **When** se despliega para probar o demostrar, **Then** se despliegan FastAPI y Streamlit desde sus paquetes locales aceptados, solo se crean los recursos incluidos en el alcance aprobado y se usan datos sintéticos.
3. **Given** que finaliza la prueba o demostración, **When** se solicita `destroy`, **Then** la operación exige confirmación clara que identifique el proyecto exacto y una lista exhaustiva de identificadores exactos de recursos permitidos para eliminar; falla de forma segura ante confirmación ausente/ambigua, discrepancia de proyecto o recurso no incluido.
4. **Given** una solicitud de destrucción confirmada, **When** se ejecuta `destroy`, **Then** elimina idempotentemente todos los recursos creados por fase 002, incluidos Cloud Run, Cloud SQL, secretos y versiones en Secret Manager, artefactos/imágenes, almacenamiento, red, identidades y cualquier otro recurso creado; no modifica ni elimina el proyecto ni recursos fuera de la lista confirmada.
5. **Given** que el entorno ya fue eliminado total o parcialmente, **When** se repite `destroy`, **Then** converge al mismo estado sin recrear recursos ni tocar recursos ajenos; la verificación final confirma que no quedan recursos de fase 002.
6. **Given** evidencia de prueba necesaria, **When** se finaliza la fase, **Then** se conserva únicamente localmente evidencia sintética, sin datos personales ni secretos; no se conserva en GCP una base de datos, secreto, imagen, artefacto u otro recurso creado para la fase.

### Edge Cases

- La evidencia de fase 001 corresponde a otra versión, no documenta los resultados requeridos o no puede verificarse: la puerta se considera fallida y no se despliega.
- El paquete local no contiene o no identifica inequívocamente tanto FastAPI como Streamlit como artefactos aceptados de fase 001: la fase 002 bloquea la integración hasta confirmar la versión, los contratos y la aceptación local de ambos componentes.
- El perfil GCP presenta una diferencia funcional respecto al perfil local: la integración falla aceptación y no puede considerarse lista; no se corrigen ni redefinen reglas de negocio en fase 002.
- Vertex AI, Cloud SQL, Secret Manager, red o identidad no están disponibles: falla de forma segura, sin datos personales en RAG o logs de texto, secretos expuestos ni liberación de contenido no aprobado.
- Una fuente está desactualizada, no aprobada o no permite comprobar una cita: el borrador se trata como `sin fundamento`, requiere revisión humana y no se libera.
- Se altera el texto después de su aprobación, `aprobado_por` es vacío/ambiguo, o se pierde el vínculo a la versión aprobada: la liberación se bloquea.
- La lista de destrucción omite un recurso creado por fase 002, contiene un identificador que no coincide, o incluye recursos de terceros/fuera de alcance: `destroy` se detiene sin actuar sobre objetivos ambiguos o ajenos; se actualiza y vuelve a confirmar la lista exacta.
- Un recurso ya no existe durante una segunda destrucción: el resultado es idempotente y se verifica que no queden recursos objetivo.
- La fase termina de forma anticipada o la demostración falla: se aplica igualmente `delete_all` a los recursos creados y se conserva solo evidencia sintética local.
- Los datos de prueba incluyen texto real de PQRS o datos personales: no se suben ni registran; la ejecución se detiene y se descarta ese material.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: La fase 002 MUST aceptar como entrada únicamente el producto y la versión de fase 001 que existan, hayan pasado aceptación local y tengan evidencia asociada. Esa entrada incluye tanto el backend FastAPI como la interfaz Streamlit que consume FastAPI por HTTP. MUST NOT desarrollar por primera vez en fase 002 FastAPI, Streamlit, la lógica de negocio, los contratos ni los controles funcionales.
- **FR-002**: Antes de cualquier despliegue GCP, MUST verificarse una puerta documentada de fase 001 para la misma versión candidata: al menos 40 PQRS sintéticas etiquetadas; precisión global de clasificación >=85 %; citas válidas y trazables; cero borradores sin fundamento o con afirmaciones no respaldadas liberados; y pruebas satisfactorias de privacidad y aprobación humana.
- **FR-003**: Si falta o falla cualquier condición de FR-002, el despliegue MUST permanecer bloqueado y MUST NOT crear recursos GCP. La evidencia MUST identificar la versión evaluada, muestra, resultados y pruebas; no se admite sustituir aceptación local por resultados de prueba cloud.
- **FR-004**: El perfil GCP MUST limitarse a sustituir proveedores y configuración del producto local aprobado. MUST conservar el mismo código de negocio, contratos de entrada/salida y comportamiento observable que la versión local; MUST NOT introducir reglas, bifurcaciones de negocio o umbrales exclusivos de GCP.
- **FR-005**: Cuando se autorice por separado la integración GCP, `RAG_PERFIL=gcp` MUST seleccionar los adaptadores aprobados para Vertex AI con Gemini y `text-multilingual-embedding-002`, Cloud SQL PostgreSQL + pgvector y gestión de secretos mediante Secret Manager. Los detalles operativos no podrán eludir FR-002 ni alterar los contratos.
- **FR-006**: FastAPI y Streamlit incluidos en el despliegue MUST existir como componentes locales aceptados y pasar sus pruebas de aceptación local antes de fase 002. La fase 002 MUST desplegar ambos componentes y mantener a Streamlit como consumidor de FastAPI por HTTP; Streamlit MUST NOT convertirse en segunda implementación de lógica de negocio ni llamar directamente a Ollama, PostgreSQL, pgvector u otros proveedores. La evidencia de fase 002 MUST registrar las versiones aprobadas de ambos artefactos.
- **FR-007**: El RAG MUST contener exclusivamente fuentes actuales, aprobadas y verificables, con su vigencia y estado de aprobación identificables. Texto de PQRS, datos personales, borradores sin validar, logs de texto y datos mutables/no aprobados MUST NOT incorporarse al RAG.
- **FR-008**: El perfil GCP MUST cumplir la Ley 1581 de 2012 y MUST NOT escribir texto personal de PQRS en RAG, registros de texto de aplicación/modelo/integración/diagnóstico, artefactos ni evidencia. Las verificaciones de fase 002 MUST usar exclusivamente datos sintéticos o irreversiblemente anonimizados; el contenido personal no se conservará en almacenamiento cloud ni local como evidencia.
- **FR-009**: Secretos y credenciales MUST permanecer fuera de Git, imágenes, artefactos, resultados de prueba, salidas de consola y registros. Los tests MUST confirmar ausencia de secretos en cada destino cubierto.
- **FR-010**: Toda liberación de respuesta MUST exigir `aprobado_por` no vacío y válido, vinculado inequívocamente al texto final exacto inmediatamente antes de liberarlo. Sin aprobación válida o si el texto difiere, MUST bloquearse. Ningún adaptador, proveedor, reintento o ruta administrativa puede eludir esta regla.
- **FR-011**: La integración MUST comprobar con los mismos casos sintéticos y contratos la equivalencia del comportamiento local y GCP, incluidos clasificación, citas, `sin fundamento`, revisión y controles de aprobación. Cualquier diferencia de negocio MUST bloquear la aceptación de fase 002.
- **FR-012**: Toda ejecución real de GCP MUST requerir autorización separada, explícita y vigente, además de superar la puerta local. Esta especificación no autoriza crear, desplegar, modificar ni destruir recursos cloud.
- **FR-013** (ajustado el 1/12/2026: entre la clase de nube y el Demo Day el servicio queda apagado con `infra/apagar.sh`; la destrucción va después del Demo Day): El ciclo operativo MUST ser desplegar, verificar y destruir; MUST NOT ofrecer apagado/encendido reversible como sustituto de destrucción ni retener una base de datos, secreto u otro recurso para un uso futuro. Cada prueba/demo y toda terminación anticipada MUST concluir en `delete_all`.
- **FR-014**: `destroy` MUST requerir confirmación clara que identifique el proyecto GCP exacto y una allowlist exhaustiva de identificadores exactos de los recursos creados por fase 002 que puede eliminar. MUST fallar cerrado ante ausencia, ambigüedad, discrepancia o recurso fuera de esa lista; MUST NOT afectar el proyecto ni recursos ajenos.
- **FR-015**: `destroy` MUST ser idempotente y eliminar todos los recursos creados por fase 002, facturables o no, incluyendo como mínimo Cloud Run, Cloud SQL, Secret Manager y sus secretos/versiones, artefactos e imágenes, almacenamiento, redes, identidades y recursos auxiliares creados. La verificación posterior MUST confirmar que no quedan recursos de fase 002 y que no cambió ningún recurso fuera de la allowlist.
- **FR-016**: Después de destruir, el único resultado conservable MUST ser evidencia sintética almacenada localmente, sin texto personal, secretos, credenciales ni artefactos cloud residuales. La evidencia de destrucción MUST ser verificable sin almacenar los valores de secretos o datos personales.

### Constitution Compliance *(mandatory)*

- **CC-001 — I. Fundamentado o nada**: Solo fuentes aprobadas, actuales y trazables respaldan borradores. Citas inválidas o no verificables no se consideran fundamento; `sin fundamento` requiere revisión humana y no puede liberarse. Se verifica con fuentes válidas, ausentes, vencidas y no aprobadas.
- **CC-002 — II. Curaduría antes que código**: La configuración cloud mantiene los metadatos de fuente, vigencia y aprobación; únicamente conocimiento aprobado entra al RAG. Se prueban las exclusiones de PQRS, datos personales, borradores y fuentes no aprobadas.
- **CC-003 — III. Local primero, nube igual**: La fase 001 ejecuta y evalúa localmente el producto antes de GCP. El cambio cloud sustituye únicamente proveedores/configuración; código de negocio, contratos y resultados observables se comparan con los mismos casos.
- **CC-004 — IV. Evaluación antes de desplegar**: La puerta exige evidencia versionada de >=40 PQRS sintéticas, precisión >=85 %, citas válidas, cero borradores sin fundamento/no respaldados liberados, y pruebas satisfactorias de privacidad y aprobación. Fallar o carecer de evidencia bloquea cualquier despliegue.
- **CC-005 — V. Persona en el circuito**: La persona conserva todas las decisiones sensibles. Toda liberación exige `aprobado_por` válido asociado al texto final exacto; se prueban ausencia, invalidez y texto alterado y se bloquea cualquier omisión.
- **CC-006 — VI. Privacidad y seguridad**: El tratamiento cumple Ley 1581; datos personales de PQRS no entran al RAG, logs de texto, artefactos ni evidencia; secretos no entran a Git ni artefactos. Las pruebas usan datos sintéticos y comprueban fallos seguros sin liberación no aprobada.
- **CC-007 — VII. Costo cero en reposo**: Tras cualquier prueba/demo o terminación, todos los recursos creados por fase 002 se destruyen idempotentemente (`delete_all`), incluyendo Cloud Run, Cloud SQL, Secret Manager y recursos auxiliares. La destrucción requiere confirmación exacta de proyecto y allowlist, protege recursos ajenos y deja solo evidencia sintética local. La autorización real de GCP es independiente y no se concede por esta especificación.

### Key Entities *(include if feature involves data)*

- **Producto local aceptado**: Versión concreta de fase 001, con interfaz aprobada, contratos, código de negocio y evidencia local de aceptación.
- **Evidencia de puerta**: Resultados versionados de las pruebas locales cuantitativas y de fundamento, privacidad y aprobación requeridas para habilitar solicitud de despliegue.
- **Perfil de ejecución**: Configuración local o GCP que puede cambiar proveedores, pero no contratos ni comportamiento de negocio.
- **Allowlist de destrucción**: Proyecto GCP exacto e inventario exhaustivo de identificadores de recursos creados por fase 002, confirmado para una operación específica de destrucción.
- **Evidencia sintética local**: Reportes de prueba y destrucción retenidos localmente, sin datos personales, texto real de PQRS ni secretos.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El 100 % de los intentos de despliegue sin evidencia local completa para la misma versión candidata permanece bloqueado y crea cero recursos GCP.
- **SC-002**: La puerta de fase 001 se demuestra con al menos 40 casos sintéticos etiquetados, precisión global >=85 %, citas válidas y trazables, cero borradores no fundamentados/no respaldados liberados, y resultados aprobados de pruebas de privacidad y aprobación exacta.
- **SC-003**: El 100 % de los casos sintéticos de aceptación comparados conserva los contratos, decisiones y resultados de negocio aprobados localmente; cero liberaciones ocurren sin `aprobado_por` válido asociado al texto final exacto.
- **SC-004**: En el 100 % de las pruebas de privacidad, no aparece texto personal de PQRS en RAG, logs de texto, artefactos ni evidencia; cero secretos aparecen en Git, artefactos, resultados o registros.
- **SC-005**: El 100 % de las pruebas/demo y terminaciones anticipadas concluye con cero recursos creados para fase 002 en GCP y solo evidencia sintética local retenida.
- **SC-006**: El 100 % de las pruebas de `destroy` sin confirmación exacta, con allowlist ambigua o con discrepancia del proyecto no elimina recursos; con confirmación válida, elimina todos y únicamente los recursos incluidos en la allowlist, incluso al repetirse.
- **SC-007**: Las personas responsables pueden verificar mediante evidencia local que el ciclo desplegar-verificar-destruir se completó sin pérdida de controles, exposición de datos ni cambios a recursos ajenos.

## Assumptions

- La aceptación de fase 001 es un requisito previo y una dependencia externa de esta fase; su evidencia debe corresponder al código/versión que se integra, no se presume aprobada por existir este documento.
- La especificación revisada de fase 001 aprueba tanto FastAPI como Streamlit como artefactos locales: FastAPI contiene la lógica y los controles del backend y Streamlit consume FastAPI por HTTP. Ambos componentes deben estar incluidos en el paquete candidato aceptado; fase 002 no crea ni completa ninguna interfaz o lógica que falte.
- Para esta fase temporal de prueba/demo, Cloud SQL solo contiene conocimiento aprobado y registros de casos sintéticos; no se usan casos reales de clientes. Los registros locales de fase 001 no se copian al entorno GCP. Toda la base y sus datos sintéticos se eliminan al terminar mediante `delete_all`.
- La elección de región, proyecto, dimensionamiento, identidad y recursos concretos de ejecución se resolverá en planificación y autorización separada; no cambia el principio de borrar todo recurso creado al finalizar.
- Los recursos previos o compartidos del proyecto GCP no son propiedad de fase 002 y nunca se eliminan. La allowlist identifica de forma inequívoca, para cada operación, solo los recursos creados por esta fase.
- No se asume autorización para desplegar en GCP. Cualquier ejecución real exige autorización separada antes de crear recursos y termina con destrucción completa, aunque falle la prueba.
- Los datos y reportes retenidos para aceptación y auditoría son sintéticos, locales y no incluyen texto real de PQRS, datos personales, secretos ni credenciales.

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

**Ajustes para P13 en esta spec (1/12/2026):** `src/pqrs_local/operations/` pasa a `infra/` como scripts de bash más su lógica de verificación; la evidencia va en `docs/informes/despliegue.md` y `docs/informes/apagado.md`.
