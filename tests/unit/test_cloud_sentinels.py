from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RUNTIME_FILES = (
    ROOT / "pyproject.toml",
    ROOT / "requirements.txt",
    ROOT / ".env.example",
    ROOT / "docker-compose.yml",
)


def test_p1_runtime_configuration_has_no_cloud_dependencies_or_credentials():
    forbidden = (
        "google-genai",
        "google-cloud-storage",
        "google-cloud-secret-manager",
        "GOOGLE_CLOUD_PROJECT",
        "GOOGLE_SECRET_MANAGER_SECRET_ID",
        "VERTEX_AI",
    )
    for path in RUNTIME_FILES:
        content = path.read_text(encoding="utf-8").upper()
        for token in forbidden:
            assert token not in content, f"cloud configuration in {path.name}"
