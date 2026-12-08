import json
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.group_recommender import GroupMovieRecommender
from backend.recommender import MovieRecommender


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "raw"


app = FastAPI(
    title="MovieMatch API",
    description="API de recommandation de films pour les groupes.",
    version="0.2.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        *[o for o in os.getenv("ALLOWED_ORIGINS", "").split(",") if o],
    ],
    allow_origin_regex=r"https://.*\.app\.github\.dev",
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class MemberPreferences(BaseModel):
    name: str
    preferred_genres: list[str] = Field(min_length=1)


class GroupRecommendationRequest(BaseModel):
    members: list[MemberPreferences] = Field(min_length=2)
    number_of_results: int = Field(default=10, ge=1, le=50)


individual_recommender = MovieRecommender(
    movies_file=DATA_DIR / "movies.csv",
    ratings_file=DATA_DIR / "ratings.csv",
)

group_recommender = GroupMovieRecommender(
    recommender=individual_recommender
)


@app.get("/")
def root() -> dict[str, str]:
    return {
        "message": "Bienvenue sur MovieMatch API",
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "MovieMatch API",
    }


@app.get("/genres")
def genres() -> dict[str, list[str]]:
    return {
        "genres": individual_recommender.available_genres(),
    }


@app.post("/recommendations/group")
def recommend_for_group(
    request: GroupRecommendationRequest,
) -> dict[str, object]:
    members = {
        member.name: member.preferred_genres
        for member in request.members
    }

    if len(members) != len(request.members):
        raise HTTPException(
            status_code=400,
            detail="Chaque membre doit avoir un nom différent.",
        )

    try:
        recommendations = group_recommender.recommend(
            members=members,
            number_of_results=request.number_of_results,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    recommendation_list = json.loads(
        recommendations.to_json(orient="records")
    )

    return {
        "members": list(members.keys()),
        "recommendation_count": len(recommendation_list),
        "recommendations": recommendation_list,
    }