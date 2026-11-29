# Feature Specification: Despliegue en Google Cloud con perfil GCP

**Feature Branch**: `002-despliegue-gcp`

**Created**: 2026-11-29

**Status**: Draft

**Input**: User description: "Preparar la aplicación local existente (FastAPI y Streamlit) para desplegarla en Google Cloud: Dockerfile optimizado para Cloud Run; adaptadores para cambiar Ollama local por Vertex AI (Gemini y text-multilingual-embedding-002) usando RAG_PERFIL=gcp; cambiar la base local de Docker Compose a Cloud SQL PostgreSQL con pgvector; credenciales en Secret Manager; scripts idempotentes para desplegar, apagar y encender. No cambiar la lógica de negocio. No almacenar datos personales y conservar la aprobación obligatoria mediante aprobado_por también en la nube."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Desplegar la aplicación en Google Cloud (Priority: P1)

Una persona responsable de operaciones despliega la aplicación existente en Google Cloud y permite que el personal autorizado use la interfaz y las capacidades de FastAPI sin cambiar el flujo funcional local.

**Why this priority**: El despliegue es el objetivo principal de esta fase y habilita el acceso a la aplicación fuera del entorno local.

**Independent Test**: Desde un entorno de despliegue limpio, publicar la aplicación, comprobar su estado de salud y completar un flujo representativo de clasificación y consulta desde la interfaz.

**Acceptance Scenarios**:

1. **Given** que se cuenta con la configuración de GCP requerida, **When** la persona responsable ejecuta el despliegue, **Then** la interfaz Streamlit y las funciones de FastAPI quedan accesibles y saludables en Cloud Run.
2. **Given** una imagen construida para el despliegue, **When** se inspecciona el artefacto publicado, **Then** no contiene secretos, credenciales, cachés ni dependencias exclusivas de desarrollo que no sean necesarias para ejecutar la aplicación.
3. **Given** que un componente de la aplicación no inicia o no está saludable, **When** se valida el despliegue, **Then** el estado informa el fallo y no se presenta la publicación como lista para uso.

### User Story 2 - Seleccionar el perfil GCP sin cambiar la lógica de negocio (Priority: P1)

Una persona operadora usa el perfil local o el perfil GCP y obtiene el mismo comportamiento de clasificación, recuperación, borradores y controles humanos; en GCP, las capacidades de IA usan Vertex AI en lugar de Ollama.

**Why this priority**: La nube debe cambiar los proveedores y la configuración, no las reglas de negocio ni las garantías aprobadas en la fase local.

**Independent Test**: Ejecutar los mismos casos sintéticos con los perfiles local y GCP y comparar resultados funcionales, estados de revisión, citas y controles de aprobación; verificar que el perfil GCP selecciona Gemini y `text-multilingual-embedding-002`.

**Acceptance Scenarios**:

1. **Given** `RAG_PERFIL=gcp` y servicios de GCP configurados, **When** se solicita una clasificación o borrador, **Then** el perfil usa Vertex AI con Gemini y el modelo de embeddings `text-multilingual-embedding-002`.
2. **Given** que `RAG_PERFIL` selecciona el perfil local, **When** la aplicación procesa una solicitud, **Then** conserva Ollama y la configuración de base de datos local sin requerir recursos de GCP.
3. **Given** las mismas entradas sintéticas en los perfiles local y GCP, **When** se comparan las salidas relevantes para el negocio, **Then** se mantienen las reglas funcionales, incluida la revisión manual, el tratamiento de `sin fundamento` y el bloqueo de envíos sin aprobación.
4. **Given** que la configuración del perfil falta, no es válida o apunta a un servicio no disponible, **When** inicia la aplicación o se procesa una operación, **Then** el sistema informa el problema de forma segura y no elude las validaciones ni libera una respuesta.

### User Story 3 - Operar la infraestructura de forma segura y repetible (Priority: P1)

Una persona responsable puede desplegar, apagar y encender el entorno con operaciones repetibles, gestionar credenciales mediante Secret Manager y evitar la pérdida de datos o la exposición de información personal.

**Why this priority**: La operación segura y predecible reduce errores manuales, costos de recursos inactivos y riesgo de exposición de credenciales o datos.

**Independent Test**: Ejecutar cada operación dos veces y verificar que el estado de los servicios sigue siendo correcto, que apagar y encender no elimina recursos con estado ni datos, y que no aparecen secretos o datos personales de PQRS en artefactos, RAG o registros.

**Acceptance Scenarios**:

1. **Given** que la infraestructura no existe o requiere actualización, **When** se ejecuta el despliegue más de una vez, **Then** se alcanza el estado esperado sin crear recursos duplicados ni destruir datos persistentes.
2. **Given** que el entorno está desplegado, **When** se ejecuta la operación de apagado, **Then** se detienen los recursos de ejecución definidos para reducir costos y se conservan los datos persistentes, secretos y configuración necesarios para reiniciar.
3. **Given** que el entorno está apagado, **When** se ejecuta la operación de encendido, **Then** los servicios necesarios vuelven a estar disponibles y pasan sus comprobaciones de salud sin reconstruir datos ni duplicar recursos.
4. **Given** credenciales requeridas para conectarse a servicios, **When** la aplicación opera en GCP, **Then** obtiene los secretos desde Secret Manager mediante la identidad autorizada y no los expone en archivos, imágenes, salida de consola ni registros.
5. **Given** una respuesta que no tiene aprobación válida, **When** se intenta liberarla desde el perfil GCP, **Then** el envío se bloquea; solo se permite con `aprobado_por` válido asociado al contenido final exacto.

### Edge Cases

- `RAG_PERFIL` está ausente, tiene un valor desconocido o no coincide con los proveedores configurados: el arranque o la operación falla de forma observable y segura, sin cambiar de proveedor silenciosamente.
- Vertex AI, Cloud SQL, Secret Manager o la red no están disponibles: la aplicación informa indisponibilidad, no registra texto de PQRS y no libera contenido sin el control humano requerido.
- La cuenta de servicio no tiene permisos suficientes o un secreto no existe: se impide la operación afectada y no se imprime el valor del secreto.
- El contenedor final no inicia en el entorno de ejecución de Cloud Run, no expone correctamente la aplicación o uno de los componentes no responde: la comprobación de salud falla.
- Una nueva ejecución de despliegue, apagado o encendido encuentra recursos parcialmente creados o ya detenidos: la operación converge al estado deseado sin duplicar ni borrar datos persistentes.
- Se solicita el apagado mientras hay una operación activa: el servicio evita presentar una respuesta parcial como completada y mantiene los datos persistentes.
- El usuario intenta enviar una respuesta sin `aprobado_por`, con aprobador inválido o cuya aprobación corresponde a otro texto: el envío queda bloqueado igual que en el perfil local.
- Los datos sintéticos de validación contienen identificadores personales de prueba: no aparecen en registros de texto, índice RAG, imágenes ni recursos de almacenamiento de la aplicación.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: La aplicación MUST poder desplegar en Cloud Run la interfaz Streamlit y las capacidades FastAPI que ya ofrece, con comprobaciones observables de disponibilidad para ambos componentes.
- **FR-002**: El artefacto de ejecución MUST incluir solo lo necesario para ejecutar la aplicación, MUST iniciar correctamente en Cloud Run y MUST excluir secretos, credenciales, datos de prueba y dependencias exclusivas de desarrollo que no sean necesarias en producción.
- **FR-003**: La aplicación MUST seleccionar el perfil de proveedores mediante `RAG_PERFIL`; con valor `gcp` MUST usar los adaptadores de Vertex AI para Gemini y `text-multilingual-embedding-002`, y con perfil local MUST conservar Ollama.
- **FR-004**: El perfil GCP MUST conectarse a Cloud SQL con PostgreSQL y pgvector; el perfil local MUST conservar la base de datos local de Docker Compose. La selección de perfil MUST evitar requerir recursos de GCP para ejecutar el perfil local.
- **FR-005**: El cambio de perfil MUST limitarse a configuración y proveedores externos; MUST NOT alterar reglas, formatos de salida, umbrales, estados de revisión, reglas de fundamento, decisiones humanas ni otros resultados de negocio definidos para la aplicación.
- **FR-006**: Las credenciales y secretos necesarios para servicios de GCP MUST gestionarse en Secret Manager y estar disponibles solo para identidades autorizadas. Ningún secreto MUST quedar escrito en el repositorio, archivos de configuración de ejemplo, imagen, salida de comandos o registros.
- **FR-007**: El perfil GCP MUST impedir que el texto de PQRS y los datos personales de clientes se almacenen en registros de texto, índice RAG, imágenes de contenedor o almacenamiento auxiliar. Los registros MUST limitarse a metadatos operativos mínimos. Cualquier dato de caso cuya persistencia sea necesaria MUST permanecer separado del índice RAG y de los registros, bajo acceso controlado, de acuerdo con la Constitución y los requisitos de privacidad aprobados.
- **FR-008**: Las operaciones de envío de respuestas MUST exigir `aprobado_por` válido y asociado al texto final exacto también en el perfil GCP; ningún adaptador, reintento, configuración ni ruta de operación MUST eludir este control.
- **FR-009**: El proyecto MUST proporcionar operaciones repetibles para desplegar, apagar y encender los servicios GCP requeridos. Cada operación MUST ser idempotente: repetirla MUST converger al mismo estado sin duplicar recursos ni destruir datos persistentes, secretos o configuración necesarios.
- **FR-010**: La operación de apagado MUST detener los recursos de ejecución definidos para la aplicación sin eliminar Cloud SQL ni otros recursos con estado; la operación de encendido MUST restaurar los servicios requeridos y comprobar su disponibilidad.
- **FR-011**: Ante configuración incompleta, proveedor o base de datos no disponibles, fallo de autenticación o resultado no saludable, la aplicación MUST informar un estado observable, evitar exponer secretos o datos personales y fallar de forma segura sin alterar las reglas de negocio.
- **FR-012**: La verificación del perfil GCP MUST usar datos sintéticos o anonimizados irreversiblemente y MUST comprobar tanto la equivalencia del comportamiento funcional con el perfil local como la privacidad y la aprobación humana.

### Constitution Compliance *(mandatory)*

- **CC-001 — La persona decide y aprueba**: El perfil GCP conserva la revisión humana y bloquea cualquier envío si falta `aprobado_por`, no identifica válidamente a la persona aprobadora o no está asociado al texto final exacto. Se verifica con intentos positivos y negativos de liberación en ambos perfiles.
- **CC-002 — Fuentes verificables**: La selección de Vertex AI no cambia la exigencia de citas trazables a fuentes aprobadas para un borrador con fundamento; si no hay fuente verificable, permanece el estado `sin fundamento` y el envío queda bloqueado para revisión.
- **CC-003 — Privacidad**: El texto de PQRS y los datos personales de clientes no se escriben en registros de texto, no se incorporan al índice RAG y no se incluyen en imágenes ni datos de prueba persistentes. Los datos operativos de caso que deban persistir se mantienen separados y con acceso controlado, conforme a la Constitución. Se verifica usando valores sintéticos y comprobando los destinos de almacenamiento y registros.
- **CC-004 — Fallo seguro**: La indisponibilidad de Vertex AI, Cloud SQL, Secret Manager o red, así como errores de configuración, no libera respuestas ni provoca elusión de revisión, fundamento o aprobación; el estado del fallo es observable sin contenido personal.
- **CC-005 — Sin cambios de lógica de negocio**: Las pruebas comparativas confirman que el perfil GCP cambia los proveedores y configuración, pero mantiene las reglas de clasificación, fundamentación, revisión y aprobación del perfil local.

### Key Entities *(include if feature involves data)*

- **Perfil de ejecución**: Configuración que determina el proveedor de IA y la base de datos local o GCP sin redefinir el comportamiento funcional.
- **Despliegue**: Estado de los servicios de interfaz, API y dependencias de ejecución, junto con sus comprobaciones de disponibilidad.
- **Secreto de servicio**: Credencial administrada para autorizar el acceso a dependencias de GCP; no se expone en artefactos ni registros.
- **Registro de caso**: Datos operativos necesarios para gestionar una PQRS, separados de RAG y registros de texto y protegidos por acceso controlado según la política aprobada.
- **Aprobación de respuesta**: Identidad de la persona aprobadora en `aprobado_por` y vínculo con el texto final exacto que puede liberarse.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Una persona responsable puede desplegar desde una configuración limpia y completar una comprobación de salud para la interfaz y la API en una ejecución documentada.
- **SC-002**: El 100% de los casos sintéticos de aceptación de la fase local usados para comparación conserva los resultados funcionales y estados de control requeridos en el perfil GCP.
- **SC-003**: El 100% de los envíos sin `aprobado_por` válido asociado al texto final se bloquea en pruebas de ambos perfiles.
- **SC-004**: Cero secretos aparecen en el repositorio, imagen de ejecución, salida de comandos o registros durante las pruebas de despliegue y operación.
- **SC-005**: Cero textos de PQRS o datos personales sintéticos aparecen en registros de texto o índice RAG durante las pruebas del perfil GCP.
- **SC-006**: En el 100% de las pruebas, repetir las operaciones de desplegar, apagar y encender produce el estado esperado sin crear recursos duplicados ni eliminar datos persistentes.
- **SC-007**: El 100% de los escenarios de indisponibilidad de dependencias o configuración incompleta evaluados presenta un estado observable y mantiene bloqueada cualquier liberación no aprobada.

## Assumptions

- Esta fase prepara el perfil GCP y la operación del despliegue; la lógica de negocio, los contratos funcionales y el perfil local ya definidos no se rediseñan.
- `RAG_PERFIL=gcp` es el selector acordado para activar los proveedores Vertex AI y Cloud SQL; la configuración específica de región, proyecto, dimensionamiento, escalado e identidades se resolverá durante la planificación.
- Cloud Run puede exponer la interfaz y la API mediante uno o más servicios, según la solución de enrutamiento que se acuerde en el plan, siempre que ambas capacidades queden accesibles y saludables.
- La operación de apagado es una pausa reversible de los servicios de ejecución para controlar costos; no elimina datos, base de datos ni secretos.
- Los secretos se aprovisionan por un canal administrativo seguro y se consumen mediante identidades de servicio; no se incorporan al Dockerfile, a la imagen ni a archivos versionados.
- El alcance de privacidad sigue la Constitución del proyecto: no se registran ni indexan datos personales de PQRS; cualquier dato de caso imprescindible para la operación permanece en un registro separado y con acceso controlado. Los datos de pruebas son sintéticos o anonimizados irreversiblemente.
- Las comprobaciones de aceptación de IA y equivalencia usan datos sintéticos, sin invocar información real de clientes.
- La aplicación debe conservar el control `aprobado_por` para toda liberación al cliente en cualquier perfil.
