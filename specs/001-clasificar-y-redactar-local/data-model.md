# Modelo de datos local: P1

## Alcance

Los datos de casos pueden persistir en PostgreSQL únicamente después de decisiones explícitas de finalidad, acceso, retención y eliminación. No existe una duración de retención aprobada en los artefactos actuales; no se inventa. El texto de casos y PII no ingresan al RAG ni a logs. pgvector contiene solo fragmentos de fuentes aprobadas.

## Entidades

### SolicitudPQRS / Caso

Campos operativos mínimos sugeridos:

| Campo | Tipo | Regla |
|---|---|---|
| `radicado_id` | UUID | Identificador opaco generado localmente. |
| `texto_pqrs` | texto | Necesario para operación; acceso controlado; no RAG/log. |
| `cliente` | texto/null | Mínimo necesario; sensible; no log. |
| `contrato` | texto/null | Mínimo necesario; sensible; no log. |
| `tipo` | enum | Petición, Queja, Reclamo, Sugerencia. |
| `categoria` | enum/null | Solo taxonomía aprobada. |
| `urgencia` | enum/null | Solo taxonomía aprobada. |
| `resumen` | texto/null | Sensible; no RAG/log. |
| `nivel_confianza` | decimal [0,1] | `<0.70` activa revisión. |
| `estado` | enum | `recibido`, `clasificado`, `revision`, `borrador`, `aprobado_localmente`. |
| `revision_requerida` | boolean | True ante baja confianza, falta, conflicto o fallo. |
| `creado_en` | timestamp | Metadato permitido. |

**Persistencia**: PostgreSQL, sujeto a propósito/acceso/retención aprobados. No persiste un número regulatorio adicional sin decisión.

**Modo demostración implementado**: hasta que la persona responsable apruebe
finalidad, perfiles de acceso, retención y eliminación, P1 no escribe casos en
PostgreSQL. La bandeja se conserva únicamente en memoria del proceso FastAPI y
se pierde al reiniciarlo; la interfaz exige datos sintéticos. Esto no es una
política aprobada para tratar casos reales y no habilita su uso.

### Clasificacion

Contiene `tipo`, `categoria`, `urgencia`, `cliente`, `contrato`, `resumen`, `nivel_confianza`, `motivo`, `datos_ausentes` y `revision_requerida`. No se registra el texto ni motivo sensible en logs.

### FuenteAprobada

| Campo | Tipo | Regla |
|---|---|---|
| `source_id` | UUID/string | Identificador estable. |
| `titulo` | texto | Sin PII de casos. |
| `tipo_fuente` | enum | Contrato, tarifa, procedimiento, norma. |
| `version` | texto/fecha | Vigencia verificable. |
| `ubicacion` | texto | Página, cláusula, artículo o tarifa. |
| `estado_aprobacion` | enum | Solo `aprobada` admite ingesta. |
| `vigencia_desde/hasta` | fechas/null | Mantiene vigencia. |

### FragmentoRAG

Campos: `chunk_id`, `source_id`, `version`, `ubicacion`, `texto_fragmento`, `embedding_model`, `embedding`, `created_at`. El embedding vive en pgvector. Rechazar fuentes no aprobadas, vencidas, incompletas o que contengan PQRS/PII.

### BorradorRespuesta

| Campo | Tipo | Regla |
|---|---|---|
| `texto_borrador` | texto/null | Consultivo; no log ni RAG. |
| `estado` | enum | `fundamentado`, `sin fundamento`, `revision_requerida`, `no_disponible`. |
| `citas` | lista<CitaFuente> | Obligatoria para afirmar hechos. |
| `revision_requerida` | boolean | Siempre true salvo fundamentos completos revisados. |
| `bloqueado_para_liberacion` | boolean | Siempre true en P1. |

### CitaFuente

`source_id`, `version`, `ubicacion`, `fragmento`. La cita debe señalar contenido aprobado y localizable.

### AprobacionHumana

Campos mínimos: `aprobado_por`, `texto_final_hash`, `fecha_aprobacion`, `radicado_id`, `borrador_id`. `aprobado_por` no vacío y el hash debe corresponder exactamente al texto aprobado. P1 registra la aprobación local, pero no envía ni entrega.

### EventoOperacional

Solo `correlation_id`, `ruta`, `resultado`, `codigo_error`, `duracion_ms`, `estado_dependencias`. Sin texto, PII, resumen, prompt o secreto.

## Relaciones

```text
Caso 1 ── 1..* Clasificacion
Caso 1 ── 0..* BorradorRespuesta
BorradorRespuesta 1 ── 0..* CitaFuente
CitaFuente * ── 1 FuenteAprobada
FuenteAprobada 1 ── 1..* FragmentoRAG
BorradorRespuesta 1 ── 0..1 AprobacionHumana
```

## Estados

```text
recibido → clasificado → borrador/revisión
                          ↘ sin fundamento + revisión + bloqueado
borrador → editado → aprobado_localmente
```

No existe transición a `enviado` en P1.

## Invariantes

1. Fuente aprobada y vigente antes de RAG.
2. Todo borrador sin cita verificable es `sin fundamento`.
3. Caso y RAG permanecen separados.
4. Texto y PII no aparecen en logs.
5. Datos sintéticos en evaluación.
6. Registro real requiere las políticas pendientes de finalidad/acceso/retención/eliminación.
