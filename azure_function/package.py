import json
from pathlib import Path
from shutil import copyfile
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]


def package():
    staging = ROOT / ".runtime" / "azure-function"
    files = {
        "function_app.py": "azure_function/function_app.py",
        "host.json": "azure_function/host.json",
        "requirements.txt": "azure_function/requirements.txt",
        "src/__init__.py": "src/__init__.py",
        "src/recommender.py": "src/recommender.py",
    }
    zip_path = staging.with_suffix(".zip")
    staging.mkdir(parents=True, exist_ok=True)
    with ZipFile(zip_path, "w", compression=ZIP_DEFLATED) as archive:
        for name, source in files.items():
            target = staging / name
            target.parent.mkdir(parents=True, exist_ok=True)
            copyfile(ROOT / source, target)
            archive.write(target, name)
    settings = staging / "local.settings.json"
    if not settings.exists():
        values = {
            "FUNCTIONS_WORKER_RUNTIME": "python",
            "AzureWebJobsStorage": "",
            "MODEL_PATH": str(ROOT / "models" / "recommender.npz"),
            "OPENBLAS_NUM_THREADS": "1",
        }
        settings.write_text(json.dumps({"IsEncrypted": False, "Values": values}, indent=2), encoding="utf-8")
    print(f"Projet local : {staging}")
    print(f"Archive pour Azure : {zip_path}")


if __name__ == "__main__":
    package()
