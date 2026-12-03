"""Comandos de operación local sin proveedores externos."""

import argparse
import json

from pqrs_local.services.ml_training import DEFAULT_OUTPUT, ROOT, train_and_save


def main() -> None:
    parser = argparse.ArgumentParser(prog="pqrs")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("entrenar", help="Entrena y evalúa el clasificador sintético")
    commands.add_parser("humo", help="Muestra los endpoints locales de prueba")
    commands.add_parser("migrar", help="Aplica migraciones PostgreSQL locales")
    commands.add_parser("ingestar", help="Ingesta solo documentos curados aprobados")
    args = parser.parse_args()

    if args.command == "entrenar":
        metrics = train_and_save()
        report_dir = ROOT / "reportes"
        report_dir.mkdir(exist_ok=True)
        class_lines = "\n".join(
            f"| {label} | {precision:.1%} |"
            for label, precision in metrics["precision_by_class_holdout"].items()
        )
        report = (
            "# Evaluación local del clasificador\n\n"
            f"- Versión: `{metrics['version_modelo']}`\n"
            f"- Algoritmo: {metrics['algoritmo']}\n"
            f"- Corpus sintético: {metrics['filas']} casos\n"
            f"- SHA-256 del corpus: `{metrics['dataset_sha256']}`\n"
            f"- Partición fija estratificada: 75/25, `random_state=42`\n"
            f"- Casos en holdout: {metrics['particion']['casos_holdout']}\n"
            f"- Accuracy holdout: **{metrics['accuracy_holdout']:.1%}**\n"
            f"- Accuracy Naive Bayes: {metrics['accuracy_naive_bayes_holdout']:.1%}\n\n"
            "| Clase | Precisión holdout |\n|---|---:|\n"
            f"{class_lines}\n\n"
            "## Límites de aceptación\n\n"
            "- Se evaluaron 40 casos sintéticos; el holdout fijo contiene 10.\n"
            "- El manifiesto de fuentes está vacío; por diseño, los borradores "
            "sin fuente quedan `sin fundamento`, en revisión y bloqueados.\n"
            "- No existe endpoint de envío ni se registró aprobación humana para "
            "una liberación.\n"
            "- Los casos del prototipo son volátiles; la persistencia real está "
            "deshabilitada hasta aprobar la política de datos.\n"
            "- No se midió claridad/empatía: sin fuentes aprobadas no se generan "
            "borradores fundamentados para evaluación.\n"
            "- La aceptación formal de la spec sigue pendiente.\n\n"
            "> Resultado académico sintético; no es autorización para procesar casos "
            "reales ni para desplegar a nube. Requiere revisión humana del corpus y "
            "de la taxonomía antes de usarlo como gate de liberación.\n"
        )
        (report_dir / "evaluacion_local.md").write_text(report, encoding="utf-8")
        print(json.dumps(metrics, ensure_ascii=False, indent=2))
        print(f"Modelo: {DEFAULT_OUTPUT}")
        print(f"Reporte: {report_dir / 'evaluacion_local.md'}")
    elif args.command == "humo":
        print("API: http://127.0.0.1:8000")
        print("Streamlit: http://127.0.0.1:8501")
    elif args.command == "migrar":
        from app.adaptadores.migraciones import apply_migrations

        print(json.dumps({"migraciones_aplicadas": apply_migrations()}, indent=2))
    elif args.command == "ingestar":
        from app.servicios.rag import ingest_approved_sources

        print(
            json.dumps(
                {"fuentes_y_fragmentos": ingest_approved_sources()},
                ensure_ascii=False,
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
