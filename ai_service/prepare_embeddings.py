from pathlib import Path

import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parents[1]

MOVIES_FILE = ROOT / "data/processed/movies_enriched_with_synopsis.csv"
RATINGS_FILE = ROOT / "data/raw/ratings.csv"

ARTIFACTS = ROOT / "ai_service/artifacts"
EMBEDDINGS_FILE = ARTIFACTS / "movie_embeddings.npy"
CATALOG_FILE = ARTIFACTS / "movie_catalog.csv"

MODEL_NAME = "intfloat/multilingual-e5-small"


def main():
    if not MOVIES_FILE.exists() or not RATINGS_FILE.exists():
        raise FileNotFoundError("Fichiers MovieLens introuvables.")

    ARTIFACTS.mkdir(parents=True, exist_ok=True)

    print("Chargement du catalogue...")
    movies = pd.read_csv(MOVIES_FILE)
    ratings = pd.read_csv(RATINGS_FILE)

    movies["overview"] = movies["overview"].fillna("").astype(str).str.strip()
    movies["genres"] = movies["genres"].fillna("").astype(str)
    movies["title"] = movies["title"].fillna("").astype(str)

    # Ne conserver que les films possédant un synopsis.
    movies = movies[movies["overview"] != ""].copy()

    print(f"Films avec synopsis : {len(movies)}")

    # Reprendre les statistiques du moteur V1.
    global_mean = ratings["rating"].mean()

    statistics = (
        ratings.groupby("movieId")["rating"]
        .agg(rating_mean="mean", rating_count="count")
        .reset_index()
    )

    movies = movies.merge(statistics, on="movieId", how="left")

    movies["rating_mean"] = movies["rating_mean"].fillna(global_mean)
    movies["rating_count"] = movies["rating_count"].fillna(0)

    minimum_votes = 10
    count = movies["rating_count"]
    average = movies["rating_mean"]

    movies["weighted_rating"] = (
        (count / (count + minimum_votes)) * average
        + (minimum_votes / (count + minimum_votes)) * global_mean
    )

    max_count = movies["rating_count"].max()

    if max_count > 0:
        maximum_log = np.log1p(max_count)
        movies["popularity"] = np.log1p(count) / maximum_log
    else:
        movies["popularity"] = 0.0

    movies["quality"] = movies["weighted_rating"] / 5

    # Créer les passages enrichis pour E5.
    passages = [
        (
            f"passage: Title: {row.title}. "
            f"Genres: {row.genres.replace('|', ', ')}. "
            f"Synopsis: {row.overview}"
        )
        for row in movies.itertuples(index=False)
    ]

    print(f"Chargement du modèle : {MODEL_NAME}")
    model = SentenceTransformer(MODEL_NAME, device="cpu")

    print("Calcul des embeddings du catalogue...")
    embeddings = model.encode(
        passages,
        batch_size=16,
        show_progress_bar=True,
        normalize_embeddings=True,
        convert_to_numpy=True,
    )

    np.save(EMBEDDINGS_FILE, embeddings.astype(np.float32))
    movies.to_csv(CATALOG_FILE, index=False)

    print("\nPréparation terminée.")
    print("Nombre de films :", len(movies))
    print("Dimensions :", embeddings.shape)
    print("Embeddings :", EMBEDDINGS_FILE)
    print("Catalogue :", CATALOG_FILE)


if __name__ == "__main__":
    main()
