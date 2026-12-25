import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import get_db
from main import app
from models import Base, Link, Movie, Rating, Tag

# Baza in-memory (współdzielona między wątkami)
engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ---------- Fixtury danych ----------
@pytest.fixture
def sample_movie(db_session) -> Movie:
    m = Movie(movie_id=1, title="Test Movie", genres="Action|Comedy")
    db_session.add(m)
    db_session.commit()
    db_session.refresh(m)
    return m


@pytest.fixture
def sample_link(db_session, sample_movie) -> Link:
    l = Link(movie_id=sample_movie.movie_id, imdb_id=123456, tmdb_id=654321)
    db_session.add(l)
    db_session.commit()
    db_session.refresh(l)
    return l


@pytest.fixture
def sample_rating(db_session, sample_movie) -> Rating:
    r = Rating(user_id=10, movie_id=sample_movie.movie_id, rating=4.5, timestamp=1700000000)
    db_session.add(r)
    db_session.commit()
    db_session.refresh(r)
    return r


@pytest.fixture
def sample_tag(db_session, sample_movie) -> Tag:
    t = Tag(user_id=10, movie_id=sample_movie.movie_id, tag="funny", timestamp=1700000000)
    db_session.add(t)
    db_session.commit()
    db_session.refresh(t)
    return t


# ---------- Fixtura uwierzytelniająca ----------
@pytest.fixture
def auth_headers(client):
    """Rejestruje i loguje użytkownika testowego — zwraca nagłówki Authorization."""
    client.post("/register", json={"username": "tester", "password": "secret123"})
    resp = client.post(
        "/token",
        data={"username": "tester", "password": "secret123"},
    )
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}