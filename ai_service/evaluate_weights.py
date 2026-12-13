import json
from pathlib import Path

import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

from ai_service.evaluate_model import SCENARIOS

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "ai_service" / "artifacts"
OUTPUT = ROOT / "ai_service" / "weight_comparison.json"

CONFIGS = {
    "A": (0.75, 0.15, 0.10),
    "B": (0.90, 0.07, 0.03),
    "C": (0.95, 0.04, 0.01),
    "D": (1.00, 0.00, 0.00),
}

EXPECTED_IDS = {
    "Psychological science fiction": [79132, 109487, 74458],
    "Romantic comedy": [2671, 597, 6942],
    "Horror and suspense": [103688, 85788, 2762],
    "Action and adventure": [1198, 122882, 3578],
    "Divergent preferences": [1197, 367, 2406],
    "Animated family movies": [1, 3114, 4886],
    "Crime and mafia": [858, 1221, 1213],
    "Virtual reality": [2571, 6365, 6934],
}

VALIDATION_SCENARIOS = [
    {
        "name": "Animated family movies",
        "descriptions": [
            "Un film animation amusant avec des personnages attachants.",
            "Une aventure familiale pleine de humour et de imagination.",
        ],
    },
    {
        "name": "Crime and mafia",
        "descriptions": [
            "Un film sur la mafia et le crime organise.",
            "Une histoire de gangsters avec des conflits de pouvoir.",
        ],
    },
    {
        "name": "Virtual reality",
        "descriptions": [
            "Un monde virtuel controle par des machines intelligentes.",
            "Des personnages qui decouvrent que leur realite est une simulation.",
        ],
    },
]


def main():
    catalog = pd.read_csv(ARTIFACTS / "movie_catalog.csv")
    embeddings = np.load(ARTIFACTS / "movie_embeddings.npy")
    model = SentenceTransformer(
        "intfloat/multilingual-e5-small",
        device="cpu",
    )

    eligible = catalog["rating_count"].to_numpy() >= 10
    eligible_ids = set(catalog.loc[eligible, "movieId"])
    quality = catalog["quality"].to_numpy()
    popularity = catalog["popularity"].to_numpy()

    results = []

    for split, scenarios in [
        ("development", SCENARIOS),
        ("validation", VALIDATION_SCENARIOS),
    ]:
        for scenario in scenarios:
            name = scenario["name"]
            expected = set(EXPECTED_IDS[name]) & eligible_ids

            if not expected:
                print(f"Skipped: {name}, no eligible targets")
                continue

            queries = ["query: " + description for description in scenario["descriptions"]]

            vectors = model.encode(
                queries,
                normalize_embeddings=True,
                convert_to_numpy=True,
            )

            similarities = embeddings @ vectors.T

            preference = 0.70 * similarities.mean(axis=1) + 0.30 * similarities.min(axis=1)

            print(f"\n--- {split}: {name} ---")

            for config, (w1, w2, w3) in CONFIGS.items():
                scores = w1 * preference + w2 * quality + w3 * popularity

                valid = eligible & (preference > 0)
                indices = np.flatnonzero(valid)
                indices = indices[np.argsort(-scores[indices])[:10]]
                top = catalog.iloc[indices]

                hits = expected & set(top["movieId"])
                recall = len(hits) / len(expected)

                results.append(
                    {
                        "split": split,
                        "scenario": name,
                        "configuration": config,
                        "weights": [w1, w2, w3],
                        "eligible_targets": sorted(expected),
                        "hits": sorted(hits),
                        "recall_at_10": recall,
                        "top_10": top["title"].tolist(),
                    }
                )

                print(f"Config {config}: Recall@10 = {recall:.2%}")
                print("Top 3:", " | ".join(top["title"].head(3)))

    print("\n--- FINAL COMPARISON ---")

    for split in ("development", "validation"):
        print(f"\n{split.upper()}")

        for config in CONFIGS:
            recalls = [
                row["recall_at_10"]
                for row in results
                if row["split"] == split and row["configuration"] == config
            ]

            if recalls:
                print(f"Config {config}: {np.mean(recalls):.2%}")

    OUTPUT.write_text(
        json.dumps(results, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"\nResults saved to: {OUTPUT}")


if __name__ == "__main__":
    main()
