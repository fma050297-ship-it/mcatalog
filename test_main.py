import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base
from main import app, get_db

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to Movie Catalog API!"}


def test_create_and_get_movie():
    movie_data = {
        "title": "Матрица",
        "director": "Лана и Лилли Вачовски",
        "release_year": 1999,
        "genre": "Фантастика",
        "rating": 8.7,
    }
    response = client.post("/movies", json=movie_data)
    assert response.status_code == 201
    created = response.json()
    assert created["title"] == "Матрица"
    assert "id" in created

    movie_id = created["id"]
    get_resp = client.get(f"/movies/{movie_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["director"] == "Лана и Лилли Вачовски"


def test_get_movies_list_and_filter():
    client.post(
        "/movies",
        json={
            "title": "Интерстеллар",
            "director": "Кристофер Нолан",
            "release_year": 2014,
            "genre": "Фантастика",
            "rating": 8.6,
        },
    )
    client.post(
        "/movies",
        json={
            "title": "Крестный отец",
            "director": "Фрэнсис Форд Коппола",
            "release_year": 1972,
            "genre": "Драма",
            "rating": 9.2,
        },
    )

    response = client.get("/movies")
    assert response.status_code == 200
    assert len(response.json()) == 2

    filtered = client.get("/movies?genre=Драма")
    assert filtered.status_code == 200
    assert len(filtered.json()) == 1
    assert filtered.json()[0]["title"] == "Крестный отец"


def test_update_movie():
    create_resp = client.post(
        "/movies",
        json={
            "title": "Начало",
            "director": "Кристофер Нолан",
            "release_year": 2010,
            "genre": "Фантастика",
            "rating": 8.5,
        },
    )
    movie_id = create_resp.json()["id"]

    updated_data = {
        "title": "Начало",
        "director": "Кристофер Нолан",
        "release_year": 2010,
        "genre": "Триллер",
        "rating": 9.0,
    }
    update_resp = client.put(f"/movies/{movie_id}", json=updated_data)
    assert update_resp.status_code == 200
    assert update_resp.json()["genre"] == "Триллер"
    assert update_resp.json()["rating"] == 9.0


def test_delete_movie():
    create_resp = client.post(
        "/movies",
        json={
            "title": "Терминатор",
            "director": "Джеймс Кэмерон",
            "release_year": 1984,
            "genre": "Боевик",
            "rating": 8.1,
        },
    )
    movie_id = create_resp.json()["id"]

    delete_resp = client.delete(f"/movies/{movie_id}")
    assert delete_resp.status_code == 204

    get_resp = client.get(f"/movies/{movie_id}")
    assert get_resp.status_code == 404


def test_movie_not_found():
    assert client.get("/movies/999").status_code == 404
    assert client.delete("/movies/999").status_code == 404
