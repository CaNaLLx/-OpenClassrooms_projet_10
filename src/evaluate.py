from src.recommender import METHODS
from src.train import fit_models


def evaluation_events(clicks, start, end, max_cases=2000):
    if max_cases < 1:
        raise ValueError("Le nombre de cas doit être positif")
    known_users = clicks.loc[clicks.click_timestamp < start, "user_id"]
    first_clicks = clicks.drop_duplicates(["user_id", "click_article_id"])
    valid = first_clicks.click_timestamp.between(start, end - 1) & first_clicks.user_id.isin(known_users)
    events = first_clicks.loc[valid].drop_duplicates("user_id")
    if events.empty:
        raise ValueError("Aucun cas évaluable dans cette période")
    return events.sample(min(max_cases, len(events)), random_state=42).sort_values("user_id")


def compare_period(clicks, catalog, start, end, max_cases=2000):
    model = fit_models(clicks, catalog, start)
    events = evaluation_events(clicks, start, end, max_cases)
    cases = []
    counts = model.data["counts"]

    columns = ["user_id", "click_article_id", "click_timestamp"]
    for user_id, target, timestamp in events[columns].itertuples(index=False, name=None):
        target_row = model.article_positions([target])[0]
        case = {"user_id": int(user_id), "target_id": int(target), "target_new": counts[target_row] == 0}
        for method in (*METHODS, "popular"):
            result = model.recommend(user_id, method, timestamp)
            categories = [article["category_id"] for article in result["articles"]]
            case[method] = {
                "article_ids": result["article_ids"],
                "categories": categories,
                "hit": target in result["article_ids"],
                "distinct_categories": len(set(categories)),
                "new_personalized": sum(
                    article["training_readers"] == 0 and article["source"] == "personalized"
                    for article in result["articles"]
                ),
            }
        cases.append(case)

    scores = {}
    new_targets = [case for case in cases if case["target_new"]]
    for method in (*METHODS, "popular"):
        rows = [case[method] for case in cases]
        hits = sum(row["hit"] for row in rows)
        scores[method] = {
            "hits": hits,
            "hit_rate_at_5": hits / len(cases),
            "distinct_categories": sum(row["distinct_categories"] for row in rows) / len(cases),
            "personalized_new_article_share": sum(row["new_personalized"] for row in rows) / (5 * len(cases)),
            "new_targets_found": sum(case[method]["hit"] for case in new_targets),
        }
    return {"cases": len(cases), "new_targets": len(new_targets), "methods": scores}, cases


def choose_method(validation):
    scores = validation["methods"]
    best = max(METHODS, key=lambda method: scores[method]["hit_rate_at_5"])
    handles_new = scores["content"]["personalized_new_article_share"] > 0
    return {
        "selected_method": "content" if handles_new else best,
        "reason": (
            "Le contenu personnalise des articles avec un vecteur avant leur premier clic."
            if handles_new else "La validation retient la méthode qui retrouve le plus de clics."
        ),
    }
