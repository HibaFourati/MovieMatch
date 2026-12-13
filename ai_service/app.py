from contextlib import asynccontextmanager
from pathlib import Path
import json

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator
from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parent
ARTIFACTS_DIR = BASE_DIR / "artifacts"

MODEL_NAME = "intfloat/multilingual-e5-small"
EMBEDDINGS_FILE = ARTIFACTS_DIR / "movie_embeddings.npy"
CATALOG_FILE = ARTIFACTS_DIR / "movie_catalog.csv"


class MemberDescription(BaseModel):
    name: str = Field(min_length=1, max_length=40)
    description: str = Field(min_length=1, max_length=1000)

    @field_validator("name", "description")
    @classmethod
    def clean_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Ce champ ne peut pas être vide.")
        return value


class GroupSemanticRequest(BaseModel):
    members: list[MemberDescription] = Field(min_length=2)
    number_of_results: int = Field(default=10, ge=1, le=50)
    minimum_ratings: int = Field(default=10, ge=0)


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not EMBEDDINGS_FILE.exists() or not CATALOG_FILE.exists():
        raise RuntimeError("Les fichiers du catalogue IA sont introuvables.")

    print("Chargement du catalogue et des embeddings...")

    catalog = pd.read_csv(CATALOG_FILE)
    embeddings = np.load(EMBEDDINGS_FILE).astype(np.float32)

    if len(catalog) != embeddings.shape[0]:
        raise RuntimeError("Le catalogue et les embeddings ne correspondent pas.")

    print("Chargement du modèle E5 sur CPU...")
    model = SentenceTransformer(MODEL_NAME, device="cpu")

    app.state.catalog = catalog
    app.state.embeddings = embeddings
    app.state.model = model

    print(f"Service IA prêt : {len(catalog)} films chargés.")

    yield


app = FastAPI(
    title="MovieMatch Semantic AI",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model": MODEL_NAME,
        "movies_loaded": len(app.state.catalog),
    }


@app.post("/recommendations/group")
def recommend_group(request: GroupSemanticRequest):
    try:
        names = [member.name.casefold() for member in request.members]

        if len(names) != len(set(names)):
            raise HTTPException(
                status_code=400,
                detail="Les noms des participants doivent être différents.",
            )

        # Transformer uniquement les nouvelles descriptions en embeddings.
        queries = [
            f"query: {member.description}"
            for member in request.members
        ]

        query_embeddings = app.state.model.encode(
            queries,
            batch_size=16,
            normalize_embeddings=True,
            convert_to_numpy=True,
        ).astype(np.float32)

        results = app.state.catalog.copy()
        movie_embeddings = app.state.embeddings
        member_columns = []

        # Similarité sémantique individuelle.
        for index, member in enumerate(request.members):
            column_name = f"preference_{member.name}"

            results[column_name] = (
                movie_embeddings @ query_embeddings[index]
            )

            member_columns.append(column_name)

        # Consensus du groupe : moyenne et membre le moins satisfait.
        results["average_preference"] = results[
            member_columns
        ].mean(axis=1)

        results["minimum_preference"] = results[
            member_columns
        ].min(axis=1)

        results["group_preference"] = (
            results["average_preference"] * 0.70
            + results["minimum_preference"] * 0.30
        )

        # Même formule de qualité et de popularité que le moteur V1.
        results["group_score"] = (
            results["group_preference"] * 0.75
            + results["quality"] * 0.15
            + results["popularity"] * 0.10
        )

        results = results[
            (results["rating_count"] >= request.minimum_ratings)
            & (results["group_preference"] > 0)
        ]

        results = results.sort_values(
            "group_score",
            ascending=False,
        ).head(request.number_of_results).copy()

        results["group_match_percentage"] = (
            results["group_score"] * 100
        ).round(1)

        for column_name in member_columns:
            results[column_name] = (
                results[column_name] * 100
            ).round(1)

        metadata_columns = [
            column
            for column in ("tmdbId", "overview", "poster_path")
            if column in results.columns
        ]

        selected_columns = [
            "movieId",
            "title",
            "genres",
            "rating_mean",
            "rating_count",
            "group_match_percentage",
            *member_columns,
            *metadata_columns,
        ]

        recommendations = json.loads(
            results[selected_columns].to_json(orient="records")
        )

        return {
            "members": [member.name for member in request.members],
            "recommendation_count": len(recommendations),
            "recommendations": recommendations,
        }

    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur du moteur sémantique : {error}",
        ) from error
