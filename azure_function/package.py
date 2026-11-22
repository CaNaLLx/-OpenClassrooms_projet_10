import argparse
import json
import os
from pathlib import Path
from shutil import copyfile, which
import socket
import subprocess
import sys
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
    return staging


def start_local(port):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=1):
            pass
    except OSError:
        pass
    else:
        raise SystemExit(
            f"Le port {port} est déjà occupé. "
            "Utilise le serveur existant ou relance avec --port 7072."
        )

    func = which("func") or next((ROOT / ".runtime" / "core-tools").glob("*/func.exe"), None)
    if func is None:
        raise SystemExit("Installe Azure Functions Core Tools v4, puis relance la commande.")

    env = os.environ.copy()
    env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + env.get("PATH", "")
    env["VIRTUAL_ENV"] = sys.prefix
    staging = package()
    return subprocess.call([str(func), "start", "--port", str(port)], cwd=staging, env=env)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", action="store_true", help="Lancer la fonction en local.")
    parser.add_argument("--port", type=int, default=7071)
    args = parser.parse_args()
    if args.start:
        if not 1 <= args.port <= 65535:
            parser.error("Le port doit être compris entre 1 et 65535.")
        raise SystemExit(start_local(args.port))
    package()
