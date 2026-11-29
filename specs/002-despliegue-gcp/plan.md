# Plan de implementación: Integración temporal del producto aceptado en GCP

**Rama**: `main` (feature `002-despliegue-gcp`) | **Fecha**: 2026-11-29 | **Spec**: [spec.md](spec.md)

**Entrada**: `specs/002-despliegue-gcp/spec.md`, Constitución v2.0.0 y artefactos locales vigentes de `specs/001-clasificar-y-redactar-local/`.

> **Alcance**: este es un plan de diseño, no una implementación ni autorización de nube. Fase 1 debe completar, ejecutar y aceptar localmente FastAPI y Streamlit como un solo producto, con Ollama y PostgreSQL + pgvector en Docker Compose. Fase 2 solo configura e integra ese mismo producto en GCP mediante adaptadores; no crea por primera vez la interfaz, el backend, las reglas o los controles. No se ejecutan comandos GCP, se leen secretos ni se accede a proyectos o servicios cloud. El script `.specify/scripts/setup-plan.ps1` no está presente; la carpeta de feature proviene de `.specify/feature.json` y la rama activa se comprobó como `main`.

## Resumen

La fase 2 toma una versión concreta del producto fase 1 que ya incluye FastAPI y Streamlit, pasó sus pruebas locales y superó la puerta de aceptación. Despliega ambos componentes existentes en Cloud Run, conserva Streamlit como consumidor HTTP de FastAPI y cambia únicamente configuración/adaptadores: Ollama local pasa a Vertex AI Gemini y `text-multilingual-embedding-002`; PostgreSQL + pgvector local pasa a Cloud SQL PostgreSQL + pgvector; los secretos se obtienen mediante Secret Manager. Contratos HTTP, lógica de negocio, taxonomías, criterios de fundamento, estados, revisión humana y reglas de aprobación permanecen iguales.

Antes de cualquier despliegue, para la misma versión candidata debe verificarse evidencia local de **al menos 40 PQRS sintéticas etiquetadas, precisión global ≥85 %, citas válidas y trazables, cero borradores sin fundamento o no respaldados liberados, y pruebas aprobadas de privacidad y aprobación exacta**. Esa puerta no puede sustituirse por pruebas cloud. El uso real de GCP requiere autorización separada y vigente.

El ciclo operativo es exclusivamente **autorizar → desplegar → verificar → destruir → verificar destrucción**. Después de cada demo/prueba, o de una ejecución fallida o interrumpida, el estado debe ser `delete_all`: eliminar todos los recursos creados por fase 2, facturables o no, incluidos Cloud Run, Cloud SQL, secretos y versiones, artefactos/imágenes, almacenamiento, red, identidades y dependencias auxiliares. La destrucción usa proyecto y allowlist exhaustiva de identificadores exactos, confirmación inequívoca y protección de recursos ajenos. No se conservan recursos para reutilización ni se sustituyen por apagado/encendido reversible; un uso posterior puede recrearlos. Solo queda evidencia sintética local.

**Estado real de la entrada**: los artefactos actuales de fase 1 describen el producto local y su puerta, pero el árbol comprobado de este checkout aún no contiene Streamlit ni Docker Compose; por lo tanto, no demuestra que ambos componentes ya existan ni que la aceptación local se haya alcanzado. Esta es una precondición bloqueante, no una autorización para implementar esas capacidades en fase 2.

## Contexto técnico

- **Lenguaje/versión**: Python `>=3.11` según `pyproject.toml`; versión mínima e imagen de despliegue deben ser compatibles con el paquete aceptado.
- **Dependencias y perfiles fijados por alcance**: fase 1: FastAPI, Streamlit, Ollama y PostgreSQL + pgvector local mediante Docker Compose. Fase 2: los mismos FastAPI/Streamlit y contratos; Vertex AI con Gemini y `text-multilingual-embedding-002`, Cloud SQL PostgreSQL + pgvector y Secret Manager, con Cloud Run como destino.
- **Almacenamiento**: PostgreSQL local puede alojar casos mínimos de fase 1 bajo sus políticas aprobadas y pgvector aloja solo conocimiento aprobado. En GCP, Cloud SQL se limita a fuentes RAG aprobadas y datos sintéticos efímeros de prueba; no se autoriza persistencia de casos personales de PQRS.
- **Pruebas**: suite de contrato, unidad, integración local y evaluación de fase 1; para habilitar despliegue debe adjuntarse evidencia versionada que pase íntegramente la puerta anterior. Después se comparará el mismo corpus sintético local/GCP. Las pruebas cloud no establecen aceptación inicial.
- **Plataforma**: Docker Compose local en fase 1; Cloud Run para ambos componentes existentes en fase 2; Cloud SQL y Secret Manager son recursos temporales de esta fase.
- **Tipo de proyecto**: aplicación web FastAPI + Streamlit con adaptadores configurables, base relacional/vectorial y operación temporal.
- **Metas de rendimiento**: no hay SLO aprobado. La equivalencia de negocio y seguridad es obligatoria; métricas de capacidad/latencia no se inventan en este plan.
- **Restricciones**: no cambiar reglas, contratos ni controles; no enviar datos personales de PQRS a RAG, logs o evidencia; no incluir secretos en Git, imágenes, salidas ni informes; no operar GCP sin autorización; borrar todos los recursos de fase 2 después de cada uso.

## Comprobación constitucional

### Antes de investigación — puerta de diseño

| Principio | Resultado | Control requerido |
|---|---|---|
| I. Fundamentado o nada | **Pasa en diseño** | Solo fuentes actuales, aprobadas y verificables sustentan borradores; cita inválida/ausente produce exactamente `sin fundamento`, revisión humana y bloqueo de liberación. |
| II. Curaduría antes que código | **Pasa en diseño** | El RAG local o cloud contiene únicamente conocimiento aprobado y vigente; PQRS, PII y borradores no se indexan. |
| III. Local primero, nube igual | **Pasa en diseño; gate local pendiente** | FastAPI y Streamlit deben existir y pasar localmente antes de fase 2. GCP sustituye configuración/adaptadores, no lógica, contratos ni comportamiento. |
| IV. Evaluación antes de desplegar | **Pasa en diseño; precondición bloqueante** | Evidencia local, para la versión exacta: ≥40 sintéticos, ≥85 %, citas válidas, cero borradores no respaldados liberados y pruebas aprobadas de privacidad/aprobación. Sin evidencia completa no se inicia despliegue ni se crean recursos. |
| V. Persona en el circuito | **Pasa en diseño** | Se conserva la revisión humana; toda liberación que exista en el producto exige `aprobado_por` válido asociado al texto final exacto. No se crea un canal para eludirlo. |
| VI. Privacidad y seguridad | **Pasa en diseño** | Sin PII de casos en RAG, logs de texto, artefactos o evidencia; pruebas sintéticas; secretos solo desde gestión protegida; fallos seguros. Cloud SQL no almacena casos personales. |
| VII. Costo cero en reposo | **Pasa en diseño** | Política obligatoria `delete_all`, incluso ante fallo/terminación; lista exacta y confirmada; ningún recurso de fase 2 se conserva y ningún recurso ajeno se toca. |

**Resultado previo**: no hay excepción ni conflicto de política en el diseño. La aceptación local y autorización cloud aún no están demostradas y son gates de ejecución, no motivos para suavizar los siete principios.

## Enfoque y decisiones de arquitectura

1. **Mismo producto, dos perfiles**: la versión aceptada de FastAPI y Streamlit se empaqueta sin reimplementar la UI o negocio. Streamlit consume FastAPI por HTTP; solo configuración y adaptadores seleccionan proveedores/almacenamiento.
2. **Contrato estable**: [`specs/001-clasificar-y-redactar-local/contracts/openapi.yaml`](../001-clasificar-y-redactar-local/contracts/openapi.yaml) es el baseline de negocio. No se agregan rutas ni formatos incompatibles en fase 2. Si el producto local aprobado cambia antes de la integración, se usa su versión actualizada y aprobada como baseline.
3. **Proveedores definidos**: local usa Ollama; GCP usa Gemini sobre Vertex AI y `text-multilingual-embedding-002`. Un fallo de configuración o proveedor es observable y seguro, nunca un fallback de perfil que altere comportamiento.
4. **Datos acotados**: la base GCP puede alojar únicamente fuentes aprobadas para RAG y datos sintéticos efímeros requeridos para verificar el mismo comportamiento. No se envían ni persisten casos reales, PII, resúmenes o borradores de casos.
5. **Evaluación de paridad**: se reejecuta el conjunto sintético versionado en ambos perfiles. Se comparan contratos, clasificación, citas, `sin fundamento`, revisión y controles de aprobación; ninguna variación puede permitir una acción o liberación que el perfil local bloquearía.
6. **Operación destruible**: inventariar durante el despliegue cada recurso creado y sus dependencias; limitar `destroy` al proyecto exacto y los identificadores de la allowlist confirmada. Reconciliar inventario antes de destruir; verificar después que no queda recurso de fase 2. Si la allowlist no es exhaustiva o hay ambigüedad, detenerse sin eliminar.
7. **Evidencia**: conservar localmente resultados sintéticos de aceptación, equivalencia, privacidad, aprobación y verificación de destrucción. Excluir contenido personal, secretos y credenciales.

## Decisiones de implementación aún abiertas

Estas decisiones no cambian los proveedores, el producto, los umbrales, el contrato, la privacidad ni `delete_all` ya fijados:

- **Gate de entrada y versionado**: confirmar el identificador de versión/artefactos aceptados de FastAPI y Streamlit y adjuntar la evidencia local íntegra correspondiente. Hasta que ambas cosas existan y pasen, fase 2 no avanza.
- **Topología Cloud Run**: decidir uno o dos servicios para FastAPI/Streamlit, URL/ruta de comunicación, autenticación, exposición de red, health/readiness y forma de contener/arrancar cada artefacto existente. No puede cambiar su relación HTTP ni crear una UI nueva.
- **Empaquetado y compatibilidad**: fijar versión de Python, imagen base, dependencias, proceso de arranque y método de build reproducible para los artefactos locales aceptados.
- **Configuración operacional**: proyecto y región autorizados, tamaños/cuotas, parámetros no secretos y criterios de salud. Esos valores se fijan en una autorización posterior; no se escriben aquí ni se presume un proyecto.
- **Identidades y secretos**: inventario de referencias (no valores), identidad runtime, mínimo privilegio, lectura/rotación y permisos de Secret Manager.
- **Cloud SQL e índice**: versión de PostgreSQL/pgvector, esquema del corpus aprobado, carga/borrado de datos sintéticos y reconstrucción/versionado del índice para el embedding cloud escogido. No habilitar almacenamiento de casos personales.
- **Allowlist y destrucción**: formato del inventario y de la confirmación inequívoca, captura de dependencias transitivas y método de demostrar que ningún recurso ajeno fue cambiado. Debe resolverse antes de cualquier operación real; si no es inequívoco, no se despliega.
- **Comparación de generación**: definir métricas/tolerancias para comparar salidas no deterministas sin relajar citas, fundamento, revisión, contratos ni bloqueos.
- **SLO**: acordar latencia/concurrencia solo si se requiere, sin alterar los gates funcionales.

El backlog `tasks.md` fue reconciliado con la spec y la Constitución VII: exige autorización explícita, despliegue, verificación, destrucción total y verificación de destrucción. Sus casillas siguen pendientes porque describen trabajo por ejecutar; su existencia no demuestra implementación ni aceptación local. La checklist de calidad de especificación tampoco equivale a autorización para operar GCP.

## Estructura del proyecto

### Artefactos de fase 2 presentes

```text
specs/002-despliegue-gcp/
├── checklists/
│   └── requirements.md
├── contracts/
│   └── runtime-and-operations.md
├── data-model.md
├── plan.md
├── quickstart.md
├── research.md
├── spec.md
└── tasks.md
```

### Baseline de fase 1 y árbol de aplicación comprobado

```text
specs/001-clasificar-y-redactar-local/
├── checklists/requirements.md
├── contracts/openapi.yaml
├── data-model.md
├── plan.md
├── quickstart.md
├── research.md
├── spec.md
└── tasks.md

src/pqrs_local/
├── adapters/                 # adaptadores heredados/stubs en el checkout actual
├── api/                      # rutas FastAPI existentes
├── domain/                   # modelos y enums
├── observability/
├── services/                 # clasificación, borrador, RAG y aprobación
├── config.py
└── main.py

tests/
├── contract/
├── evaluation/
│   └── fixtures/
├── integration/
└── unit/

knowledge/
insumos/
docs/
```

También existen `.specify/memory/constitution.md`, `.specify/templates/`, `PROMPT_SPEC.md`, `README.md`, `ficha-tecnica.md`, `pyproject.toml` y `requirements.txt`. En el checkout actual no aparecen `streamlit_app.py`, configuración de Docker Compose, Dockerfile, adaptadores funcionales de Ollama/PostgreSQL/pgvector ni infraestructura GCP. Esos componentes locales deben ser completados y aceptados en fase 1 antes de que fase 2 pueda integrarlos; no se atribuyen aquí como existentes.

**Decisión de estructura**: conservar la aplicación y el OpenAPI aceptados de fase 1 como entrada inmutable de negocio; incorporar configuración/adaptadores de destino según las decisiones de implementación aprobadas. Los nuevos elementos de infraestructura, empaquetado y automatización no se declaran como presentes hasta ser diseñados posteriormente.

## Trazabilidad de requisitos

| Requisito | Diseño | Evidencia/gate |
|---|---|---|
| FR-001, FR-006 | Desplegar ambos artefactos locales ya aceptados; Streamlit llama a FastAPI por HTTP. | Versiones y pruebas de aceptación local de los dos componentes. |
| FR-002, FR-003 | Puerta local bloqueante antes de cualquier creación GCP. | ≥40 sintéticos, ≥85 %, citas válidas, cero no respaldados liberados, privacidad/aprobación aprobadas. |
| FR-004, FR-005, FR-011 | Cambiar solo configuración/adaptadores y verificar equivalencia con mismos casos. | Contratos y comportamientos funcionales iguales; cualquier desviación bloquea aceptación. |
| FR-007, FR-008 | Solo conocimiento aprobado en RAG; Cloud SQL sin casos personales; pruebas sintéticas. | Verificación de curaduría, privacidad, artefactos y logs. |
| FR-009, FR-010 | Secreto administrado, identidad de mínimo privilegio y aprobación humana exacta. | Pruebas sin secretos expuestos y bloqueos ante aprobación ausente/alterada. |
| FR-012 | Autorización cloud separada del plan y de la aceptación local. | Sin autorización vigente no se opera ni se crean recursos. |
| FR-013–FR-016 | Desplegar-verificar-destruir-verificar; `delete_all` con allowlist exacta. | Cero recursos de fase 2 tras cada uso; solo evidencia sintética local. |

## Re-evaluación constitucional después del diseño — puerta de salida

| Principio | Resultado | Verificación de diseño |
|---|---|---|
| I. Fundamentado o nada | **Pasa** | Citas verificables de fuentes aprobadas; `sin fundamento` y revisión bloquean liberación no sustentada. |
| II. Curaduría antes que código | **Pasa** | RAG solo de fuentes aprobadas/vigentes; casos y PII excluidos. |
| III. Local primero, nube igual | **Pasa en política; aceptación pendiente** | Ambos componentes deben pasar primero en local; integración cloud no reimplementa negocio ni contratos. |
| IV. Evaluación antes de desplegar | **Pasa como gate; evidencia pendiente** | Los cinco requisitos de aceptación local son obligatorios y no sustituibles por resultados GCP. |
| V. Persona en el circuito | **Pasa** | Se mantiene la aprobación del texto final exacto; no se agrega ruta de omisión. |
| VI. Privacidad y seguridad | **Pasa** | Solo datos sintéticos para verificación cloud; sin PII en RAG/logs/evidencia ni secretos expuestos; fallos cerrados. |
| VII. Costo cero en reposo | **Pasa** | Destrucción exhaustiva e idempotente tras todo uso, confirmación/allowlist exactas y protección de recursos ajenos. |

**Resultado**: el diseño respeta los siete principios y no solicita excepciones. El diseño no autoriza implementación o acceso cloud. La puerta local, decisiones operativas anteriores y autorización separada son obligatorias antes de operar; la allowlist y `delete_all` son condiciones no negociables.
