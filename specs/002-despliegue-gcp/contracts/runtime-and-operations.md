# Contrato de ejecución y operaciones — Fase 2 GCP

**Estado**: contrato de diseño sujeto a decisiones de empaquetado/topología; sin autorización de ejecución.
**Autoridad**: Constitución v2.0.0 y [`../spec.md`](../spec.md).
**Alcance**: perfiles, límites HTTP, condiciones de operación y destrucción. No implementa ni reemplaza la lógica o contratos de negocio de fase 1.

## 1. Entrada y contrato de negocio

- Solo se acepta como entrada el paquete de fase 1 que ya contiene FastAPI y Streamlit y que ambos hayan pasado las pruebas locales y la puerta de aceptación.
- Streamlit consume FastAPI por HTTP. La UI no duplica reglas ni llama directamente a Ollama, PostgreSQL, pgvector u otros proveedores.
- El baseline HTTP es [`../../001-clasificar-y-redactar-local/contracts/openapi.yaml`](../../001-clasificar-y-redactar-local/contracts/openapi.yaml), o su versión actualizada si fase 1 la revisa y acepta antes de integración.
- El perfil GCP conserva las rutas, esquemas, decisiones y comportamiento de negocio. No crea por primera vez FastAPI, Streamlit, reglas, controles o contrato.
- Las citas, abstención exacta `sin fundamento`, revisión humana y aprobación (`aprobado_por` ligado al texto final exacto) mantienen las mismas exigencias en ambos perfiles. No se añade ni autoriza una vía para omitirlas.
- Un fallo de fuente, configuración o proveedor se informa de forma segura: no libera contenido no respaldado ni muestra contenido de caso o secreto.

## 2. Selección de perfil

El selector acordado es `RAG_PERFIL`. La implementación debe rechazar un perfil ausente, desconocido o incompleto; no hacer fallback silencioso ni alterar contratos o comportamiento.

| Perfil | Aplicación | Generación | Embeddings | Persistencia/conocimiento | Secretos |
|---|---|---|---|---|---|
| `local` | FastAPI + Streamlit locales | Ollama | Ollama, versión local aprobada | PostgreSQL + pgvector en Docker Compose | Configuración local protegida |
| `gcp` | Los mismos FastAPI + Streamlit aceptados, en Cloud Run | Gemini en Vertex AI | `text-multilingual-embedding-002` | Cloud SQL PostgreSQL + pgvector | Secret Manager e identidad autorizada |

La selección del perfil no cambia lógica de negocio, taxonomías, umbrales, estructura de respuesta, política de fundamento, decisiones humanas ni requisitos de aprobación. Ninguna divergencia que amplíe acciones o libere contenido bloqueado es aceptable.

## 3. Datos, privacidad y secretos

- Solo fuentes actuales, aprobadas y verificables pueden entrar al RAG.
- La validación en GCP utiliza exclusivamente material sintético. No se transfieren ni persisten casos reales, PII, texto de PQRS, resúmenes o borradores de casos.
- Cloud SQL se limita a fuentes aprobadas para RAG y datos sintéticos efímeros; la base, backups, índices y datos de prueba creados para la fase se eliminan al terminar cada uso.
- No escribir texto personal de PQRS en RAG, logs de texto de aplicación/modelo/integración/diagnóstico, artefactos ni evidencia.
- Secretos y credenciales no aparecen en Git, archivos de ejemplo, imágenes, argumentos, salida de consola, logs, informes ni evidencia. El runtime obtiene solo las referencias necesarias mediante identidad autorizada.
- Cualquier persistencia de casos locales pertenece a las decisiones y controles de fase 1 y no amplía permiso de persistencia en GCP.

## 4. Gate previo y autorización

Antes de crear cualquier recurso, se deben cumplir ambos controles independientes:

1. **Aceptación local de la misma versión**: ≥40 PQRS sintéticas etiquetadas, precisión global ≥85 %, citas válidas/trazables, cero borradores sin fundamento o no respaldados liberados, pruebas aprobadas de privacidad y aprobación exacta, y aceptación local de FastAPI y Streamlit.
2. **Autorización real separada**: autorización explícita y vigente para el proyecto/operación, con alcance exacto de recursos. La spec, plan, test local o este contrato no constituyen esa autorización.

Si la evidencia local está ausente, es incompleta, fallida o no corresponde a la versión candidata, el despliegue queda bloqueado y no se crea recurso alguno. Resultados cloud no reemplazan el gate.

## 5. Ciclo de operaciones

El único ciclo admisible es:

```text
gate local aprobado
  -> autorización separada
  -> proyecto y allowlist exactos confirmados
  -> desplegar
  -> verificar comportamiento y paridad
  -> destruir todos los recursos de fase 2
  -> verificar destrucción completa
  -> conservar solo evidencia sintética local
```

Una ejecución fallida, interrumpida o cancelada tiene el mismo requisito final de destrucción. Una nueva demo puede volver a crear recursos desde cero.

### Desplegar y verificar

- Confirmar la versión local aceptada, la puerta y la autorización antes de aprovisionar.
- Confirmar el identificador de proyecto exacto y una allowlist exhaustiva de IDs exactos de todos los recursos que la operación creará. La lista debe cubrir dependencias transitivas y diferenciar con claridad recursos de fase 2 de los preexistentes/compartidos.
- Desplegar ambos artefactos locales aceptados. Cualquier recurso creado debe incorporarse al inventario autorizado antes de usarlo.
- Verificar contratos y comportamiento con los mismos casos sintéticos; comprobar fuentes aprobadas, aprobación humana, privacidad y ausencia de secretos.
- Cualquier discrepancia funcional, de alcance o privacidad detiene aceptación y activa destrucción.

### Destruir

`destroy` requiere simultáneamente:

1. Identificador de proyecto exacto, coincidente con la autorización.
2. Allowlist exhaustiva con identificadores canónicos exactos de los recursos creados por fase 2.
3. Confirmación clara e inequívoca que identifica el proyecto y el alcance exactos. El formato concreto de esa confirmación es una decisión de implementación abierta; no puede ser una aceptación genérica.

La operación debe fallar cerrada y no eliminar nada ante confirmación ausente/ambigua, discrepancia del proyecto, IDs no coincidentes, alcance incompleto, recursos ajenos o propiedad compartida no resuelta. Nunca se elimina el proyecto ni recursos preexistentes o fuera de la allowlist. Si se descubre un recurso creado omitido, se detiene; se actualiza el inventario y se obtiene nueva confirmación antes de proceder.

Tras confirmación válida, `destroy` elimina idempotentemente **todos y solo** los recursos incluidos que fueron creados para fase 2, facturables o no, al menos:

- servicios, revisiones y configuración de Cloud Run;
- instancias/bases de Cloud SQL, backups y componentes creados;
- secretos y todas sus versiones en Secret Manager;
- registros de artefactos, imágenes y almacenamiento/objetos creados;
- redes, reglas, conectores, balanceadores y recursos de conectividad creados;
- identidades, cuentas de servicio, bindings y permisos creados exclusivamente para la fase;
- cualquier dependencia auxiliar, temporal o facturable creada para el despliegue.

Recursos compartidos o existentes no se incorporan a la allowlist destructiva. Si no pueden separarse sin riesgo, no se permite el despliegue hasta resolverlo.

### Verificar destrucción

La finalización requiere evidencia de que todos los IDs permitidos están ausentes, que no queda ningún recurso creado para la fase (incluidos recursos facturables y dependencias), y que ningún recurso ajeno fue cambiado o eliminado. Una repetición de `destroy` sobre recursos ya ausentes debe converger al mismo resultado, no recrear recursos ni actuar fuera de la lista confirmada.

No existe operación contractual de apagado/encendido para conservar infraestructura. Scripts reversibles de stop/start no sustituyen la destrucción total. La posterior redeploy puede recrear todos los recursos desde cero.

## 6. Evidencia conservable

Solo se retiene localmente evidencia sintética: resultados agregados de aceptación/paridad/privacidad/aprobación, versión evaluada y resultado verificable de destrucción. No se conservan datos reales, texto de casos, secretos, credenciales, imágenes, artefactos ni recursos GCP. La evidencia de borrado no contiene valores secretos y debe permitir verificar que se alcanzó `delete_all`.

## 7. Decisiones de implementación pendientes

Antes de diseñar una operación ejecutable, resolver sin cambiar las restricciones anteriores:

- uno o dos servicios Cloud Run; endpoints/URLs, autenticación, exposición y health/readiness;
- imagen, comando de inicio, versión Python y matriz de dependencias compatible;
- proyecto/región/cuotas/tamaño exactos, sujetos a autorización separada;
- identidad runtime, mínimo privilegio, referencias y rotación de Secret Manager;
- versión y esquema Cloud SQL/pgvector para conocimiento aprobado y datos sintéticos;
- dimensión, versionado y reindexación para `text-multilingual-embedding-002`;
- métrica/tolerancias de equivalencia de texto generativo;
- mecanismo de inventario transitivo, formato de allowlist y confirmación de destrucción.

La resolución de estas cuestiones no puede habilitar datos personales en GCP, alterar contratos o aceptación, ni reducir el alcance de `delete_all`.
