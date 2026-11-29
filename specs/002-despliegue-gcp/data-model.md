# Modelo de datos: Despliegue en Google Cloud con perfil GCP

Este es un **modelo conceptual para revisión**, no un esquema SQL, migración ni persistencia implementada. El repositorio actual procesa las solicitudes en memoria, no tiene PostgreSQL/pgvector ni interfaz Streamlit, y no define retención de casos. No se autoriza guardar casos con datos personales hasta resolver la puerta D-03 de [plan.md](plan.md).

## Entidades

### PerfilEjecucion

Configuración no secreta que selecciona proveedores y dependencias por entorno.

| Campo | Tipo/forma conceptual | Reglas |
|---|---|---|
| `perfil` | enum | `local` o `gcp`; selector previsto `RAG_PERFIL`. Valor ausente/desconocido debe fallar sin fallback silencioso. |
| `proveedor_generativo` | identificador | Objetivo: Ollama local / Gemini vía Vertex en GCP; bloqueado hasta D-01/D-02. |
| `proveedor_embeddings` | identificador | Objetivo GCP: `text-multilingual-embedding-002`; compatibilidad, retiro y migración bloqueados por D-06. |
| `proveedor_persistencia` | identificador | PostgreSQL+pgvector local o Cloud SQL PostgreSQL+pgvector; su inicialización no implica autorización para almacenar casos. |
| `referencias_configuracion` | mapa no secreto | Proyecto/región/host o referencias de secreto según decisión aprobada; no contiene valores de credenciales. |

**Transición**: configuración validada → perfil activo; configuración inválida/servicio ausente → error observable y operación bloqueada. No se cambia automáticamente a otro proveedor.

### SolicitudPQRS (transitoria)

| Campo | Tipo/forma | Reglas |
|---|---|---|
| `texto_pqrs` | string | Dato no confiable; permanece en memoria conforme al diseño actual. No se escribe a logs/RAG y no se envía a Vertex bajo el supuesto seguro provisional. |
| `correlation_id` | UUID opaco opcional | Solo diagnóstico mínimo; no derivado del texto ni identidad de cliente. |

**Ciclo de vida**: validación → clasificación/revisión → borrador consultivo → respuesta al operador → liberación de referencias de memoria. Una entidad persistente de caso no se define hasta aprobar propósito y controles.

### RegistroCaso (propuesto, condicionado)

No representa una tabla aprobada ni existente. Si la persona responsable determina que la persistencia es necesaria, debe especificar antes de implementarla:

- campos estrictamente necesarios y propósito de tratamiento;
- si contiene datos identificables o sensibles y cómo se separan de RAG/logs;
- identidad/roles de acceso, auditoría, retención y borrado verificable;
- cifrado, backups, restauración y límites de transferencia entre local y Cloud SQL.

Hasta resolver D-03, el estado seguro es **no persistir texto, datos personales, resumen ni borrador**. La arquitectura no debe asumir que Cloud SQL es almacenamiento de casos solo porque sea el motor requerido.

### FuenteAprobada

Conocimiento permitido para fundamentar borradores.

| Campo | Tipo/forma conceptual | Reglas |
|---|---|---|
| `source_id` | identificador estable | Referencia opaca a documento autorizado. |
| `tipo_fuente` | enum | Contrato, tarifa, procedimiento o norma/regulación aplicable. |
| `version` | identificador/fecha | Obligatorio para distinguir contenido vigente. |
| `ubicacion` | string | Página, cláusula, tarifa o artículo que pueda verificar una persona. |
| `aprobada` | boolean | Solo contenido aprobado y vigente puede formar el corpus RAG. |
| `contenido` | texto | Solo documento permitido; no PQRS, datos personales ni borradores de casos. |

### FragmentoRAG y VectorFuente

| Campo | Tipo/forma conceptual | Reglas |
|---|---|---|
| `chunk_id` | identificador | Único dentro del manifiesto/índice versionado. |
| `source_id`, `version`, `ubicacion` | referencias | Deben apuntar a `FuenteAprobada` vigente y aprobada. |
| `texto_fragmento` | texto | Derivado únicamente de la fuente aprobada. |
| `modelo_embedding` | string | Se registra para cada índice; objetivo solicitado `text-multilingual-embedding-002`, sujeto a D-06. |
| `dimension_embedding` | entero | Debe coincidir con la dimensión del modelo/índice; el modelo solicitado ofrece hasta 768 dimensiones según documentación consultada. No mezclar modelos aunque compartan dimensión. |
| `embedding` | vector | Un único modelo/dimensión por versión de índice; reconstruir y validar al cambiar el modelo. |

La ubicación física (PostgreSQL/pgvector frente a otros artefactos de conocimiento) queda condicionada a D-03. Ningún texto del caso se indexa.

### BorradorRespuesta

| Campo | Tipo/forma conceptual | Reglas |
|---|---|---|
| `texto_borrador` | string/null | Consultivo; no se libera automáticamente. No entra a logs ni al índice. |
| `estado` | enum | Mantener el contrato de fase 001: `fundamentado`, `sin fundamento`, `revision_requerida`, `no_disponible`. |
| `citas` | lista de referencias | Cada cita debe resolver a fuente aprobada, versión y ubicación verificable. |
| `revision_requerida` | boolean | Obligatorio si falta fundamento, hay baja confianza, error o datos insuficientes. |
| `bloqueado_para_liberacion` | boolean | Debe ser `true` para esta API; no hay ruta de envío implementada. |

### AprobacionHumana (invariante conceptual)

No se define tabla ni endpoint nuevo. Cualquier liberación futura debe mantener:

| Campo | Tipo/forma conceptual | Reglas |
|---|---|---|
| `aprobado_por` | identidad no vacía | Identifica a la persona aprobadora; debe validarse antes de liberar. |
| `digest_texto_final` | SHA-256 u otro formato aprobado | Corresponde al texto final exacto, no a una versión anterior. |
| `fecha_aprobacion` | instante | Evidencia asociada a la revisión humana, si se autoriza persistirla. |

El helper existente comprueba identidad no vacía y digest SHA-256, pero no registra ni envía una respuesta. Si se autoriza persistir aprobaciones, definir acceso/retención/auditoría junto con D-03.

### Secreto y ReferenciaSecreto

| Campo | Tipo/forma conceptual | Reglas |
|---|---|---|
| `secret_id` | referencia no secreta | Identificador de Secret Manager; nunca incluye el valor del secreto. |
| `identidad_autorizada` | principal/rol | Solo la identidad aprobada puede acceder al secreto requerido. |
| `valor_secreto` | bytes/texto sensible | No se representa como dato de aplicación persistente; no se registra, muestra, versiona ni incluye en imágenes. |

No se han identificado nombres ni valores de secretos de producción. Su inventario y mecanismo de consumo dependen de D-08.

### EstadoDespliegue

Entidad operacional abstracta para comprobaciones de interfaz, API y dependencias.

| Campo | Tipo/forma conceptual | Reglas |
|---|---|---|
| `componente` | enum/string corto | API, UI, persistencia, proveedor; sin contenido de casos. |
| `estado` | enum | `ready`, `unavailable`, `not_configured` u otro estado de contrato aprobado. |
| `codigo_error` | código breve | Sin texto de PQRS, secretos, prompt ni respuesta. |
| `duracion_ms` | entero opcional | Solo métrica operacional mínima. |

La respuesta actual `/salud` es estática; la semántica de liveness/readiness y qué dependencias bloquean tráfico se debe aprobar al decidir D-04.

## Relaciones y estados

```text
PerfilEjecucion validado
  ├─> proveedores permitidos para perfil (decisión D-01/D-02)
  ├─> FuenteAprobada -> FragmentoRAG + VectorFuente (sin datos de caso)
  └─> SolicitudPQRS transitoria -> Clasificación -> BorradorRespuesta
                                      └─> AprobacionHumana antes de cualquier
                                          liberación futura (no implementada)
```

Estados de solicitud:

```text
configuración válida → procesar → resultado/revisión humana
configuración inválida o dependencia indisponible → fallo observable y seguro
sin fuente verificable → "sin fundamento" + revisión + bloqueado
```

No existe transición a `enviado` en la API actual. La persistencia de solicitudes no forma parte del modelo aprobado.

## Invariantes de privacidad y operación

1. Solo fuentes aprobadas y sin datos personales se admiten en el corpus RAG.
2. No escribir texto/PII de PQRS, resúmenes, prompts o borradores en logs, imágenes ni vectores.
3. No enviar payloads de caso a Vertex sin resolución explícita que sea compatible con la Constitución; el supuesto actual es no enviar.
4. Secretos se representan por referencias y se obtienen mediante identidad autorizada; ningún valor en `.env.example`, repositorio, argumentos, imagen o salida de consola.
5. Aprobación y digest deben corresponder al texto exacto inmediatamente antes de cualquier liberación.
6. Apagar servicios de ejecución no borra Cloud SQL, secretos ni otros recursos persistentes.
7. Entidades `RegistroCaso`, `AprobacionHumana` persistida y tablas físicas de pgvector permanecen conceptuales hasta aprobación de alcance, acceso y retención.
