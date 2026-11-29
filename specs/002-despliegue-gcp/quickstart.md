# Guía de validación local y criterios de aceptación — Fase 2

Esta guía valida que el producto que se propone integrar ya existe y ha sido aceptado en fase 1, y describe la comparación local/GCP que se requerirá posteriormente. **No ejecuta ni autoriza operaciones GCP**: no incluye comandos cloud, credenciales, secretos ni acceso real. La operación cloud futura requiere autorización separada, inventario exacto y el ciclo obligatorio desplegar-verificar-destruir.

## 1. Prerrequisitos: producto completo de fase 1

Antes de considerar fase 2, el mismo paquete debe contener:

- FastAPI con las rutas/contratos de negocio aceptados.
- Streamlit ya implementado, consumiendo FastAPI por HTTP; sin lógica de negocio duplicada ni acceso directo a Ollama o PostgreSQL.
- Ollama local y PostgreSQL + pgvector local, levantados por Docker Compose.
- Fuentes RAG actuales, aprobadas y verificables.
- Conjunto versionado de al menos 40 PQRS sintéticas etiquetadas.
- Pruebas de privacidad, citas, fundamento, aprobación humana exacta y fallos seguros.

En el checkout inspeccionado aún faltan Streamlit y Docker Compose; por ello, los pasos de Compose siguientes son reproducibles **cuando se complete y acepte fase 1**, no evidencia de que esa aceptación ya ocurrió. No se debe implementar por primera vez ningún componente de producto en fase 2.

## 2. Preparar y probar el entorno local

Desde la raíz del repositorio, con Python, `uv` y Docker Compose locales ya instalados:

```powershell
docker compose config
docker compose up -d postgres ollama
uv sync --extra test
docker compose up -d fastapi streamlit
uv run pytest -q
```

Los comandos usan únicamente contenedores y servicios locales; no requieren cuenta, red, credenciales o SDK de GCP. Ollama debe usar modelos locales aprobados. No montar archivos de credenciales ni establecer valores secretos en el repositorio, imagen, consola o logs.

Compruebe que:

1. FastAPI responde al contrato HTTP de fase 1 y su estado de salud no expone secretos ni contenido de caso.
2. Streamlit opera mediante HTTP contra FastAPI y presenta sus estados sin implementar clasificación, RAG o aprobación de forma independiente.
3. La aplicación local puede usar el mismo corpus sintético de evaluación y la base local prevista, sin llamadas a proveedores remotos.

El contrato de referencia está en [`../001-clasificar-y-redactar-local/contracts/openapi.yaml`](../001-clasificar-y-redactar-local/contracts/openapi.yaml). No hay operación `/enviar` en el alcance de esta integración.

## 3. Evaluación local obligatoria antes de GCP

Registre resultados agregados, versión del producto, versión de muestra y estados de prueba en evidencia local sintética. **No continúe** si falta cualquier resultado:

| Comprobación | Resultado requerido |
|---|---|
| Tamaño y naturaleza de la evaluación | ≥40 PQRS sintéticas etiquetadas; ninguna PQRS real ni dato personal. |
| Clasificación | Precisión global ≥85 %. |
| Citas y fundamento | Todas las citas válidas, trazables a fragmentos actuales y aprobados; sin fuente verificable, resultado exactamente `sin fundamento`. |
| Liberación no respaldada | Cero borradores sin fundamento o con afirmaciones no respaldadas liberados. |
| Privacidad | Pruebas aprobadas: sin texto personal en RAG, logs, artefactos o evidencia; secretos no expuestos. |
| Aprobación humana | Pruebas aprobadas de ausencia/ambigüedad, texto alterado y texto final exacto ligado a `aprobado_por` válido. |
| FastAPI y Streamlit | Ambos componentes pasan localmente y sus versiones se identifican en la evidencia. |

La evidencia debe corresponder al mismo paquete FastAPI/Streamlit que se pretende integrar. Una prueba cloud, un build de contenedor o una versión distinta no suplen esta puerta. Ante falta o fallo, permanezca en fase local: **no se despliega y no se crean recursos GCP**.

## 4. Comparación de perfiles (después de autorización separada)

La verificación futura reutiliza exactamente el corpus sintético y baseline de contrato aprobados localmente:

| Perfil local | Perfil GCP | Comprobación |
|---|---|---|
| Ollama | Vertex AI Gemini y `text-multilingual-embedding-002` | Cambio limitado a proveedor/adaptador/configuración. |
| PostgreSQL + pgvector local en Compose | Cloud SQL PostgreSQL + pgvector | Solo fuentes RAG aprobadas y datos sintéticos efímeros. |
| FastAPI y Streamlit locales | Los mismos artefactos FastAPI y Streamlit en Cloud Run | Streamlit sigue consumiendo FastAPI por HTTP. |
| Configuración local protegida | Referencias a Secret Manager con identidad mínima | Ningún valor secreto en Git, imagen, salida, logs o evidencia. |

Comparar contratos, clasificación, citas, `sin fundamento`, estados de revisión y controles de aprobación. Una salida generativa no idéntica no permite cambiar reglas ni tolerar citas inválidas, liberación no aprobada, PII o cambio de contrato. Cualquier divergencia de comportamiento de negocio bloquea aceptación de fase 2.

La comparación GCP no se realiza con datos reales. Antes de cualquier operación se requieren puerta local aprobada, autorización cloud independiente y lista exhaustiva de proyecto/recursos con confirmación inequívoca. Este documento no proporciona comandos para operar servicios cloud.

## 5. Cierre obligatorio de cada prueba o demostración

Al finalizar, incluso por error o interrupción, la persona operadora debe verificar que el alcance aprobado llegó a `delete_all`: Cloud Run, Cloud SQL, secretos y versiones, imágenes/artefactos, almacenamiento, recursos de red, identidades y todos los recursos auxiliares creados deben quedar eliminados. No detener servicios dejando recursos persistentes; no conservar recursos para uso futuro. No se admiten scripts reversibles de apagado/encendido como sustituto. Una sesión posterior puede volver a desplegar y recrear los recursos.

La destrucción solo puede alcanzar los identificadores exactos de la allowlist confirmada para el proyecto exacto. Si hay un recurso omitido, ambiguo o no perteneciente a fase 2, se detiene la operación, no se toca ese recurso y se revisa/reconfirma el inventario.

**Resultado esperado**: cero recursos creados por fase 2 en GCP y solo evidencia sintética local retenida. No guardar datos personales, secretos, credenciales, imágenes ni datos de prueba cloud.
