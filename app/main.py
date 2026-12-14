from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import get_db, init_db
from .models import Link, Movie, Rating, Tag


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Tabele tworzone przy starcie – bezpieczne, jeśli już istnieją
    init_db()
    yield


app = FastAPI(title="MovieLens API", lifespan=lifespan)


# ---------- Zadanie 1: hello world ----------
@app.get("/")
def hello_world():
    return {"hello": "world"}


# ---------- Zadanie 2: /movies ----------
@app.get("/movies")
def get_movies(db: Session = Depends(get_db)):
    movies = db.execute(select(Movie)).scalars().all()
    return [
        {"movieId": m.movie_id, "title": m.title, "genres": m.genres.split("|")}
        for m in movies
    ]


# ---------- Zadanie 4: /links ----------
@app.get("/links")
def get_links(db: Session = Depends(get_db)):
    links = db.execute(select(Link)).scalars().all()
    return [
        {"movieId": l.movie_id, "imdbId": l.imdb_id, "tmdbId": l.tmdb_id}
        for l in links
    ]


# ---------- Zadanie 4: /ratings ----------
@app.get("/ratings")
def get_ratings(db: Session = Depends(get_db)):
    ratings = db.execute(select(Rating)).scalars().all()
    return [
        {
            "userId": r.user_id,
            "movieId": r.movie_id,
            "rating": r.rating,
            "timestamp": r.timestamp,
        }
        for r in ratings
    ]


# ---------- Zadanie 4: /tags ----------
@app.get("/tags")
def get_tags(db: Session = Depends(get_db)):
    tags = db.execute(select(Tag)).scalars().all()
    return [
        {
            "userId": t.user_id,
            "movieId": t.movie_id,
            "tag": t.tag,
            "timestamp": t.timestamp,
        }
        for t in tags
    ]