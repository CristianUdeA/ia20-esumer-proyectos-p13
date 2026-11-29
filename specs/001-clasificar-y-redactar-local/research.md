# Investigación: Clasificación y redacción local de PQRS

**Fecha**: 2026-11-29 | **Alcance**: P1 v1.0-local

## Decisiones

### D1. Docker Compose como entorno local

- **Decisión**: ejecutar FastAPI, Streamlit, Ollama y PostgreSQL+pgvector como servicios locales declarados en Docker Compose.
- **Racional**: reproduce el entorno y mantiene red, persistencia y modelos dentro del equipo.
- **Alternativas**: procesos dispersos sin Compose, descartados por reproducibilidad; despliegue cloud, fuera de P1.

### D2. Ollama para LLM y embeddings

- **Decisión**: usar Ollama local para generación y embeddings, mediante puertos/adaptadores reemplazables.
- **Racional**: cumple el requisito local y evita llamadas remotas.
- **Pendiente**: modelo concreto, tamaño y compatibilidad de embeddings; debe registrar el identificador y la dimensión antes de evaluar.
- **Alternativa**: proveedores remotos, prohibidos en P1.

### D3. PostgreSQL+pgvector

- **Decisión**: PostgreSQL almacena casos mínimos y pgvector el índice RAG.
- **Racional**: la persistencia y la recuperación vectorial pueden operar juntas localmente.
- **Control**: tablas/esquemas separados para casos y conocimiento; no mezclar texto de casos con fuentes.
- **Pendiente**: finalidad, acceso mínimo, retención y eliminación antes de datos reales. No se fija duración.

### D4. Clasificación

- **Decisión**: el motor local extrae JSON, valida enums y aplica revisión si la confianza es <0,70 o faltan datos.
- **Racional**: conserva fallos seguros y permite medir contra etiquetas sintéticas.
- **Pendiente**: algoritmo/modelo final, taxonomía de categoría/urgencia y calibración. Debe alcanzarse ≥85 % sobre ≥40 casos.

### D5. RAG curado

- **Decisión**: solo documentos aprobados, vigentes y sin PII pueden entrar a pgvector. El manifiesto registra fuente, versión, ubicación y aprobación.
- **Racional**: cumple curaduría y trazabilidad.
- **Alternativas**: textos mutables de casos, índices remotos o corpora no aprobados, rechazados.

### D6. FastAPI y Streamlit

- **Decisión**: FastAPI contiene reglas, persistencia y controles; Streamlit consume HTTP.
- **Racional**: evita duplicar lógica y facilita contrato/API verificable.
- **Pendiente**: diseño visual y flujos detallados de UI; no altera contratos.

### D7. Pruebas locales

- **Decisión**: pytest/TestClient/HTTPX para contrato y privacidad; Compose y Ollama reales para integración; corpus sintético ≥40 para evaluación.
- **Racional**: separa fallos rápidos de integración y evita datos reales.
- **Criterio**: cero borradores sin fundamento enviados, citas verificadas, 100 % aprobación/privacidad/inyección aprobada.

## Restricciones resueltas

- P1 no requiere ni usa GCP.
- No se implementa `/enviar`.
- No se incorporan textos/PII de casos al RAG ni a logs.
- La UI y el caso se resuelven como componentes locales de P1.
- El valor de confianza es una escala [0,1] y 0,70 es el umbral vigente.
- La aprobación debe vincularse al texto final exacto, aunque P1 no lo entregue.

## Pendientes que requieren decisión

1. Estado formal de aprobación de la spec.
2. Taxonomía aprobada de categoría y urgencia.
3. Modelos Ollama seleccionados y dimensiones de embedding.
4. Política real de acceso, finalidad, retención y eliminación de registros de caso; ninguna duración se asumirá.
5. Conjunto sintético final versionado y protocolo de revisión humana.
6. Identidad/roles locales permitidos para operadores y revisores.

## Verificaciones

- `docker compose config` valida la composición sin ejecutar servicios.
- Pruebas de contrato aseguran ausencia de endpoint de envío.
- Pruebas de payload verifican que Ollama recibe solo texto técnico/controlado necesario y que no hay PII/caso en logs o RAG.
- El gate final registra métricas agregadas sin texto de casos.
