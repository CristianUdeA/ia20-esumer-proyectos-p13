# Proyecto 3 · PQRS a tiempo

**Ficha técnica: RAG, Spec Kit y Google Cloud** · IA Aplicada y Automatización de Procesos con IA Generativa (IA20) · Esumer

📋 [Ficha de especificación](README.md) · 📄 [Ficha en PDF](proyecto-03-pqrs-a-tiempo.pdf) · 🗂️ [Volver al índice de proyectos](../../README.md) · 🗓️ [Flujo de trabajo y cronograma](../../README.md#flujo-de-trabajo-y-cronograma)

Esta ficha resume **cómo se construye el proyecto** en la etapa final del curso: cómo se organiza el repositorio del equipo, qué parte resuelve un RAG, qué principios propios lleva la constitución de Spec Kit, qué specs se escriben, cómo se prueba en local, qué se despliega en Google Cloud y cómo se presenta en el Demo. El **qué y el porqué** del proyecto (necesidades, requisitos, reglas, modelo de ML y flujo) siguen en la [ficha de especificación](README.md).

| Ficha técnica | |
|---|---|
| **Organización** | ConectaHogar (proveedor de internet de barrio) |
| **Sector** | Telecomunicaciones |
| **Dificultad** | ★★★ |
| **Machine Learning** | Orange con el complemento *Text* (referencia frente al LLM) |
| **Conexión modelo–flujo** | El LLM clasifica en el flujo y Orange sirve de referencia de validación |
| **Orquestación** | Fase posterior opcional; no requerida para las fases 001/002 |
| **Base de conocimiento del RAG** | Contrato, plan de tarifas y régimen de usuarios; excluye PQRS y datos personales |
| **Complejidad del despliegue** | Medio |
| **Código del proyecto** | `p03` |
| **Servicio en Cloud Run** | `pqrs-a-tiempo` |
| **Proyecto de Google Cloud** | `ia20-p03-<equipo>` |
| **Orden en el Demo** | 5 de 7 |

## 1. Repositorio del equipo

Cada equipo trabaja en **su propio repositorio** con esta estructura:

```text
<repositorio-del-equipo>/
├── README.md         # Ficha del proyecto: problema, alcance, equipo y estado de avance
├── PROMPT_SPEC.md    # Prompt con el que se genera la spec (parte de la guía 01_prompt_crear_spec.md)
├── docs/             # Lo que el equipo produce: specs, informes, recomendación del modelo, presentaciones y guion del demo
└── insumos/          # Lo que el equipo recibe o recolecta: datasets, documentos de la organización, normativa y PDF de la ficha
```

Las specs que genera Spec Kit quedan en `specs/` (y su configuración en `.specify/`), en la raíz del repositorio. Los nombres de carpeta van en minúscula. La estructura común está en el [índice de proyectos](../../README.md#repositorio-de-cada-equipo).

## 2. Dónde entra el RAG

El borrador de respuesta debe ser correcto frente al contrato y la norma, no solo empático. Con RAG cita la cláusula, la tarifa o el artículo del régimen de usuarios que aplica, y el área solo verifica y aprueba.

| ✅ Va al RAG | ❌ No va al RAG ni a registros de texto |
|---|---|
| Contrato de servicio y plan de tarifas | El texto de las PQRS con datos personales |
| Procedimiento interno de PQRS | Los días hábiles (regla + API de festivos) |
| Resumen del régimen de usuarios (CRC, 15 días hábiles) | La aprobación (la da una persona) |

> Un buen diseño **no mete todo en el RAG**: lo que cambia cada día o debe ser exacto va en tablas y reglas, y lo sensible lo decide una persona.

## 3. Principios propios de la constitución

La constitución `.specify/memory/constitution.md` aplica Spec-Driven Development,
«la IA propone y la persona decide» y diseño para el fallo, además de estas reglas
propias del proyecto:

1. **I. Fundamentado o nada:** cada respuesta usa solo fragmentos citables de
   fuentes aprobadas; sin fundamento, pasa a revisión y no se envía.
2. **II. Curaduría antes que código:** solo conocimiento vigente y aprobado
   entra al RAG.
3. **III. Local primero, nube igual:** fase local primero y GCP con el mismo
   código y contratos, cambiando solo proveedores/configuración.
4. **IV. Evaluación antes de desplegar:** GCP queda bloqueado hasta cumplir y
   evidenciar las metas locales.
5. **V. Persona en el circuito:** asuntos sensibles requieren decisión humana;
   el envío conserva `aprobado_por` ligado al texto final exacto.
6. **VI. Privacidad y seguridad:** Ley 1581, sin PQRS personales en RAG/logs,
   secretos fuera del repositorio y fallos seguros ante entrada no confiable.
7. **VII. Costo cero en reposo:** política `delete_all`; después del uso se
   eliminan todos los recursos de fase facturables, incluidas bases de datos y
   secretos, no solo escala a cero.

## 4. Specs de Spec Kit

| Spec | Qué construye |
|---|---|
| `specs/001-clasificar-y-redactar-local/` | Construye y evalúa localmente FastAPI + Streamlit, Ollama y PostgreSQL + pgvector en Docker Compose; incluye RAG curado, revisión y pruebas de aceptación. |
| `specs/002-despliegue-gcp/` | Integra y despliega en GCP el mismo producto local ya aceptado; cambia configuración/adaptadores, prueba paridad y elimina todos los recursos creados al terminar. |
| Fase 003 (opcional, diferida) | Automatización externa con Make/n8n, solo si se aprueba; no forma parte del alcance actual. |

Cada spec recorre el ciclo `/speckit-constitution` → `/speckit-specify` → `/speckit-clarify` → `/speckit-plan` → `/speckit-tasks` → `/speckit-analyze` → `/speckit-implement`.

## 5. Pruebas locales

- 40 PQRS sintéticas con su categoría y su documento esperado.
- Clasificación ≥ 85 %; LLM vs. Orange en la misma muestra.
- 0 borradores sin fundamento enviados.

Las metas se registran en `docs/informes/evaluacion_local` antes de pasar a la nube: **sin metas cumplidas no hay nube**.

## 6. Google Cloud

- Cloud Run ejecuta los componentes FastAPI y Streamlit que ya pasaron aceptación local.
- Vertex AI usa Gemini y `text-multilingual-embedding-002`; Cloud SQL usa PostgreSQL + pgvector.
- Secret Manager e identidad de servicio gestionan credenciales; nunca incluir secretos en Git o imágenes.
- Se despliega solo con evidencia de aceptación local y autorización explícita para el proyecto exacto.

> Make/AppSheet y el envío automatizado de mensajes quedan fuera de las fases 001/002.

Lo que se despliega se **borra después de cada prueba o demostración** según la política `delete_all`. Se eliminan todos los recursos creados para la fase, incluidos Cloud Run, Cloud SQL, Secret Manager, artefactos, imágenes, redes e identidades; reducir Cloud Run a cero réplicas no basta. La destrucción debe ser idempotente, confirmar el proyecto y la allowlist exactos, proteger recursos ajenos y conservar únicamente evidencia sintética local.

## 7. Guion del Demo (12 min)

**Desplegar** → 3 PQRS sintéticas → Borrador citado → Revisión/aprobación humana → Verificar paridad y salud → **Destruir todos los recursos**

## 8. Cronograma del proyecto

| Fechas | Etapa | Qué hace el equipo en este proyecto | Puerta |
|---|---|---|---|
| 14 y 15 Nov | Definición del alcance y Spec Kit | Leer la ficha, definir qué va y qué no va al RAG (sección 2), instalar las herramientas y escribir la constitución con los principios de la sección 3. | — |
| 21 Nov | Especificación de fase 001 | Especificar y planear el producto local `001-clasificar-y-redactar-local`; aprobación humana antes de implementar. | P0 · spec |
| 22 al 27 Nov | Implementación y evaluación local | Implementar FastAPI + Streamlit, Ollama y PostgreSQL + pgvector local; probar privacidad, fundamento y aprobación. | P1 · aceptación local |
| 28 y 29 Nov | Integración temporal en GCP | Aplicar `002-despliegue-gcp` solo si se supera el gate local; desplegar, verificar paridad y destruir todos los recursos. | P2 · GCP + `delete_all` |
| 1 al 6 Dic | Bootcamp | No hay clase. | — |
| 12 y 13 Dic | Demo | Desplegar tras aprobación, presentar con el guion de la sección 7 y destruir con evidencia sintética local. | Demo · `v1.0-demo` |
