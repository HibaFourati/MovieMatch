from pathlib import Path

import pandas as pd


# Retrouver automatiquement la racine du projet MovieMatch
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "raw"

MOVIES_FILE = DATA_DIR / "movies.csv"
RATINGS_FILE = DATA_DIR / "ratings.csv"
TAGS_FILE = DATA_DIR / "tags.csv"
LINKS_FILE = DATA_DIR / "links.csv"


def verify_files() -> None:
    """Vérifie que tous les fichiers MovieLens sont disponibles."""

    required_files = [
        MOVIES_FILE,
        RATINGS_FILE,
        TAGS_FILE,
        LINKS_FILE,
    ]

    missing_files = [file for file in required_files if not file.exists()]

    if missing_files:
        missing_names = ", ".join(file.name for file in missing_files)
        raise FileNotFoundError(
            f"Fichiers MovieLens introuvables : {missing_names}\n"
            f"Place-les dans le dossier : {DATA_DIR}"
        )


def main() -> None:
    verify_files()

    # Chargement des fichiers MovieLens
    movies = pd.read_csv(MOVIES_FILE)
    ratings = pd.read_csv(RATINGS_FILE)
    tags = pd.read_csv(TAGS_FILE)
    links = pd.read_csv(LINKS_FILE)

    print("=" * 60)
    print("EXPLORATION DU DATASET MOVIELENS")
    print("=" * 60)

    print("\n1. TAILLE DES TABLES")
    print(f"Films             : {len(movies):,}")
    print(f"Notes             : {len(ratings):,}")
    print(f"Utilisateurs      : {ratings['userId'].nunique():,}")
    print(f"Tags              : {len(tags):,}")
    print(f"Liens externes    : {len(links):,}")

    print("\n2. COLONNES DISPONIBLES")
    print(f"movies.csv  : {list(movies.columns)}")
    print(f"ratings.csv : {list(ratings.columns)}")
    print(f"tags.csv    : {list(tags.columns)}")
    print(f"links.csv   : {list(links.columns)}")

    print("\n3. EXEMPLES DE FILMS")
    print(movies.head().to_string(index=False))

    print("\n4. QUALITÉ DES DONNÉES")
    print(f"Films dupliqués        : {movies['movieId'].duplicated().sum()}")
    print(f"Notes dupliquées       : {ratings.duplicated().sum()}")
    print(f"Valeurs manquantes films : {movies.isna().sum().sum()}")
    print(f"Valeurs manquantes notes : {ratings.isna().sum().sum()}")

    print("\n5. STATISTIQUES DES NOTES")
    print(ratings["rating"].describe().round(2).to_string())

    genre_counts = (
        movies["genres"]
        .str.split("|", regex=False)
        .explode()
        .value_counts()
    )

    print("\n6. GENRES LES PLUS PRÉSENTS")
    print(genre_counts.head(10).to_string())

    most_rated = (
        ratings.groupby("movieId")
        .size()
        .reset_index(name="ratingCount")
        .merge(movies, on="movieId", how="left")
        .sort_values("ratingCount", ascending=False)
        .head(10)
    )

    print("\n7. FILMS LES PLUS NOTÉS")
    print(
        most_rated[["title", "ratingCount"]]
        .to_string(index=False)
    )

    print("\nExploration terminée avec succès.")


if __name__ == "__main__":
    main()