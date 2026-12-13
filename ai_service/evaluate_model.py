from pathlib import Path

import pandas as pd
from sentence_transformers import SentenceTransformer


# Chemin du catalogue enrichi MovieMatch
ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "processed" / "movies_enriched_with_synopsis.csv"

MODEL_NAME = "intfloat/multilingual-e5-small"

def main():
    if not CATALOG.exists():
        raise FileNotFoundError(f"Catalogue introuvable : {CATALOG}")

    movies = pd.read_csv(
        CATALOG,
        usecols=["title", "genres", "overview"],
    )

    movies["overview"] = movies["overview"].fillna("").astype(str).str.strip()
    movies = movies[movies["overview"] != ""].copy()

    if movies.empty:
        raise ValueError("Aucun synopsis disponible dans le catalogue.")

    print(f"Films utilisés pour le test : {len(movies)}")
    print(f"Chargement du modèle : {MODEL_NAME}")

    model = SentenceTransformer(MODEL_NAME, device="cpu")

    description = (
        "Je recherche un film de science-fiction à dimension psychologique" 
        "dans lequel les personnages explorent des rêves" 
        "manipulent leur perception de la réalité ou évoluent dans des univers mentaux complexes" 
        "J'apprécie les intrigues non linéaires, les réalités imbriquées, les mystères et les retournements de situation. "
    )

    query_embedding = model.encode(
        [f"query: {description}"],
        normalize_embeddings=True,
    )

    movies["genres"] = (
        movies["genres"]
        .fillna("")
        .astype(str)
        .str.replace("|", ", ", regex=False)
    )

    passages = [
        (
            f"passage: Title: {row.title}. "
            f"Genres: {row.genres}. "
            f"Synopsis: {row.overview}"
        )
        for row in movies.itertuples(index=False)
    ]

    movie_embeddings = model.encode(
        passages,
        batch_size=16,
        show_progress_bar=True,
        normalize_embeddings=True,
    )

    # Les vecteurs étant normalisés, le produit scalaire
    # correspond à la similarité cosinus.
    scores = query_embedding @ movie_embeddings.T
    movies["semantic_score"] = scores[0]
    targets = movies[
        movies["title"].str.contains(
            r"Inception|Interstellar|Shutter Island",
            case=False,
            na=False,
        )
    ].copy()

    # Calculer le rang sur TOUS les films
    movies["rank"] = (
        movies["semantic_score"]
        .rank(ascending=False, method="min")
        .astype(int)
    )

    targets = movies[
        movies["title"].str.contains(
            r"Inception|Interstellar|Shutter Island",
            case=False,
            na=False,
        )
    ].copy()

    print("\nCLASSEMENT GLOBAL DES FILMS CIBLES\n")

    print(
        targets.sort_values("rank")[
            ["title", "genres", "semantic_score", "rank"]
        ].to_string(index=False)
    )

    results = movies.sort_values(
        "semantic_score", ascending=False
    ).head(10)

    print("\nTOP 10 DES FILMS LES PLUS PROCHES DE LA DESCRIPTION\n")

    for _, movie in results.iterrows():
        print(
            f"{movie['title']} : "
            f"{movie['semantic_score']:.4f}"
        )


if __name__ == "__main__":
    main()
