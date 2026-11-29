# Plan de implementación: Despliegue en Google Cloud con perfil GCP

**Rama**: `main` (la spec identifica la característica `002-despliegue-gcp`) | **Fecha**: 2026-11-29 | **Spec**: [spec.md](spec.md)

**Entrada**: Especificación de `specs/002-despliegue-gcp/spec.md`

> **Alcance de este artefacto**: diseño para revisión, no implementación. La spec consultada está en estado `Draft`. `tasks.md` ya fue generado como lista de trabajo futuro, pero no aprueba las decisiones pendientes ni autoriza la implementación. No se modificó código, no se desplegó ni se accedió a proyectos, secretos o servicios cloud. No existe un script local `setup-plan` en `.specify/scripts/`; por tanto, no se ejecutó el paso de setup ni se obtuvo JSON de metadatos. Rama y estado se comprobaron directamente con Git. Los cambios de código/infraestructura que se deriven de este plan quedan sujetos a las aprobaciones indicadas abajo.

## Resumen

Preparar —una vez resueltas las puertas de decisión— un perfil `RAG_PERFIL=gcp` que ejecute las capacidades de FastAPI y una futura interfaz Streamlit en Cloud Run, use Gemini/Vertex AI y `text-multilingual-embedding-002`, y conecte PostgreSQL con pgvector en Cloud SQL. El perfil local solicitado conservaría Ollama y PostgreSQL/pgvector local con Docker Compose. Secret Manager e identidad de servicio protegerían las credenciales; las operaciones de desplegar, apagar y encender deberían converger de forma repetible sin eliminar recursos con estado.

La inspección de este checkout confirma que lo anterior es **destino de la spec, no estado implementado**: hay una API FastAPI con `/clasificar`, `/borrador` y `/salud`, reglas de clasificación locales y un validador utilitario de aprobación. No se encontraron interfaz Streamlit, cliente/adaptador funcional de Ollama, selector `RAG_PERFIL`, conexión PostgreSQL/pgvector, Dockerfile, Compose, ni scripts de infraestructura. Los adaptadores Vertex, GCS y Secret Manager presentes son stubs/protocolos, no integraciones operativas. La aceptación del plan se centra en preservar reglas/privacidad/aprobación y demostrar salud, aislamiento de perfiles e idempotencia con pruebas sin nube; ninguna prueba real de GCP forma parte de este trabajo de planificación.

**Decisión de seguridad provisional y reversible**: hasta que la persona responsable apruebe los límites de datos, el texto de PQRS, datos personales, resúmenes y borradores no se enviarán a Vertex ni a otros servicios externos, ni se guardarán en RAG o logs. Tampoco se diseñará persistencia de casos con datos personales. Esta cautela preserva la Constitución y el plan de fase 001; si impide satisfacer alguna parte de FR-003/FR-004, la implementación debe esperar a una decisión explícita, no cambiar esa política por inferencia.

## Contexto técnico

- **Lenguaje/versión**: Python `>=3.11` según `pyproject.toml`; el entorno virtual existente ejecuta Python 3.12.6. La ficha del curso pide Python 3.12. La versión mínima de despliegue no queda aprobada todavía (ver puerta D-06).
- **Dependencias principales**: FastAPI, Pydantic, `google-genai`, clientes Google Cloud Storage/Secret Manager; pytest y HTTPX como extras de prueba. No están declarados Streamlit, Ollama, controlador PostgreSQL ni pgvector.
- **Almacenamiento**: la API actual no persiste casos; RAG retorna una lista vacía. La spec 002 requiere PostgreSQL/pgvector local y Cloud SQL/pgvector en GCP, pero el alcance de datos persistidos, esquema, retención y uso del índice debe aprobarse antes de diseñar tablas/migraciones.
- **Pruebas**: pytest con dobles/centinelas locales; en el entorno virtual, la suite pasó con `PYTHONPATH=src` (20 passed, 6 warnings). La invocación con Python global no recolectó pruebas porque no tiene pytest; sin `PYTHONPATH=src`, la colección en el entorno virtual tampoco encuentra `pqrs_local`. No se ejecutaron pruebas cloud ni de contenedor.
- **Plataforma destino**: Cloud Run para FastAPI y Streamlit; topología de servicios, autenticación de interfaz/API, conectividad privada con Cloud SQL, región y escalado siguen pendientes. Cloud Run exige que el contenedor de entrada escuche en `0.0.0.0` en el puerto indicado por `PORT` [1].
- **Tipo de proyecto**: API web Python existente; la interfaz web y el almacenamiento relacional son capacidades objetivo aún no presentes.
- **Metas de rendimiento**: no hay SLO de latencia, concurrencia ni disponibilidad aprobado. No se fijan valores de capacidad ni escalado en este plan.
- **Restricciones**: no cambiar reglas ni formatos de negocio por el despliegue; no enviar datos personales a RAG/logs; mantener citas verificables, revisión humana y `aprobado_por` asociado al texto final exacto; sin secretos en repositorio, imagen, salida o logs; sin despliegue ni comandos de nube en esta fase.

## Comprobación constitucional

### Antes de investigación — puerta de diseño

| Principio/puerta | Estado | Evidencia y control de diseño |
|---|---|---|
| I. Spec acordada y trazable | **Condicional; bloquea implementación** | La spec 002 tiene FR-001–FR-012 y criterios medibles, pero indica `Draft`. Se puede diseñar para revisión; la aprobación explícita de la spec y de las decisiones bloqueantes precede a las tareas de implementación. |
| II. La IA propone; la persona decide | **Pasa en diseño, sujeto a verificación** | Se conserva la revisión y no se agrega envío autónomo. El repositorio solo tiene un validador utilitario de `aprobado_por`/digest, no un flujo real de envío ni interfaz de aprobación. |
| III. Diseño para el fallo | **Condicional** | La spec exige estado observable y abstención. La ruta `/salud` actual devuelve valores estáticos (`api: ready`, RAG/Vertex no configurados); faltan pruebas de readiness de PostgreSQL, Vertex, secretos y componentes UI en la arquitectura objetivo. |
| IV. Aprobación registrada antes de liberar | **Pasa por limitación de alcance; no hay liberación implementada** | Existe `validate_release_approval`, pero ninguna ruta libera mensajes. Toda liberación futura deberá validar aprobador válido y digest del texto final inmediatamente antes de enviar; no se define aquí un endpoint de envío. |
| V. Fuente verificable en cada borrador | **Pasa como invariante; integración no demostrada** | El servicio actual no genera borradores fundamentados; el RAG es un stub sin fuentes. Se conserva `sin fundamento` y revisión/bloqueo cuando no exista fuente aprobada verificable. |
| VI. Datos personales fuera de RAG y logs | **Condicional; puerta bloqueante para Vertex y persistencia** | El plan 001 limita el payload cloud a taxonomía controlada y fuentes aprobadas, y la Constitución prohíbe PQRS personales en integraciones/logs. Vertex en la spec 002 no puede recibir texto personal bajo el diseño actual. No se autoriza persistencia de casos hasta aprobar finalidad, acceso, retención, borrado y backups. |

No se identifica una excepción constitucional aprobada. Las decisiones pendientes no autorizan debilitar privacidad, fundamento ni aprobación.

## Diseño y decisiones sujetas a aprobación

1. **Perfiles y proveedores — D-01/D-02**: mantener `RAG_PERFIL=local|gcp` como selector explícito y rechazar ausente/desconocido, sin fallback silencioso. El objetivo asigna Ollama al perfil local y Vertex/Gemini al cloud. Sin embargo, la fase 001 eligió Vertex para generación y `text-embedding-004`, el código clasifica mediante reglas locales, y no existe Ollama ni selector en este checkout. Además, el plan 001 prohíbe enviar texto/PII del caso a Vertex. Antes de implementar debe aprobarse qué operación ejecuta cada proveedor y qué campos, si alguno, pueden salir del proceso. Supuesto seguro: Ollama local puede procesar solo tras revisar su límite de red/logs; Vertex recibe únicamente datos no personales controlados y fuentes aprobadas, nunca el texto PQRS/PII/resumen/borrador. Si la historia exige clasificar texto personal en Vertex, detenerse: no es compatible con la Constitución vigente.
2. **Datos y persistencia — D-03**: PostgreSQL/pgvector es un destino requerido, pero hoy no hay base ni persistencia en la API; el plan 001 propuso procesamiento efímero y GCS para artefactos de conocimiento. No está decidido si Cloud SQL guardará solo conocimiento/vectorizaciones aprobadas o también registros de casos. No se crean tablas de casos ni migraciones hasta que se aprueben propósito, campos mínimos, control de acceso, retención, eliminación, backups/restauración y separación física/lógica del RAG. Supuesto seguro: ningún caso con datos personales persiste; índice y chunks contienen solo fuentes aprobadas. La tabla oficial de extensiones de Cloud SQL advierte que solo se pueden instalar extensiones soportadas y que su instalación requiere privilegios adecuados [2]; la versión exacta de PostgreSQL/pgvector debe verificarse antes de diseñar el esquema.
3. **Interfaz y topología Cloud Run — D-04**: Streamlit no está en el árbol de código ni en las dependencias; FastAPI ya tiene tres rutas documentadas por el contrato de fase 001. La spec requiere que ambos sean accesibles y saludables, pero no decide entre uno o varios servicios Cloud Run ni cómo se enrutan/autentican las llamadas. Opción de evaluación (no decisión): servicios separados para independencia de proceso y salud, frente a un único contenedor con proxy/arranque coordinado. Requiere aprobar topología, autenticación/autorización, exposición pública/privada, URL/API, checks de salud y estrategia de apagado. Cualquier servicio debe respetar el contrato real y `PORT` [1].
4. **Contrato API y aprobación — D-05**: usar `specs/001-clasificar-y-redactar-local/contracts/openapi.yaml` como baseline de `/clasificar`, `/borrador` y `/salud`; el código implementa esas rutas en `api/routes.py`. La spec 001 no define liberación y no existe `/enviar`. Antes de integrar Streamlit, revisar esquemas/estados de salud y confirmar el punto de aprobación; no añadir endpoint de liberación ni cambiar comportamiento de negocio implícitamente. Si la topología introduce una interfaz externa nueva, actualizar un contrato versionado tras la decisión de arquitectura.
5. **Modelo de embeddings e índice — D-06**: `.env.example`, `config.py` y el plan 001 usan `text-embedding-004`; el requisito 002 pide `text-multilingual-embedding-002`. La documentación oficial actual indica 768 dimensiones máximas para `text-multilingual-embedding-002` y fecha de retiro no anterior al 2027-04-01 [3][4]. No se debe mezclar un índice de un modelo con consultas de otro aunque la dimensión coincida. La persona responsable debe aprobar el uso temporal con un plan de migración/reindexado antes del retiro, o autorizar un modelo sustituto; hasta entonces, modelo y formato de índice quedan bloqueados. No inferir el modelo Gemini generativo a partir del modelo de embeddings.
6. **Python y dependencias — D-07**: `pyproject.toml` declara `>=3.11`, la ficha pide 3.12 y el venv observado es Python 3.12.6. Aprobar mínimo y matriz de prueba antes del Dockerfile; verificar versiones compatibles de FastAPI, Streamlit, SDK y driver PostgreSQL. Este plan no cambia manifests ni selecciona una imagen base.
7. **Identidad, secretos y permisos — D-08**: Secret Manager e identidad autorizada son requisitos de destino; el código actual solo lee el nombre/referencia de secreto y no solicita un valor a Secret Manager. Debe decidirse qué secretos existen, quién los provisiona, alcance IAM por secreto, identidad runtime, rotación y mecanismo de consumo. No se selecciona una cuenta, rol, proyecto, método de auth a Cloud SQL ni valor secreto. La guía oficial aconseja mínimo privilegio y acceso mediante ADC/clientes, y desaconseja propagar secretos por archivos o variables de entorno salvo integración autorizada [5].
8. **Operación, proyecto y costos — D-09**: no hay proyecto/ID, región, recursos, presupuesto, cuotas, escalado ni definición de “apagar” aprobados. Definir explícitamente alcance de despliegue/apagado/arranque, recursos efímeros y persistentes, espera de operaciones activas, readiness y reversión. Cualquier automatización futura deberá ser idempotente y nunca borrar Cloud SQL, secretos o configuración persistente al apagar. No se recomienda ejecutar `gcloud` ni crear infraestructura en esta fase.
9. **Identidad de aprobación — D-10**: `aprobado_por` debe identificar de forma inequívoca a una persona autorizada y permanecer asociado al digest del texto final exacto. La Constitución define el control, pero el contrato actual no define el mecanismo para verificar la autorización de esa identidad. Acordar quién puede aprobar, cómo se acredita esa identidad y cómo se registra la aprobación antes de añadir cualquier flujo de liberación. Este plan no agrega ni autoriza un endpoint de envío.

### Diseño de pruebas previsto (sin ejecución cloud)

- Contratos: conservar endpoints y esquemas de fase 001; añadir pruebas de salud y selección de perfil solo cuando sus estados/configuración estén aprobados.
- Perfiles: dobles de Ollama/Vertex/embedding y base; mismo corpus sintético, comparación de reglas/estados/citas, no igualdad literal de texto generado.
- Privacidad: marcadores sintéticos deben faltar en payloads Vertex, RAG, logs, imágenes y almacenamiento no autorizado. Pruebas que detecten intento de enviar texto personal a Vertex deben fallar cerradas.
- Persistencia: verificar que datos de caso no entren al índice; esquema/retención solo tras D-03. Probar restauración y no pérdida antes de habilitar datos persistentes reales.
- Aprobación: probar aprobación ausente, inválida, texto final cambiado y fallo del proveedor; ninguno se puede liberar.
- Operaciones: repetir despliegue/apagado/arranque en un entorno de prueba autorizado dos veces y comprobar convergencia, salud y conservación de datos; no forma parte de esta planificación ni se ejecuta ahora.
- Contenedor/UI: comprobar build reproducible y health/readiness de ambos componentes cuando Streamlit y Dockerfile existan. El repositorio no contiene estos artefactos ni el CLI Docker disponible en PATH.

## Estructura del proyecto

### Documentación de esta característica

```text
specs/002-despliegue-gcp/
├── checklists/
│   └── requirements.md  # Calidad de la spec y gates de readiness
├── contracts/
│   └── runtime-and-operations.md # Contrato de perfiles y operaciones; sin cambiar OpenAPI
├── data-model.md        # Entidades destino; no son esquema implementado
├── plan.md              # Este archivo
├── quickstart.md        # Validación local y escenarios futuros sujetos a gates
├── research.md          # Hallazgos, decisiones y referencias de fase 0
├── spec.md              # Spec existente en Draft
└── tasks.md             # Trabajo futuro, condicionado a decisiones/aprobaciones
```

`contracts/runtime-and-operations.md` registra los límites de ejecución y operación solicitados para esta fase sin versionar una API nueva ni modificar el OpenAPI existente. El contrato HTTP de negocio de fase 001 sigue en `specs/001-clasificar-y-redactar-local/contracts/openapi.yaml`; no se agrega endpoint de liberación. `tasks.md` organiza trabajo futuro, pero no aprueba D-01–D-10 ni la spec.

### Código existente (verificado)

```text
src/pqrs_local/
├── adapters/       # Protocolos/stubs para GCS, credenciales y Vertex
├── api/routes.py   # /clasificar, /borrador, /salud
├── config.py       # configuración no secreta; sin RAG_PERFIL
├── domain/models.py
├── services/       # clasificación por reglas, borrador/RAG stub, aprobación
└── main.py
tests/
├── contract/
├── unit/
├── integration/
└── evaluation/fixtures/
```

No aparece en el árbol actual `streamlit_app.py`, carpeta UI, Dockerfile, Compose, `infra/`, scripts de despliegue, esquema/migración SQL ni configuración de Ollama/PostgreSQL. La arquitectura futura no se atribuye como estructura ya existente.

**Decisión de estructura**: conservar el paquete `src/pqrs_local` y sus rutas como base; escoger el empaquetado/despliegue de FastAPI y Streamlit después de D-04. Separar explícitamente el almacenamiento de conocimiento aprobado de cualquier dato de caso, condicionado a D-03.

## Trazabilidad de requisitos

| Requisito | Enfoque de diseño | Evidencia/puerta |
|---|---|---|
| FR-001–FR-002 | FastAPI y Streamlit en Cloud Run; readiness diferenciada y artefacto mínimo. | Streamlit, Dockerfile y health de ambos faltan; D-04/07 bloquean implementación. |
| FR-003–FR-005 | Selector de perfil explícito; proveedor/configuración separados de reglas de negocio. | Local Ollama no existe y fase 001/actual usan diseño distinto; privacidad Vertex y equivalencia sujetos a D-01/02/06. |
| FR-004, FR-007 | PostgreSQL + pgvector local/Cloud SQL; conocimiento aprobado separado de caso/PII. | Persistencia contradictoria con fase 001; D-03 requiere aprobación de datos y retención. |
| FR-006 | Referencias a Secret Manager con identidad mínima; nunca valores en archivos, imagen o logs. | Adaptador actual no lee secretos; D-08 define mecanismo/identidad tras aprobación. |
| FR-008 | Conservar el bloqueo con `aprobado_por` asociado al digest final inmediatamente antes de cualquier envío. | El validador existe; no hay ruta de envío; no se agrega una. |
| FR-009–FR-010 | Operaciones repetibles con apagado no destructivo y encendido con readiness. | No hay scripts; D-09 bloquea selección de recursos/semántica. |
| FR-011–FR-012 | Estados seguros, pruebas de fallos, privacidad y equivalencia con datos sintéticos. | Las pruebas locales existentes no cubren GCP ni los componentes ausentes; ejecución cloud requiere autorización futura. |

## Complejidad

No se solicita excepción a la Constitución. La separación propuesta entre API/UI, perfiles, datos de conocimiento y casos responde a límites de privacidad y despliegue, pero la topología y persistencia no se aprueban por este documento. No se justifica añadir recursos administrados no requeridos ni fijar costos, escalado o región sin información aprobada.

## Re-evaluación constitucional después del diseño — puerta de salida

| Principio | Resultado | Comprobación de diseño |
|---|---|---|
| I. Trazabilidad | **Condicional / bloquea implementación** | El plan enlaza FR-001–FR-012, pero la spec sigue `Draft` y D-01–D-10 no tienen aprobación registrada. |
| II. Decisión humana | **Pasa en diseño** | No se agrega automatización de decisiones ni ruta de envío; la integración futura debe conservar revisión humana. |
| III. Fallo seguro | **Condicional** | Se define abstención/health, pero debe probarse con los componentes y topología aprobados. |
| IV. `aprobado_por` exacto | **Pasa solo sin liberación** | El helper de validación no constituye un canal de envío; no se permitirá liberar hasta integrar y probar validación inmediata del digest. |
| V. Fuentes verificables | **Pasa como invariante** | Solo conocimiento aprobado y citas verificables; `sin fundamento` y bloqueo si no hay fuente. El RAG actual aún no implementa recuperación real. |
| VI. Privacidad | **Condicional / bloquea Vertex y persistencia** | Supuesto conservador excluye texto/PII de PQRS de Vertex/RAG/logs. Cloud SQL para datos de casos y cualquier transferencia requieren decisión previa; no son autorizaciones implícitas. |

**Resultado**: el diseño queda listo para revisión, no para implementación. Las puertas D-01–D-10, la aprobación de spec y la verificación de políticas de datos son prerequisitos. Las tareas registran estas dependencias explícitamente; ninguna casilla marcada ni checklist de calidad equivale a aprobación de la persona responsable.
