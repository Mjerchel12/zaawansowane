import csv
import sys
from pathlib import Path

from sqlalchemy import insert, select

from database import SessionLocal, init_db
from models import Base, Link, Movie, Rating, Tag

DATA_DIR = Path(__file__).resolve().parent / "data"
BATCH = 10_000


def _bulk(db, model, rows):
    for i in range(0, len(rows), BATCH):
        db.execute(insert(model), rows[i : i + BATCH])


def _rows(filename, mapper):
    with open(DATA_DIR / filename, encoding="utf-8") as f:
        return [mapper(r) for r in csv.DictReader(f)]


def seed(force: bool = False) -> None:
    init_db()
    db = SessionLocal()
    try:
        if force:
            Base.metadata.drop_all(bind=db.get_bind())
            Base.metadata.create_all(bind=db.get_bind())
        elif db.execute(select(Movie).limit(1)).first():
            print("Baza już ma dane — pomijam (użyj --force aby przeładować)")
            return

        print("Ładuję movies…")
        _bulk(db, Movie, _rows("movies.csv", lambda r: {
            "movie_id": int(r["movieId"]),
            "title": r["title"],
            "genres": r["genres"],
        }))

        print("Ładuję links…")
        _bulk(db, Link, _rows("links.csv", lambda r: {
            "movie_id": int(r["movieId"]),
            "imdb_id": int(r["imdbId"]) if r["imdbId"] else None,
            "tmdb_id": int(r["tmdbId"]) if r["tmdbId"] else None,
        }))

        print("Ładuję ratings…")
        _bulk(db, Rating, _rows("ratings.csv", lambda r: {
            "user_id": int(r["userId"]),
            "movie_id": int(r["movieId"]),
            "rating": float(r["rating"]),
            "timestamp": int(r["timestamp"]),
        }))

        print("Ładuję tags…")
        _bulk(db, Tag, _rows("tags.csv", lambda r: {
            "user_id": int(r["userId"]),
            "movie_id": int(r["movieId"]),
            "tag": r["tag"],
            "timestamp": int(r["timestamp"]),
        }))

        db.commit()
        print("Gotowe ✓")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed(force="--force" in sys.argv)