# Evaluación local del clasificador

- Versión: `1.0.0`
- Algoritmo: TF-IDF + regresión logística
- Corpus sintético: 40 casos
- SHA-256 del corpus: `26f8fc831efcefe87bb187c03d1bf40efa5a1a2c3aefbe074f41b0e2ef8249a8`
- Partición fija estratificada: 75/25, `random_state=42`
- Casos en holdout: 10
- Accuracy holdout: **100.0%**
- Accuracy Naive Bayes: 100.0%

| Clase | Precisión holdout |
|---|---:|
| Petición | 100.0% |
| Queja | 100.0% |
| Reclamo | 100.0% |
| Sugerencia | 100.0% |

## Límites de aceptación

- Se evaluaron 40 casos sintéticos; el holdout fijo contiene 10.
- El manifiesto de fuentes está vacío; por diseño, los borradores sin fuente quedan `sin fundamento`, en revisión y bloqueados.
- No existe endpoint de envío ni se registró aprobación humana para una liberación.
- Los casos del prototipo son volátiles; la persistencia real está deshabilitada hasta aprobar la política de datos.
- No se midió claridad/empatía: sin fuentes aprobadas no se generan borradores fundamentados para evaluación.
- La aceptación formal de la spec sigue pendiente.

> Resultado académico sintético; no es autorización para procesar casos reales ni para desplegar a nube. Requiere revisión humana del corpus y de la taxonomía antes de usarlo como gate de liberación.
