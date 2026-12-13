
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

MOVIES_FILE = PROJECT_ROOT / "data/raw/movies.csv"
LINKS_FILE = PROJECT_ROOT / "data/raw/links.csv"
TMDB_FILE = PROJECT_ROOT / "data/external/TMDB_movie_dataset_v11.csv"

OUTPUT_DIR = PROJECT_ROOT / "data/processed"
OUTPUT_FILE = OUTPUT_DIR / "movies_enriched.csv"

CHUNK_SIZE = 100_000


def main():
    for path in (MOVIES_FILE, LINKS_FILE, TMDB_FILE):
        if not path.exists():
            raise FileNotFoundError(f"Fichier introuvable : {path}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("1. Chargement de MovieLens...")

    movies = pd.read_csv(MOVIES_FILE)

    links = pd.read_csv(
        LINKS_FILE,
        usecols=["movieId", "tmdbId"],
    )

    links["tmdbId"] = pd.to_numeric(
        links["tmdbId"], errors="coerce"
    ).astype("Int64")

    movie_links = movies.merge(
        links,
        on="movieId",
        how="left",
        validate="one_to_one",
    )

    wanted_ids = set(
        movie_links["tmdbId"].dropna().astype(int)
    )

    print(f"Films MovieLens : {len(movie_links)}")
    print(f"Identifiants TMDB à rechercher : {len(wanted_ids)}")

    print("\n2. Recherche dans le dataset TMDB par morceaux...")

    matched_chunks = []

    for chunk_number, chunk in enumerate(
        pd.read_csv(
            TMDB_FILE,
            usecols=["id", "overview", "poster_path"],
            dtype={
                "overview": "string",
                "poster_path": "string",
            },
            chunksize=CHUNK_SIZE,
        ),
        start=1,
    ):
        chunk["id"] = pd.to_numeric(
            chunk["id"], errors="coerce"
        ).astype("Int64")

        matches = chunk[chunk["id"].isin(wanted_ids)]

        if not matches.empty:
            matched_chunks.append(matches)

        print(
            f"Bloc {chunk_number} traité - "
            f"{sum(len(item) for item in matched_chunks)} correspondances trouvées"
        )

    if not matched_chunks:
        raise RuntimeError("Aucune correspondance TMDB trouvée.")

    tmdb_movies = pd.concat(
        matched_chunks,
        ignore_index=True,
    )

    # Éviter les doublons d'identifiants TMDB.
    tmdb_movies = tmdb_movies.drop_duplicates(
        subset="id",
        keep="first",
    )

    tmdb_movies = tmdb_movies.rename(
        columns={"id": "tmdb_id_join"}
    )

    print("\n3. Fusion des deux datasets...")

    enriched = movie_links.merge(
        tmdb_movies,
        left_on="tmdbId",
        right_on="tmdb_id_join",
        how="left",
        indicator=True,
        validate="many_to_one",
    )

    matched_count = (enriched["_merge"] == "both").sum()

    enriched["overview"] = (
        enriched["overview"].fillna("").astype(str).str.strip()
    )

    enriched["poster_path"] = (
        enriched["poster_path"].fillna("").astype(str).str.strip()
    )

    synopsis_count = enriched["overview"].ne("").sum()
    poster_count = enriched["poster_path"].ne("").sum()

    both_count = (
        enriched["overview"].ne("")
        & enriched["poster_path"].ne("")
    ).sum()

    result = enriched[
        [
            "movieId",
            "title",
            "genres",
            "tmdbId",
            "overview",
            "poster_path",
        ]
    ].copy()

    print("\n4. Sauvegarde du dataset enrichi...")

    result.to_csv(OUTPUT_FILE, index=False)

    total = len(result)

    print("\n========== RÉSULTATS ==========")
    print(f"Films MovieLens : {total}")
    print(
        f"Correspondances TMDB : {matched_count} "
        f"({matched_count / total * 100:.2f} %)"
    )
    print(
        f"Films avec synopsis : {synopsis_count} "
        f"({synopsis_count / total * 100:.2f} %)"
    )
    print(
        f"Films avec affiche : {poster_count} "
        f"({poster_count / total * 100:.2f} %)"
    )
    print(
        f"Films avec synopsis ET affiche : {both_count} "
        f"({both_count / total * 100:.2f} %)"
    )
    print(f"\nFichier créé : {OUTPUT_FILE}")

    print("\nExemples :")
    print(
        result[
            ["movieId", "title", "overview", "poster_path"]
        ].head(5).to_string(index=False)
    )


if __name__ == "__main__":
    main()
