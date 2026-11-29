# Modelo de datos y estados operativos: Fase 2 GCP

Este es un modelo conceptual de diseño; no es un esquema SQL, migración ni código implementado. Describe únicamente la integración del producto local aceptado. No autoriza almacenar datos personales ni crear recursos cloud.

## Entidades

### ProductoLocalAceptado

Unidad inmutable de entrada a fase 2: una versión de FastAPI y Streamlit ya existentes, probadas localmente y vinculadas a contratos y evidencia.

| Campo | Forma | Regla |
|---|---|---|
| `version_producto` | identificador/versionado | Identifica el mismo paquete y configuración candidata que se verificará en ambos perfiles. |
| `version_fastapi` | identificador | Artefacto local aceptado; contiene las reglas y controles del backend. |
| `version_streamlit` | identificador | Artefacto local aceptado; consume FastAPI por HTTP y no replica negocio ni accede directamente a proveedores. |
| `contrato_http` | referencia/versionado | Baseline del OpenAPI aceptado de fase 1; fase 2 no cambia semántica ni rutas de negocio. |
| `evidencia_local_id` | referencia opaca | Debe apuntar a evidencia local sintética para esta misma versión. |
| `estado_aceptacion` | enum | `pendiente`, `bloqueada`, `aceptada`; solo `aceptada` permite solicitar autorización cloud. |

**Transición**: paquete implementado → pruebas locales completas → puerta cuantitativa y cualitativa aprobada → `aceptada`. Evidencia ausente, fallida o de otra versión conserva el bloqueo.

### EvidenciaAceptacionLocal

Registro local de evaluación no personal y reproducible.

| Campo | Forma | Regla |
|---|---|---|
| `version_producto` | referencia | Debe coincidir exactamente con el candidato de fase 2. |
| `muestra` | conjunto/versión | ≥40 PQRS sintéticas etiquetadas. |
| `precision_global` | porcentaje | ≥85 %. |
| `citas_validas` | resultados trazables | Citas comprobables contra fuentes aprobadas y vigentes. |
| `borradores_no_respaldados_liberados` | entero | Debe ser 0. |
| `pruebas_privacidad` | estado/evidencia | Deben pasar exclusiones de RAG, logs y evidencia. |
| `pruebas_aprobacion` | estado/evidencia | Deben pasar aprobación ausente/ambigua/modificada y texto exacto aprobado. |

No incluye texto real de PQRS, PII, secretos, credenciales ni borradores de casos.

### PerfilEjecucion

Configuración no secreta que selecciona adaptadores para el mismo producto.

| Campo | Forma | Regla |
|---|---|---|
| `perfil` | enum | `local` o `gcp`; perfil ausente, desconocido o incompleto falla sin fallback silencioso. |
| `proveedor_generativo` | identificador | Ollama local; Gemini mediante Vertex AI en GCP. |
| `proveedor_embeddings` | identificador | Proveedor/modelo Ollama local; `text-multilingual-embedding-002` en GCP. |
| `proveedor_persistencia` | identificador | PostgreSQL + pgvector local; Cloud SQL PostgreSQL + pgvector en GCP. |
| `proveedor_secretos` | identificador | Configuración local protegida para fase 1; Secret Manager para GCP. |
| `referencias_no_secretas` | mapa | Solo parámetros aprobados y referencias/identificadores no secretos; nunca valores de credenciales. |

Cambiar perfil no modifica API, reglas, umbrales, taxonomías, fundamento, aprobación, resultados de negocio exigidos ni acciones permitidas.

### FuenteAprobada, FragmentoRAG y VectorFuente

El corpus RAG mantiene las entidades de fase 1: fuente identificable, versión/vigencia, ubicación, estado de aprobación, fragmentos exactos y vectorización asociada al modelo. Solo fuentes aprobadas, actuales y verificables pueden formar el índice.

| Regla de fase 2 | Validación |
|---|---|
| No incluir PQRS, PII, resúmenes, borradores o logs. | Rechazo de ingesta y pruebas de privacidad con marcadores sintéticos. |
| Registrar fuente, versión, vigencia y ubicación de citas. | Cada cita debe resolverse a un fragmento aprobado exacto. |
| Versionar modelo y dimensión de embeddings. | No combinar índices de modelos diferentes; reindexar y validar ante cambio aprobado. |
| Cloud SQL solo almacena conocimiento aprobado y datos sintéticos efímeros de prueba. | Destrucción de base, backups, índices y recursos creados después de cada uso. |

### SolicitudPQRS y RegistroCaso

El modelo operativo de casos sigue perteneciendo a fase 1. En fase 2 solo se permiten casos de prueba sintéticos y efímeros. **No se transfieren ni persisten casos reales o datos personales en GCP**, aunque el entorno local tenga una política aprobada para persistencia controlada. Texto, resúmenes, borradores y datos personales no se incorporan a RAG ni a logs.

### Clasificacion, BorradorRespuesta, CitaFuente y AprobacionHumana

Se conservan los esquemas, estados y reglas del producto local aceptado; no son entidades nuevas de GCP.

- Clasificación, estados de revisión y salida de borrador conservan los contratos aceptados.
- Cada afirmación debe tener cita verificable a fuente aprobada; sin fundamento válido el resultado es exactamente `sin fundamento`, requiere revisión humana y queda bloqueado.
- Toda liberación permitida por el producto debe validar `aprobado_por` no vacío y autorizado, ligado al texto final exacto inmediatamente antes de liberarlo.
- No se añade ni se autoriza una ruta nueva de envío; fase 2 no relaja controles humanos.

### SecretoReferencia

| Campo | Forma | Regla |
|---|---|---|
| `referencia` | identificador no secreto | Permite resolver el secreto administrado sin almacenar su valor en configuración del producto. |
| `identidad_runtime` | referencia no secreta | Principal mínimo autorizado a leer la referencia requerida. |
| `valor` | sensible | Nunca entra en código, Git, imagen, artefacto, salida, log o evidencia. |

El inventario de referencias, identidad y permisos queda pendiente de diseño. No se incluyen valores ni identificadores reales en este documento.

### OperacionTemporal y RecursoAllowlist

Representan un despliegue temporal y su alcance destructivo exacto.

| Campo | Forma | Regla |
|---|---|---|
| `operacion_id` | identificador local | Correlación sin texto de caso ni secretos. |
| `proyecto_exacto` | identificador | Debe coincidir con autorización separada y confirmación explícita. |
| `recursos_permitidos` | lista de IDs canónicos exactos | Exhaustiva; solo recursos creados por esta fase y cubre dependencias transitivas. |
| `tipo_recurso` | enum/string | Incluye Cloud Run, Cloud SQL, Secret Manager, artefactos/imágenes, almacenamiento, red, identidades y demás recursos creados. |
| `estado` | enum | `autorizada`, `desplegada`, `verificada`, `destruyendo`, `destruida`, `fallida`. |
| `confirmacion` | comprobante | Debe identificar sin ambigüedad proyecto y allowlist; si falta o difiere, no se elimina nada. |
| `resultado_verificacion` | estados/IDs | Prueba que todos los recursos permitidos desaparecieron y que no se alteraron recursos ajenos. |

El proyecto en sí y los recursos preexistentes/compartidos quedan siempre fuera del objetivo de eliminación. Si un recurso no está en la allowlist, está compartido o su propiedad no es inequívoca, la destrucción se detiene para revisar y volver a confirmar el alcance.

### EvidenciaSinteticaLocal

Único resultado de prueba conservable: métricas agregadas y sintéticas, estado de controles, referencias de versión y evidencia de destrucción sin valores secretos ni contenido personal. No conserva imágenes, bases, secretos, datos de prueba ni otros recursos cloud.

## Relaciones y flujo

```text
ProductoLocalAceptado
  ├─ requiere EvidenciaAceptacionLocal de la misma versión
  ├─ se ejecuta con PerfilEjecucion local o gcp sin bifurcar negocio
  ├─ usa FuenteAprobada -> FragmentoRAG -> VectorFuente
  └─ produce Clasificacion/BorradorRespuesta/CitaFuente
       └─ mantiene AprobacionHumana exacta antes de cualquier liberación

Gate local + autorización separada + RecursoAllowlist confirmada
  -> desplegar -> verificar paridad -> destruir todos los recursos -> verificar cero remanentes
  -> guardar solo EvidenciaSinteticaLocal
```

Estados operativos:

```text
sin aceptación local / evidencia incompleta -> bloqueado; cero recursos GCP
aceptación local válida -> elegible para autorización (no equivale a autorización)
autorización + alcance exacto -> desplegado -> verificado
fin, error o cancelación -> destroy con allowlist -> verificación de destrucción
destroy ambiguo/incompleto -> detenerse, no tocar recursos ajenos, corregir y reconfirmar
```

## Invariantes de datos y ciclo de vida

1. FastAPI y Streamlit existen y pasan localmente antes de cualquier integración GCP.
2. Solo fuentes aprobadas y vigentes entran al RAG; ninguna solicitud de caso se indexa.
3. Ningún texto real de PQRS, dato personal, secreto o credencial se usa en pruebas/evidencia cloud.
4. Contratos de negocio, controles humanos, fundamento y resultado observable no cambian por perfil.
5. La autorización GCP es independiente y necesaria; esta documentación no la concede.
6. Toda prueba/demo, fallo o terminación acaba en `delete_all`; no hay modo de apagado reversible como sustituto.
7. Destrucción abarca todos los recursos creados, facturables o no; solo actúa en proyecto/IDs de la allowlist exacta y confirmada.
8. El único material retenido es evidencia sintética local, sin datos personales ni secretos.
