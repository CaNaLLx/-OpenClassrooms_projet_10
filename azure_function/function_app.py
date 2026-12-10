from functools import lru_cache
import json
import logging
import os
from tempfile import TemporaryFile

import azure.functions as func
from azure.identity import ManagedIdentityCredential
from azure.storage.blob import BlobClient

from src.recommender import Recommender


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


def error_response(message, status=400):
    return json_response({"error": message}, status)


def model_unavailable():
    logging.exception("Modèle indisponible")
    return error_response("Le modèle est indisponible.", 503)


@app.route(route="recommend", methods=["GET"])
def recommend(req: func.HttpRequest) -> func.HttpResponse:
    try:
        user_id = int(req.params.get("user_id", ""))
    except ValueError:
        return error_response("Identifiant utilisateur invalide.")
    if not 0 <= user_id <= 2_147_483_647:
        return error_response("Identifiant utilisateur invalide.")

    try:
        result = get_model().recommend(user_id)
    except Exception:
        return model_unavailable()

    if len(result["article_ids"]) != 5:
        return error_response("Moins de cinq articles disponibles et non lus.", 422)
    return json_response({"articles": result["articles"]})


@app.route(route="options", methods=["GET"])
def options(req: func.HttpRequest) -> func.HttpResponse:
    try:
        return json_response(get_model().interface_options())
    except Exception:
        return model_unavailable()
