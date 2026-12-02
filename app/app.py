import json
import os
from pathlib import Path
import sys

import pandas as pd
import requests
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.recommender import Recommender

MODEL_DIR = Path(os.getenv("MODEL_DIR", str(ROOT / "models")))
MODEL_PATH = MODEL_DIR / "recommender.npz"
FUNCTION_URL = os.getenv("AZURE_FUNCTION_URL", "").rstrip("/")
FUNCTION_KEY = os.getenv("AZURE_FUNCTION_KEY", "")

NAMES = {"content": "Contenu", "collaborative": "Collaboratif", "popular": "Popularité"}
SOURCES = {"personalized": "Personnalisé", "popularity": "Repli populaire", "freshness": "Repli récent"}
NEW_USER = "Nouvel utilisateur"


@st.cache_resource
def load_model(path, modified):
    return Recommender.load(path)


def get_json(url, key, route, params=None):
    try:
        response = requests.get(f"{url}/{route}", params=params, headers={"x-functions-key": key}, timeout=90)
        payload = response.json()
    except requests.RequestException as error:
        raise ValueError(f"Réponse indisponible pour la route {route}.") from error
    if not response.ok:
        raise ValueError(payload.get("error", f"Erreur HTTP {response.status_code}."))
    return payload


@st.cache_data(ttl=60)
def remote_options(url, key):
    return get_json(url, key, "options")


def recommendations(method):
    if FUNCTION_URL:
        params = {"user_id": user_id, "method": method, "period": period}
        if seeds:
            params["seed_articles"] = str(seeds[0])
        return get_json(FUNCTION_URL, FUNCTION_KEY, "recommend", params)
    return model.recommend(user_id, method, at_time, seeds)


def show_list(result):
    articles = result["articles"]
    if len(articles) != 5:
        raise ValueError("Le catalogue ne permet pas de proposer cinq articles.")
    rows = [
        {"Rang": rank, "Article": article["article_id"], "Catégorie": article["category_id"],
         "Origine": SOURCES[article["source"]]}
        for rank, article in enumerate(articles, start=1)
    ]
    st.dataframe(pd.DataFrame(rows), hide_index=True)


def show_evaluation():
    report = json.loads((MODEL_DIR / "metrics.json").read_text(encoding="utf-8"))
    examples = json.loads((MODEL_DIR / "scenarios.json").read_text(encoding="utf-8"))
    test = report["test"]
    st.write(f"Sur {test['cases']:,} cas de test, on compte les clics retrouvés dans les cinq suggestions.")
    rows = [
        {"Méthode": NAMES[method], "Clics dans le top 5": f"{score['hit_rate_at_5']:.2%}",
         "Catégories par liste": round(score["distinct_categories"], 2)}
        for method, score in test["methods"].items()
    ]
    st.table(pd.DataFrame(rows).set_index("Méthode"))
    st.write(report["decision"]["reason"])

    example = examples["concentration"]
    content = len(set(example["content_categories"]))
    cf = len(set(example["collaborative_categories"]))
    st.write(f"**Répétition des sujets.** Pour l’utilisateur {example['user_id']}, le contenu couvre "
             f"{content} catégories et le collaboratif {cf} sur cinq suggestions.")
    if cold := examples.get("new_article"):
        st.write(f"**Article sans clic.** Pour l’utilisateur {cold['user_id']}, l’article qu’il a ensuite lu "
                 f"({cold['article_id']}) arrive au rang {cold['content_rank']} "
                 "avec le contenu. Il est absent des cinq suggestions collaboratives.")


st.set_page_config(page_title="My Content")
st.title("My Content")
st.write("Obtenir cinq recommandations d’articles.")

try:
    if FUNCTION_URL:
        options = remote_options(FUNCTION_URL, FUNCTION_KEY)
    else:
        model = load_model(str(MODEL_PATH), MODEL_PATH.stat().st_mtime_ns)
        options = model.interface_options()
except (OSError, ValueError, KeyError) as error:
    st.error(f"Le modèle est indisponible. {error}")
    st.stop()

st.caption("Calcul par Azure Functions." if FUNCTION_URL else "Calcul local.")
replay = st.checkbox("Rejouer les dernières consultations")
period = "last_reads" if replay else "latest"
at_time = options["last_read_time"] if replay else options["reference_time"]
if not replay:
    st.caption("Le dernier événement du jeu sert d’aujourd’hui.")

user = st.selectbox("Utilisateur", [NEW_USER, *options["user_ids"]], index=1)
user_id = options["new_user_id"] if user == NEW_USER else int(user)
seeds = None
if user == NEW_USER:
    favorite = st.selectbox("Premier article apprécié", [None, *options["preference_articles"][period]],
                            format_func=lambda article: "Aucune préférence" if article is None else str(article))
    seeds = [] if favorite is None else [favorite]
    if not seeds:
        st.caption("Sans préférence, les deux méthodes proposent des articles populaires ou récents.")

compare = st.checkbox("Comparer les deux méthodes")
selected = options["selected_method"]
if st.button("Afficher cinq articles", type="primary"):
    methods = ("content", "collaborative") if compare else (selected,)
    for method in methods:
        st.subheader(NAMES[method])
        try:
            show_list(recommendations(method))
        except ValueError as error:
            st.error(str(error))

with st.expander("Résultats et exemples testés"):
    try:
        show_evaluation()
    except (OSError, ValueError, KeyError):
        st.caption("Le notebook génère les résultats de la comparaison.")
