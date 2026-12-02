from datetime import datetime, timezone
import json
from pathlib import Path

from src.data import ROOT, load_data, prepare_catalog, time_periods
from src.evaluate import choose_method, compare_period
from src.recommender import METHODS
from src.train import fit_models


def comparative_examples(model, validation_cases):
    example = max(
        validation_cases,
        key=lambda case: case["collaborative"]["distinct_categories"] - case["content"]["distinct_categories"],
    )
    concentration = {"user_id": example["user_id"]}
    for method in METHODS:
        concentration[f"{method}_categories"] = example[method]["categories"]

    cold_article = None
    for case in validation_cases:
        target = case["target_id"]
        if case["target_new"] and case["content"]["hit"] and not case["collaborative"]["hit"]:
            cold_article = {
                "user_id": case["user_id"], "article_id": target,
                "content_articles": case["content"]["article_ids"],
                "collaborative_articles": case["collaborative"]["article_ids"],
                "content_rank": case["content"]["article_ids"].index(target) + 1,
            }
            break

    new_user = int(model.data["user_ids"].max()) + 1
    seed = int(model.data["last_articles"][-1, 0])
    return {
        "concentration": concentration,
        "new_article": cold_article,
        "new_user": {
            "preferred_article": seed,
            "without_preference": {
                method: model.recommend(new_user, method)["fallback_count"] for method in METHODS
            },
            "with_preference": {
                method: model.recommend(new_user, method, seed_articles=[seed])["fallback_count"]
                for method in METHODS
            },
        },
    }


def save_results(output_dir, model, reports, scenarios):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    model.selected_method = reports["decision"]["selected_method"]
    model.save(output_dir / "recommender.npz")
    metrics = {
        "trained_at": datetime.now(timezone.utc).isoformat(),
        **reports,
    }
    for name, value in (("metrics.json", metrics), ("scenarios.json", scenarios)):
        (output_dir / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return metrics


def run_experiment(data_dir=ROOT / "data/brut", output_dir=ROOT / "models", max_cases=2000, sample=False):
    clicks, metadata, embeddings, quality = load_data(data_dir, sample)
    periods = time_periods(clicks)
    catalog, _ = prepare_catalog(metadata, embeddings, clicks, periods["validation_start"])
    validation, cases = compare_period(clicks, catalog, periods["validation_start"], periods["test_start"], max_cases)
    decision = choose_method(validation)
    test, _ = compare_period(clicks, catalog, periods["test_start"], periods["end"], max_cases)
    model = fit_models(clicks, catalog)
    reports = {"data_quality": quality, "periods": periods, "validation": validation, "test": test, "decision": decision}
    return save_results(output_dir, model, reports, comparative_examples(model, cases))
