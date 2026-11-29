# Investigación y decisiones: Integración temporal del producto aceptado en GCP

**Fecha**: 2026-11-29
**Feature**: `specs/002-despliegue-gcp/`
**Base de decisión**: Constitución v2.0.0, spec 002 vigente y artefactos actualizados de fase 1. No se ejecutaron comandos GCP, no se consultaron cuentas/proyectos, no se leyeron secretos ni se accedió a servicios cloud.

## Decisiones establecidas por la spec y los artefactos de fase 1

### R1. Fase 1 es el producto completo y la única base de aceptación

- **Decisión**: FastAPI y Streamlit existen, se integran por HTTP y deben pasar localmente junto con la lógica de negocio antes de comenzar la fase 2. La ejecución local usa Ollama y PostgreSQL + pgvector en Docker Compose.
- **Racional**: Constitución III y IV requieren construir y evaluar primero el producto local. La fase 2 no puede ser el primer lugar donde aparezcan la UI, backend o reglas.
- **Alternativas consideradas**: crear UI o lógica por primera vez durante el despliegue GCP (fuera de alcance); sustituir la aceptación local por un smoke test cloud (prohibido).
- **Estado en checkout**: los documentos de fase 1 definen ese alcance, pero el árbol presente aún no contiene Streamlit ni Compose ni aporta evidencia de aceptación completa. La condición local es un bloqueo pendiente, no una aprobación implícita.

### R2. Perfil cloud y comportamiento de negocio

- **Decisión**: el perfil GCP usa Vertex AI Gemini, `text-multilingual-embedding-002`, Cloud SQL PostgreSQL + pgvector, Secret Manager y Cloud Run para desplegar FastAPI y Streamlit ya existentes.
- **Racional**: estos proveedores y destinos están fijados en la spec 002. Solo se sustituyen configuración y adaptadores; las rutas, esquemas, clasificación, fundamento, revisión y aprobación permanecen iguales.
- **Alternativas consideradas**: cambiar la lógica de negocio en GCP o mantener una segunda implementación (rechazadas); dejar la UI local sin desplegar (no satisface la spec).

### R3. La aceptación local precede a cualquier despliegue

- **Decisión**: bloquear todo despliegue hasta verificar evidencia asociada a la misma versión candidata: ≥40 PQRS sintéticas etiquetadas, ≥85 % de precisión global, citas válidas/trazables, cero borradores sin fundamento o no respaldados liberados, y pruebas aprobadas de privacidad y aprobación humana exacta.
- **Racional**: es el gate explícito de la spec y Constitución IV. Las pruebas cloud validan equivalencia, no reemplazan la aceptación local.
- **Alternativas consideradas**: desplegar para completar UI/negocio o usar resultados GCP para suplir evidencia local (rechazadas).

### R4. Datos permitidos y curaduría

- **Decisión**: el RAG solo contiene fuentes actuales, aprobadas y verificables. En GCP Cloud SQL solo se permite conocimiento aprobado y datos sintéticos efímeros de prueba; no se persisten casos personales de PQRS. PII, texto de casos, resúmenes y borradores no se copian a logs, artefactos o evidencia.
- **Racional**: alinea Constitución II y VI y la asunción explícita de la spec. Las políticas locales de persistencia de casos de fase 1 no autorizan trasladar datos personales a Cloud SQL.
- **Alternativas consideradas**: persistir en Cloud SQL casos reales o usar texto de PQRS para consultas RAG (no aprobado y fuera de alcance).

### R5. Eliminación completa después de cada uso

- **Decisión**: el ciclo es autorizar, desplegar, verificar, destruir y verificar destrucción. Todo recurso creado por fase 2 se elimina después de cada prueba/demo, incluidos los no facturables; ante terminación anticipada se aplica el mismo estado final. La redeploy puede recrear recursos.
- **Racional**: Constitución VII establece `delete_all`; apagar servicios dejando recursos, datos o secretos no satisface costo cero en reposo.
- **Alternativas consideradas**: apagar/encender, conservar Cloud SQL/Secret Manager/artefactos o dejar recursos para una demo posterior (rechazadas).

### R6. Allowlist exacta, autorización y evidencia

- **Decisión**: una ejecución real requiere autorización separada y vigente, proyecto exacto, lista exhaustiva de identificadores exactos y confirmación inequívoca. `destroy` falla cerrado ante discrepancia, ambigüedad o recurso no permitido; no cambia el proyecto ni recursos ajenos. Solo queda evidencia sintética local.
- **Racional**: la destrucción debe proteger recursos no relacionados y ser auditable sin retener datos personales o secretos.
- **Alternativas consideradas**: seleccionar proyecto por defecto, borrar por etiquetas ambiguas o conservar recursos sin comprobar alcance (rechazadas).

## Decisiones de implementación que siguen abiertas

Son elecciones de implementación/operación, no alternativas a los requisitos resueltos:

1. **Topología de Cloud Run**: uno o dos servicios; URL/ruta UI→API; autenticación, autorización, exposición de red y salud/readiness de ambos. Debe preservar el consumo HTTP de FastAPI por Streamlit.
2. **Empaquetado**: imagen/build, proceso de inicio y compatibilidad exacta de Python y dependencias para los artefactos locales aprobados.
3. **Proyecto y región**: valores permitidos, cuotas, tamaños y parámetros de ejecución, a resolver solo mediante autorización posterior. No hay proyecto ni región elegidos en estos artefactos.
4. **Identidad y Secret Manager**: identidad runtime, IAM mínimo, nombres/referencias de secretos, forma de lectura y rotación. No registrar ni incluir valores secretos en ningún artefacto.
5. **Cloud SQL / pgvector**: versiones soportadas, esquema del corpus aprobado, preparación del índice y mecanismo para eliminar todos los datos sintéticos y recursos asociados tras uso.
6. **Índice de embeddings**: `text-multilingual-embedding-002` es el modelo GCP fijado; quedan por determinar dimensión concreta, manifiesto del índice, disponibilidad en fecha/región autorizada y política de reindexación desde el modelo local. No mezclar vectores de modelos distintos.
7. **Equivalencia**: tolerancias de comparación para texto generativo no determinista; deben mantener idénticos contratos y controles observables, citas verificables, abstención y decisiones de negocio.
8. **Inventario y confirmación de destrucción**: formato para enumerar recursos transitivos, representar dependencias, confirmar proyecto/allowlist y verificar cero remanentes sin tocar recursos compartidos o ajenos. Si el alcance no puede determinarse inequívocamente, no se despliega.
9. **SLO opcionales**: latencia/concurrencia no especificadas; aprobarlas antes de dimensionar si resultan necesarias.

Estas preguntas no suspenden ni rebajan la puerta local, la selección de proveedores, la paridad de contratos, la privacidad o la destrucción total. Las elecciones abiertas deben resolverse antes de implementación u operación, nunca por inferencia durante un despliegue.

## Observación de coherencia del backlog

El backlog `specs/002-despliegue-gcp/tasks.md` se alinea con la spec y Constitución VII: el ciclo requerido es autorización, despliegue, verificación, destrucción total y verificación de destrucción. Las tareas permanecen pendientes y no constituyen evidencia de implementación, aceptación local ni autorización para operar GCP.
