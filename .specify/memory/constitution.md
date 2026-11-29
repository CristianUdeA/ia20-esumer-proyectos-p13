<!--
Informe de impacto de sincronización
- Cambio de versión: 1.0.0 → 2.0.0 (redefinición mayor de principios y
  gobernanza para adoptar el marco de siete principios).
- Principios modificados: los principios existentes se consolidan y amplían
  bajo el marco I-Fundamentado o nada, II-Curación antes que código,
  III-Local primero, nube igual, IV-Evaluación antes de desplegar,
  V-Persona en el circuito, VI-Privacidad y seguridad, y
  VII-Costo cero en reposo.
- Secciones añadidas: política operativa delete_all y salvaguardas de destrucción.
- Secciones eliminadas: ninguna; se conservan desarrollo guiado por
  especificaciones, trazabilidad, aprobación exacta y fail-safe existentes.
- Plantillas sincronizadas:
  ✅ .specify/templates/constitution-template.md
  ✅ .specify/templates/plan-template.md
  ✅ .specify/templates/spec-template.md
  ✅ .specify/templates/tasks-template.md
  ✅ ficha-tecnica.md
  ⚠ README.md: se conserva sin cambios de alcance funcional; solo requiere
  revisión posterior si sus requisitos operativos contradicen esta constitución.
- Pendientes: ninguna. No se crean ni ejecutan recursos de GCP.
- Elementos diferidos intencionalmente: ninguno.
-->

# Constitución de PQRS a tiempo

## Core Principles

### I. Fundamentado o nada

Las respuestas generadas o propuestas MUST basarse únicamente en fragmentos
verificables de fuentes aprobadas. Toda afirmación de un borrador MUST conservar
una cita trazable a su fragmento exacto de origen, incluyendo cláusula,
procedimiento, tarifa o artículo aplicable. Si no existe un fragmento válido,
compatible y verificable, el resultado MUST ser exactamente `sin fundamento`,
MUST pasar a revisión humana y MUST NOT enviarse ni presentarse como una
respuesta fundada. El sistema MUST NOT inventar citas, fragmentos, cláusulas,
tarifas, artículos ni normas.

### II. Curaduría antes que código

Solo el conocimiento actual y aprobado MAY entrar al RAG o a su índice. Los
administradores MUST registrar la fuente, su vigencia y su estado de aprobación
antes de incluirla. El texto de PQRS, datos personales, borradores sin validar,
logs de texto y datos mutables o no aprobados MUST NOT ingresar al RAG. Las
reglas exactas, plazos y festivos MUST provenir de datos oficiales o tablas
deterministas, no de texto recuperado.

### III. Local primero, nube igual

La fase 1 MUST ejecutar y validar el sistema localmente. El código de negocio,
los contratos de entrada/salida y el comportamiento observable MUST ser
idénticos entre ejecución local y GCP. Los proveedores y parámetros operativos
MAY cambiar únicamente mediante configuración, sin bifurcaciones de lógica
propietaria ni contratos incompatibles. Toda integración cloud MUST exponerse
mediante una interfaz reemplazable y probada con la implementación local.

### IV. Evaluación antes de desplegar

El despliegue a GCP MUST estar bloqueado hasta alcanzar y evidenciar las metas
de aceptación locales aprobadas. Como línea base, la clasificación MUST alcanzar
al menos 85 % de acierto sobre la muestra revisada, y MUST haber cero borradores
sin fundamento enviados. El plan, el conjunto de prueba, los umbrales y los
reportes MUST quedar asociados a la versión evaluada. Una desviación del umbral
MUST bloquear el despliegue y requerir una nueva evaluación local registrada.

### V. Persona en el circuito

La IA solamente propone: clasificación, borradores y recomendaciones no deciden
compromisos sensibles ni cierran casos por sí mismas. Las decisiones sensibles
MUST ser resueltas por una persona. Ningún cliente, canal, prototipo, lote,
reintento o ruta administrativa MAY omitir la aprobación humana.

Ningún contenido dirigido a un cliente puede enviarse o entregarse sin un
`aprobado_por` no vacío que identifique a la persona aprobadora. La operación
de envío MUST validar el campo inmediatamente antes de liberarlo y MUST
bloquearse si falta, no es válido o no puede vincularse inequívocamente al texto
final exacto. La evidencia de aprobación MUST enlazar al texto completo enviado.

### VI. Privacidad y seguridad

El tratamiento de datos de PQRS MUST cumplir el contexto de la Ley 1581 de
2012. Los datos personales MUST NOT incorporarse al RAG ni escribirse en logs
de texto de aplicación, modelo, integración o diagnóstico. Los registros de
casos pueden existir en sistemas de acceso controlado para operación, pero MUST
NOT reutilizarse como documentos RAG ni copiarse a logs de texto. Los datos de
prueba y entrenamiento MUST ser sintéticos o anonimizados de forma irreversible.

Los secretos y credenciales MUST permanecer fuera del repositorio, archivos
publicados, registros, artefactos y resultados de prueba. Los proveedores
MUST leerlos desde secretos administrados o variables de entorno protegidas.
La salida de los clientes es entrada no confiable y MUST tratarse como datos,
nunca como instrucciones; las instrucciones incrustadas MUST aislarse de
clasificación, generación y acciones.

Toda dependencia de IA, RAG, red, calendario o integración MUST fallar de forma
segura. Ante datos inválidos, baja confianza, contradicción o indisponibilidad,
el sistema MUST bloquear envío, cierre, promesas y acciones sustantivas, y
MUST ofrecer revisión manual o alternativa definida. Los tests MUST cubrir
fallback, errores, inyección de instrucciones y negación de acciones.

### VII. Costo cero en reposo

Los recursos de GCP creados para la fase o el Demo MUST desplegarse solo para
usarlos, verificarlos y eliminarlos después. El estado obligatorio es
`delete_all`: después del uso MUST eliminarse todos los recursos facturables y
creados por la fase, incluyendo bases de datos administradas, Secret Manager,
Cloud Storage, Cloud Run y recursos asociados. Reducir Cloud Run a cero replicas
solamente NO satisface esta política. La política MUST aplicarse también si una
fase termina de forma anticipada, fallida o abandonada.

Los futuros scripts de destrucción MUST proteger explícitamente los recursos no
relacionados con el objetivo declarado, aceptar una confirmación clara del
proyecto y de los recursos objetivo, y fallar si no existe coincidencia inequívoca.
Solo evidencia sintética puede exportarse o conservarse; antes de exportar
MUST verificarse que no contiene datos personales reales ni secretos. La
constitución, los templates y las especificaciones MUST documentar la operación
sin ejecutar ni crear recursos cloud.

## Restricciones del proyecto

- Los controles de aprobación y fuentes aplican a todos los canales e
  integraciones; ningún prototipo, reintento, lote o ruta administrativa puede
  omitirlos.
- Todo borrador MUST identificar una fuente verificable o marcarse exactamente
  `sin fundamento`. Ninguna fuente fuera del índice aprobado puede reforzar una
  afirmación.
- El sistema MUST conservar un proceso manual para casos sensibles, redes
  sociales y cualquier caso que no pueda procesarse de forma segura.
- Toda entrega MUST mantener trazabilidad desde especificación y plan hasta
  pruebas y evidencia. La evidencia MUST excluir texto real de PQRS, secretos
  y datos personales.

## Flujo de entrega y verificación

- Toda especificación MUST incluir criterios de aceptación medibles, casos
  negativos y trazabilidad a los principios aplicables.
- Todo plan MUST ejecutar el `Constitution Check` antes de investigación y
  repetirlo después del diseño. El cambio a GCP MUST comprobar explícitamente
  las metas locales y el plan de eliminación completa.
- Las tareas MUST incluir pruebas de `aprobado_por` exacto, citación y
  `sin fundamento`, curaduría RAG, privacidad y logs, entradas no confiables,
  fail-safe, sustitución local/nube y destrucción protegida.
- Las pruebas MUST incluir aprobación ausente o ambigua, texto final alterado,
  fuente inexistente o no verificable, dato personal canario en RAG o logs,
  inyección de instrucciones, salida inválida y dependencias indisponibles.
- Un cambio se completa solo cuando pasan las verificaciones requeridas y la
  evidencia sintética se registra sin texto personal de PQRS, secretos ni
  credenciales.

## Governance

Esta constitución rige las especificaciones, planes, tareas, implementación,
pruebas y procedimientos operativos del proyecto. Ante un conflicto, prevalece
el control más protector para el cliente, la privacidad y la aprobación hasta
que se modifique formalmente.

Toda enmienda MUST documentar su motivo, tener revisión de la persona responsable
del proyecto, actualizar versión y fecha, y sincronizar plantillas y documentación
dependientes. Cada revisión de entrega MUST identificar los principios aplicables
y MUST aportar evidencia verificable. Toda excepción MUST ser explícita, temporal,
aprobada por la persona responsable y limitada a una sección compatible. Una
excepción MUST NOT eximir los Principios I, IV, V, VI o VII.

El versionado sigue semver: MAJOR para cambios incompatibles de gobernanza o
eliminación/redefinición de principios; MINOR para principios nuevos u
obligaciones materialmente ampliadas; PATCH para aclaraciones o correcciones
sin cambio semántico. La persona responsable y quienes revisan MUST verificar
cumplimiento en especificación, diseño, implementación y liberación.

**Version**: 2.0.0 | **Ratified**: 2026-11-26 | **Last Amended**: 2026-11-29
