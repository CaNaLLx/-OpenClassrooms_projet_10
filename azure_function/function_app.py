from functools import lru_cache
import json
import logging
import os
from tempfile import TemporaryFile

import azure.functions as func
from azure.identity import ManagedIdentityCredential
from azure.storage.blob import BlobClient

from src.recommender import METHODS, Recommender


app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)


@lru_cache(maxsize=1)
def get_model():
    if local_path := os.getenv("MODEL_PATH"):
        return Recommender.load(local_path)

    with ManagedIdentityCredential() as credential, BlobClient(
        account_url=os.environ["BLOB_ACCOUNT_URL"],
        container_name=os.environ["BLOB_CONTAINER"],
        blob_name=os.environ["BLOB_MODEL_NAME"],
        credential=credential,
    ) as blob, TemporaryFile() as file:
        blob.download_blob().readinto(file)
        file.seek(0)
        return Recommender.load(file)


def json_response(data, status=200):
    return func.HttpResponse(
        json.dumps(data, ensure_ascii=False), status_code=status, mimetype="application/json", charset="utf-8"
    )


def parse_id(value):
    number = int(value)
    if not 0 <= number <= 2_147_483_647:
        raise ValueError
    return number


@app.route(route="recommend", methods=["GET"])
def recommend(req: func.HttpRequest) -> func.HttpResponse:
    try:
        user_id = parse_id(req.params.get("user_id", ""))
        method = req.params.get("method")
        if method is not None and method not in METHODS:
            return json_response({"error": "Méthode inconnue."}, 400)
        period = req.params.get("period", "latest")
        if period not in ("latest", "last_reads"):
            return json_response({"error": "Période inconnue."}, 400)
        raw_seeds = req.params.get("seed_articles")
        seeds = None if raw_seeds is None else [parse_id(value) for value in raw_seeds.split(",") if value]
        if seeds is not None and len(seeds) > 10:
            return json_response({"error": "Dix préférences maximum."}, 400)
    except ValueError:
        return json_response({"error": "Identifiant utilisateur ou article invalide."}, 400)

    try:
        model = get_model()
    except Exception:
        logging.exception("Chargement du modèle impossible")
        return json_response({"error": "Le modèle est indisponible."}, 503)

    at_time = model.reference_time if period == "latest" else model.cutoff - 1
    try:
        result = model.recommend(user_id, method, at_time, seeds)
    except ValueError as error:
        return json_response({"error": str(error)}, 400)
    if len(result["article_ids"]) != 5:
        return json_response({"error": "Moins de cinq articles disponibles et non lus."}, 422)
    return json_response(result)


@app.route(route="options", methods=["GET"])
def options(req: func.HttpRequest) -> func.HttpResponse:
    try:
        return json_response(get_model().interface_options())
    except Exception:
        logging.exception("Options du modèle indisponibles")
        return json_response({"error": "Le modèle est indisponible."}, 503)
