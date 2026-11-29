# Contrato de ejecución y operaciones — Fase 2 GCP

**Estado**: Borrador para revisión. No constituye aprobación de decisiones D-01–D-10 ni autorización de despliegue.  
**Alcance**: límites de perfiles, configuración, salud y operaciones de infraestructura para la fase 2. No redefine el contrato de negocio HTTP.

## 1. Contrato HTTP de negocio

- El contrato de negocio de referencia continúa siendo [`specs/001-clasificar-y-redactar-local/contracts/openapi.yaml`](../../001-clasificar-y-redactar-local/contracts/openapi.yaml).
- La fase 2 no cambia reglas, rutas ni esquemas de negocio por cambiar proveedores o alojamiento.
- No se define ni autoriza una ruta `/enviar`. Toda liberación futura deberá validar `aprobado_por` e identidad autorizada inmediatamente antes del envío y asociar la aprobación al digest del texto final exacto.
- Las rutas de salud y los controles necesarios para diferenciar el estado de FastAPI, Streamlit y dependencias se concretarán después de aprobar la topología D-04. No se debe declarar saludable un servicio si una dependencia requerida está indisponible.
- Si una decisión aprobada exige ampliar o versionar el OpenAPI, se documentará el cambio y su compatibilidad en un contrato separado antes de implementarlo.

## 2. Contrato de selección de perfil

El nombre de configuración acordado por la solicitud es `RAG_PERFIL`. La implementación futura debe aceptar únicamente perfiles explícitos y no hacer fallback silencioso:

| Perfil | Proveedores objetivo | Base de datos objetivo | Estado |
|---|---|---|---|
| `local` | Ollama para generación y embeddings según configuración aprobada | PostgreSQL + pgvector local, administrado por Docker Compose | Objetivo solicitado; D-01/D-03/D-06 pendientes |
| `gcp` | Vertex AI: Gemini y `text-multilingual-embedding-002` | Cloud SQL PostgreSQL + pgvector | Objetivo solicitado; D-01–D-10 pendientes |

Un perfil ausente, desconocido o incompleto debe producir un error observable y seguro. No debe cambiar de proveedor, base de datos ni formato de salida por defecto.

La selección del perfil no puede alterar clasificación, umbrales, taxonomías, estados de revisión, fundamento, revisión humana ni controles de aprobación. La equivalencia se comprueba con casos sintéticos y tolerancias definidas por las especificaciones.

### Configuración y secretos

- Variables de entorno pueden contener identificadores y configuración no secreta; los valores requeridos, validación y defaults deben aprobarse y documentarse en el plan.
- Las credenciales runtime se obtendrán mediante la identidad autorizada y Secret Manager según D-08.
- No se guardan secretos en el repositorio, archivos de ejemplo, imagen, logs, salida de scripts ni evidencia.
- La ejecución local no debe requerir una cuenta, red o recurso de GCP salvo que una decisión aprobada establezca explícitamente una prueba de integración separada.

## 3. Límites de datos y seguridad

- Texto de PQRS con datos personales: no se incorpora al RAG ni a logs de texto.
- El RAG contiene solo fuentes aprobadas, vigentes y sin datos personales de casos.
- Cualquier persistencia de casos requiere resolver D-03: finalidad, campos mínimos, acceso, retención, borrado, backups/restauración y separación respecto del índice y los logs.
- Hasta que D-01/D-02 sean resueltas, el contenido de PQRS, datos personales, resúmenes y borradores no se envían a Vertex AI ni a otros proveedores externos.
- Los datos de pruebas y evidencia son sintéticos o anonimizados irreversiblemente.
- La aprobación válida identifica inequívocamente a una persona autorizada y permanece vinculada al contenido final exacto. D-10 debe definir cómo se verifica la autorización; este contrato no crea el flujo ni la ruta de envío.

## 4. Contrato de operaciones

El diseño futuro debe proporcionar tres operaciones idempotentes: desplegar, apagar y encender. Los nombres, interfaz de línea de comandos, recursos y valores concretos quedan pendientes de D-04/D-08/D-09.

### Desplegar

- Valida explícitamente el proyecto/entorno, configuración no secreta, autorizaciones y precondiciones antes de cambiar recursos.
- Repetir la operación converge al estado deseado sin duplicar recursos ni eliminar datos persistentes.
- Informa fallos sin imprimir secretos ni contenido de PQRS.
- No se ejecuta en GCP hasta que exista autorización separada para el proyecto, recursos y costos.

### Apagar

- Detiene únicamente los recursos de ejecución incluidos en el alcance aprobado.
- Conserva Cloud SQL, secretos, configuración, datos y demás recursos persistentes.
- Repetir la operación sobre recursos ya detenidos produce el mismo estado final.
- No equivale a borrar, destruir, purgar ni rotar recursos.

### Encender

- Restaura los recursos de ejecución necesarios sin reconstruir ni duplicar datos persistentes.
- Espera y valida la salud de los componentes requeridos.
- Repetir la operación sobre recursos ya activos produce el mismo estado final.
- Informa qué componente no está listo sin revelar información sensible.

## 5. Decisiones pendientes que condicionan este contrato

- **D-01/D-02**: proveedor y payload permitido; tratamiento del contenido de PQRS.
- **D-03**: alcance de datos persistidos, esquema, retención, acceso, borrado y backups.
- **D-04**: topología Cloud Run, URLs, autenticación, exposición y salud de FastAPI/Streamlit.
- **D-05**: compatibilidad del contrato HTTP y cualquier ampliación aprobada.
- **D-06**: modelo de embeddings, dimensiones, versionado y reindexación.
- **D-07**: versión mínima de Python, dependencias e imagen.
- **D-08**: identidad runtime, inventario de secretos, IAM mínimo y rotación.
- **D-09**: proyecto, región, presupuesto, cuotas, recursos y semántica exacta de apagado/encendido.
- **D-10**: autoridad, verificación y registro de `aprobado_por`.

Resolver estas decisiones en `plan.md` y mantener este contrato alineado antes de implementar. La existencia de este documento no aprueba las opciones enumeradas ni autoriza llamadas a servicios externos.
