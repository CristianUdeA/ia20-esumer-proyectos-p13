# Guía de validación — Despliegue en Google Cloud con perfil GCP

Esta guía define verificaciones seguras para el destino de la spec. **No ejecuta despliegues ni comandos cloud.** La característica no está implementada: no existe Dockerfile, Compose, Streamlit, Ollama, PostgreSQL/pgvector ni script de infraestructura. No se presupone que Docker o `gcloud` estén instalados. Las validaciones cloud quedan bloqueadas hasta aprobar la spec y las decisiones D-01–D-10 de [plan.md](plan.md), y requieren autorización explícita, entorno/proyecto aprobados y presupuesto.

## Estado y validación disponible hoy

### Prerrequisitos observados

- Windows; entorno virtual del repositorio con Python 3.12.6 y pytest.
- El paquete usa `src/`; para ejecutar la suite en el checkout hace falta agregar `src` a `PYTHONPATH`.
- El Python global no tiene pytest. No es necesario instalar nada para reproducir la validación que pasó en el venv.
- No se requiere conexión ni credencial de Google para la suite local; las pruebas centinela bloquean creación de clientes cloud y conexiones de red externas.

### Ejecutar pruebas locales actuales

Desde PowerShell en la raíz del repositorio:

```powershell
$env:PYTHONPATH = (Join-Path (Get-Location) 'src')
.\venv\Scripts\python.exe -m pytest -q
```

**Resultado observado el 2026-11-29**: `20 passed, 6 warnings`. Las advertencias son de dependencias de prueba. Esta suite valida el código existente; **no** demuestra funcionamiento de Ollama, Streamlit, Docker, PostgreSQL, pgvector, Vertex AI, Secret Manager ni Cloud Run.

Para limpiar la variable solo en la terminal actual:

```powershell
Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue
```

No se ejecutaron `docker`, `ollama`, `psql` ni `gcloud`; la inspección solo confirmó que no están disponibles en PATH en este entorno.

## Escenarios de validación requeridos después de implementación

No son comandos ejecutables hoy: deben convertirse en pruebas automatizadas y pasos reproducibles una vez existan los archivos y se aprueben las puertas.

| Escenario | Preparación segura | Evidencia esperada |
|---|---|---|
| Selección de perfil | Configurar valores no secretos `RAG_PERFIL=local` y `RAG_PERFIL=gcp` en pruebas aisladas; dobles para proveedores. | Local selecciona Ollama; GCP selecciona Vertex/Gemini y el modelo de embeddings aprobado. Valor inválido/ausente falla sin fallback. |
| Privacidad proveedor | Usar casos sintéticos con marcadores únicos; inspeccionar payloads de dobles y logs capturados. | Ningún texto/PII, resumen o borrador llega a Vertex/RAG/logs bajo el diseño seguro aprobado. |
| Persistencia/pgvector | Usar instancia local de prueba desechable y fixtures sintéticos; no emplear datos reales. | Solo fuentes aprobadas se indexan; los vectores del índice tienen un modelo/dimensión versionados; no persisten casos hasta aprobación D-03. |
| Contrato y aprobación | Usar las rutas y esquemas de fase 001; intentar aprobación ausente, inválida y de otra versión del texto. | Estados compatibles con OpenAPI; toda liberación —si se autoriza en otra característica— queda bloqueada sin `aprobado_por` y digest exactos. |
| Fallos y salud | Simular Vertex, base, Secret Manager, configuración y red indisponibles. | Readiness observable, sin secretos/PII en salida, bloqueo de contenido no fundamentado y ruta segura de revisión. |
| Contenedor e interfaz | Build reproducible en entorno local de prueba después de que existan Dockerfile/UI y topología aprobada. | FastAPI y Streamlit responden a sus checks de salud con configuración no secreta; la aplicación escucha en `0.0.0.0:$PORT` para el contenedor ingress de Cloud Run. |
| Idempotencia | Entorno cloud de prueba autorizado, sin datos reales y con infraestructura identificada/aprobada. | Repetir deploy/apagado/arranque converge al mismo estado; apagar conserva base, secretos y configuración; arranque valida disponibilidad. No se ejecuta en esta fase. |

## Puertas previas a cualquier validación cloud

1. Aprobar el estado de la spec 002 y D-01–D-10; resolver proveedor/payload, datos de Cloud SQL, topología UI/API, contrato, modelo y dimensión de embeddings, Python, identidad/secreto, región, costo, semántica de apagar y validez de la identidad aprobadora.
2. Confirmar que las pruebas usan datos sintéticos o anonimizados irreversiblemente; no usar PQRS reales.
3. Obtener autorización explícita, entorno/proyecto y presupuesto; especificar recursos afectados, permisos mínimos, criterios de reversión y quién puede ejecutarlos.
4. Confirmar disponibilidad de los modelos en región y fecha de uso; el ciclo de vida publicado actualmente indica retiro no antes del 2027-04-01 para `text-multilingual-embedding-002`.
5. No copiar IDs de proyecto, secretos, tokens ni valores de configuración sensibles a esta guía, comandos, fixtures o logs.

No se proporciona un comando de setup Spec Kit porque el checkout no contiene `.specify/scripts/setup-plan.ps1`. Tampoco se inventan comandos de despliegue ni scripts de infraestructura inexistentes.
