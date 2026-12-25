import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import get_db
from main import app
from models import Base, Link, Movie, Rating, Tag

SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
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

@pytest.fixture
def sample_movie(db_session) -> Movie:
    movie = Movie(movie_id=1, title="Test Movie", genres="Action|Comedy")
    db_session.add(movie)
    db_session.commit()
    db_session.refresh(movie)
    return movie


@pytest.fixture
def sample_link(db_session, sample_movie) -> Link:
    link = Link(movie_id=sample_movie.movie_id, imdb_id=123456, tmdb_id=654321)
    db_session.add(link)
    db_session.commit()
    db_session.refresh(link)
    return link


@pytest.fixture
def sample_rating(db_session, sample_movie) -> Rating:
    rating = Rating(
        user_id=10,
        movie_id=sample_movie.movie_id,
        rating=4.5,
        timestamp=1700000000,
    )
    db_session.add(rating)
    db_session.commit()
    db_session.refresh(rating)
    return rating


@pytest.fixture
def sample_tag(db_session, sample_movie) -> Tag:
    tag = Tag(
        user_id=10,
        movie_id=sample_movie.movie_id,
        tag="funny",
        timestamp=1700000000,
    )
    db_session.add(tag)
    db_session.commit()
    db_session.refresh(tag)
    return tag