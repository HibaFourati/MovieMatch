
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = PROJECT_ROOT / "data/processed/movies_enriched.csv"
OUTPUT_FILE = (
    PROJECT_ROOT
    / "data/processed/movies_enriched_with_synopsis.csv"
)


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(INPUT_FILE)

    df = pd.read_csv(
        INPUT_FILE,
        dtype={"overview": "string"},
    )

    initial_count = len(df)

    # Supprimer les films sans synopsis ou avec un synopsis vide.
    df["overview"] = df["overview"].fillna("").str.strip()

    df = df[df["overview"].ne("")].copy()

    removed_count = initial_count - len(df)

    df.to_csv(OUTPUT_FILE, index=False)

    missing_posters = df["poster_path"].fillna("").str.strip().eq("").sum()

    print("========== FILTRAGE TERMINÉ ==========")
    print(f"Films initiaux : {initial_count}")
    print(f"Films supprimés : {removed_count}")
    print(f"Films conservés : {len(df)}")
    print(f"Films sans affiche : {missing_posters}")
    print(f"Fichier créé : {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
