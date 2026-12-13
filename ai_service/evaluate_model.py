import json
from pathlib import Path
from statistics import mean
from time import perf_counter

import httpx
import pandas as pd

API_URL = "http://127.0.0.1:8001"
ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "ai_service" / "evaluation_results.json"

SCENARIOS = [
    {
        "name": "Psychological science fiction",
        "descriptions": [
            "Un film de science-fiction sur les reves et la perception de la realite.",
            "Une intrigue complexe avec des realites imbriquees et des mysteres.",
        ],
        "expected": ["Inception (2010)", "Interstellar (2014)", "Shutter Island (2010)"],
    },
    {
        "name": "Romantic comedy",
        "descriptions": [
            "Une histoire romantique drole avec une fin heureuse.",
            "Une comedie romantique legere sur les relations amoureuses.",
        ],
        "expected": ["Notting Hill (1999)", "Pretty Woman (1990)", "Love Actually (2003)"],
    },
    {
        "name": "Horror and suspense",
        "descriptions": [
            "Un film terrifiant avec des phenomenes surnaturels.",
            "Une ambiance angoissante avec du suspense et des esprits.",
        ],
        "expected": ["The Conjuring (2013)", "Insidious (2010)", "The Sixth Sense (1999)"],
    },
    {
        "name": "Action and adventure",
        "descriptions": [
            "Une aventure spectaculaire avec des combats et des poursuites.",
            "Un voyage dangereux avec des heros courageux et beaucoup d'action.",
        ],
        "expected": [
            "Raiders of the Lost Ark (1981)",
            "Mad Max: Fury Road (2015)",
            "Gladiator (2000)",
        ],
    },
    {
        "name": "Divergent preferences",
        "descriptions": [
            "Une histoire d'amour emouvante.",
            "Un film avec de l'action et une grande aventure.",
            "Une histoire fantastique avec de l'humour.",
        ],
        "expected": [
            "The Princess Bride (1987)",
            "The Mask (1994)",
            "Romancing the Stone (1984)",
        ],
    },
]


EXPECTED_IDS = {
    "Psychological science fiction": [79132, 109487, 74458],
    "Romantic comedy": [2671, 597, 6942],
    "Horror and suspense": [103688, 85788, 2762],
    "Action and adventure": [1198, 122882, 3578],
    "Divergent preferences": [1197, 367, 2406],
}


def evaluate(client, scenario):
    members = [
        {"name": f"Member{i + 1}", "description": description}
        for i, description in enumerate(scenario["descriptions"])
    ]

    payload = {
        "members": members,
        "number_of_results": 10,
        "minimum_ratings": 10,
    }

    start = perf_counter()
    response = client.post("/recommendations/group", json=payload)
    elapsed = perf_counter() - start
    response.raise_for_status()

    recommendations = response.json()["recommendations"]

    catalog = pd.read_csv(ROOT / "ai_service" / "artifacts" / "movie_catalog.csv")
    eligible_ids = set(
        catalog.loc[catalog["rating_count"] >= payload["minimum_ratings"], "movieId"]
    )

    expected = set(EXPECTED_IDS[scenario["name"]])
    eligible = expected & eligible_ids
    returned = {movie["movieId"] for movie in recommendations}
    hits = eligible & returned

    if not eligible:
        raise ValueError("No eligible reference movies.")

    ranks = {
        movie["title"]: rank
        for rank, movie in enumerate(recommendations, start=1)
        if movie["movieId"] in eligible
    }

    result = {
        "scenario": scenario["name"],
        "expected_movies": scenario["expected"],
        "eligible_expected_ids": sorted(eligible),
        "excluded_expected_ids": sorted(expected - eligible),
        "recall_at_10": round(len(hits) / len(eligible), 4),
        "expected_movie_ranks_in_top_10": ranks,
        "response_time_seconds": round(elapsed, 4),
        "mean_group_score": round(
            mean(movie["group_match_percentage"] for movie in recommendations), 2
        ),
        "mean_least_satisfied_member_score": round(
            mean(
                min(movie[f"preference_{member['name']}"] for member in members)
                for movie in recommendations
            ),
            2,
        ),
        "recommendations": recommendations,
    }

    print(f"\n--- {scenario['name']} ---")
    print(f"Recall@10: {result['recall_at_10']:.2%}")
    print(f"Response time: {elapsed:.3f} s")
    print(f"Mean group score: {result['mean_group_score']}")
    print(f"Mean minimum score: {result['mean_least_satisfied_member_score']}")
    print(f"Expected movie ranks: {ranks}")

    for rank, movie in enumerate(recommendations, start=1):
        print(f"{rank}. {movie['title']}")

    return result


def main():
    with httpx.Client(base_url=API_URL, timeout=180) as client:
        health = client.get("/health")
        health.raise_for_status()
        print("AI service:", health.json())

        results = [evaluate(client, scenario) for scenario in SCENARIOS]

    OUTPUT.write_text(
        json.dumps(results, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("\n--- GLOBAL SUMMARY ---")
    print(f"Mean Recall@10: {mean(r['recall_at_10'] for r in results):.2%}")
    print(f"Mean response time: {mean(r['response_time_seconds'] for r in results):.3f} s")
    print(f"Results saved to: {OUTPUT}")


if __name__ == "__main__":
    main()
