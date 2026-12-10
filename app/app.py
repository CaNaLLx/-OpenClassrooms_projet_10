import os
from pathlib import Path
import sys

import requests
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.recommender import Recommender

MODEL_PATH = Path(os.getenv("MODEL_DIR", str(ROOT / "models"))) / "recommender.npz"
FUNCTION_URL = os.getenv("AZURE_FUNCTION_URL", "").rstrip("/")
FUNCTION_KEY = os.getenv("AZURE_FUNCTION_KEY", "")
NEW_USER = "Nouvel utilisateur"
SOURCES = {"personalized": "Personnalisé", "popularity": "Populaire", "freshness": "Récent"}
METHODS = {"content": "Contenu", "collaborative": "Collaboratif"}


@st.cache_resource
def load_model(path, modified):
    return Recommender.load(path)


def azure_request(url, key, route, params=None):
    response = requests.get(
        f"{url}/{route}", params=params, headers={"x-functions-key": key}, timeout=90,
    )
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=60)
def azure_options(url, key):
    return azure_request(url, key, "options")


st.set_page_config(page_title="My Content")
st.title("My Content")
st.write("Obtenir cinq recommandations d’articles.")

try:
    if FUNCTION_URL:
        options = azure_options(FUNCTION_URL, FUNCTION_KEY)
    else:
        model = load_model(str(MODEL_PATH), MODEL_PATH.stat().st_mtime_ns)
        options = model.interface_options()
except (OSError, ValueError, requests.RequestException):
    st.error("La liste des utilisateurs est indisponible.")
    st.stop()

st.caption("Calcul par Azure Functions." if FUNCTION_URL else "Calcul local.")
st.caption(f"Méthode retenue · {METHODS[options['selected_method']]}")
user = st.selectbox("Utilisateur", [*options["user_ids"], NEW_USER])

if st.button("Afficher cinq articles", type="primary"):
    user_id = options["new_user_id"] if user == NEW_USER else user
    try:
        if FUNCTION_URL:
            result = azure_request(FUNCTION_URL, FUNCTION_KEY, "recommend", {"user_id": user_id})
        else:
            result = model.recommend(user_id)
        articles = result["articles"]
        if len(articles) != 5:
            raise ValueError("Nombre de recommandations invalide")
    except (ValueError, requests.RequestException):
        st.error("Les recommandations sont indisponibles.")
    else:
        st.table([
            {"Rang": rank, "Article": article["article_id"], "Catégorie": article["category_id"],
             "Origine": SOURCES[article["source"]]}
            for rank, article in enumerate(articles, start=1)
        ])
