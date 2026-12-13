import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from ai_service.app import app


class FakeModel:
    def encode(self, queries, **kwargs):
        return np.array(
            [[1.0, 0.0] for _ in queries],
            dtype=np.float32,
        )


@pytest.fixture
def client(monkeypatch):
    catalog = pd.DataFrame(
        {
            "movieId": [1, 2, 3],
            "title": ["Movie A", "Movie B", "Movie C"],
            "genres": ["Action", "Comedy", "Action"],
            "rating_mean": [4.0, 4.0, 4.0],
            "rating_count": [100, 50, 2],
            "quality": [0.8, 0.8, 0.8],
            "popularity": [0.5, 0.5, 0.5],
        }
    )

    embeddings = np.array(
        [
            [1.0, 0.0],
            [0.6, 0.8],
            [1.0, 0.0],
        ],
        dtype=np.float32,
    )

    monkeypatch.setattr(app.state, "catalog", catalog, raising=False)
    monkeypatch.setattr(app.state, "embeddings", embeddings, raising=False)
    monkeypatch.setattr(app.state, "model", FakeModel(), raising=False)

    return TestClient(app)


@pytest.fixture
def payload():
    return {
        "members": [
            {"name": "Alice", "description": "Action movie"},
            {"name": "Bob", "description": "Adventure movie"},
        ],
        "number_of_results": 10,
        "minimum_ratings": 10,
    }


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["movies_loaded"] == 3


def test_recommendation_ranking(client, payload):
    response = client.post("/recommendations/group", json=payload)
    assert response.status_code == 200

    movies = response.json()["recommendations"]
    assert movies[0]["movieId"] == 1
    assert movies[1]["movieId"] == 2


def test_group_score(client, payload):
    response = client.post("/recommendations/group", json=payload)
    movie = response.json()["recommendations"][0]

    expected = (0.90 * 1.0 + 0.07 * 0.8 + 0.03 * 0.5) * 100

    assert movie["group_match_percentage"] == pytest.approx(round(expected, 1))
    assert movie["preference_Alice"] == 100
    assert movie["preference_Bob"] == 100


def test_minimum_ratings_filter(client, payload):
    response = client.post("/recommendations/group", json=payload)
    movies = response.json()["recommendations"]

    assert all(movie["rating_count"] >= 10 for movie in movies)
    assert 3 not in [movie["movieId"] for movie in movies]


def test_result_limit(client, payload):
    payload["number_of_results"] = 1

    response = client.post("/recommendations/group", json=payload)

    assert response.status_code == 200
    assert response.json()["recommendation_count"] == 1


def test_duplicate_member_names(client, payload):
    payload["members"][1]["name"] = "alice"

    response = client.post("/recommendations/group", json=payload)

    assert response.status_code == 400


def test_single_member_rejected(client, payload):
    payload["members"] = payload["members"][:1]

    response = client.post("/recommendations/group", json=payload)

    assert response.status_code == 422


def test_empty_description_rejected(client, payload):
    payload["members"][0]["description"] = "   "

    response = client.post("/recommendations/group", json=payload)

    assert response.status_code == 422


def test_invalid_result_limit(client, payload):
    payload["number_of_results"] = 0

    response = client.post("/recommendations/group", json=payload)

    assert response.status_code == 422


def test_empty_results(client, payload):
    payload["minimum_ratings"] = 1000

    response = client.post("/recommendations/group", json=payload)

    assert response.status_code == 200
    assert response.json()["recommendation_count"] == 0
    assert response.json()["recommendations"] == []
