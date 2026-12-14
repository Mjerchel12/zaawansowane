import csv
from pathlib import Path

from sqlalchemy import insert, select

from .database import SessionLocal, init_db
from .models import Link, Movie, Rating, Tag

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
BATCH_SIZE = 10_000


def _bulk_insert(db, model, rows: list[dict]) -> None:
    """Wstawia wiersze porcjami (ważne dla dużego ratings.csv)."""
    for i in range(0, len(rows), BATCH_SIZE):
        db.execute(insert(model), rows[i : i + BATCH_SIZE])


def _load_movies() -> list[dict]:
    with open(DATA_DIR / "movies.csv", encoding="utf-8") as f:
        return [
            {"movie_id": int(r["movieId"]), "title": r["title"], "genres": r["genres"]}
            for r in csv.DictReader(f)
        ]


def _load_links() -> list[dict]:
    with open(DATA_DIR / "links.csv", encoding="utf-8") as f:
        return [
            {
                "movie_id": int(r["movieId"]),
                "imdb_id": int(r["imdbId"]) if r["imdbId"] else None,
                "tmdb_id": int(r["tmdbId"]) if r["tmdbId"] else None,
            }
            for r in csv.DictReader(f)
        ]


def _load_ratings() -> list[dict]:
    with open(DATA_DIR / "ratings.csv", encoding="utf-8") as f:
        return [
            {
                "user_id": int(r["userId"]),
                "movie_id": int(r["movieId"]),
                "rating": float(r["rating"]),
                "timestamp": int(r["timestamp"]),
            }
            for r in csv.DictReader(f)
        ]


def _load_tags() -> list[dict]:
    with open(DATA_DIR / "tags.csv", encoding="utf-8") as f:
        return [
            {
                "user_id": int(r["userId"]),
                "movie_id": int(r["movieId"]),
                "tag": r["tag"],
                "timestamp": int(r["timestamp"]),
            }
            for r in csv.DictReader(f)
        ]


def seed(force: bool = False) -> None:
    """Ładuje dane z CSV do SQLite. Idempotentne – chyba że force=True."""
    init_db()
    db = SessionLocal()
    try:
        already = db.execute(select(Movie).limit(1)).first()
        if already and not force:
            print("Baza już zawiera dane – pomijam. Użyj force=True, aby przeładować.")
            return

        if force:
            print("Czyszczę tabele…")
            from .models import Base
            Base.metadata.drop_all(bind=db.get_bind())
            Base.metadata.create_all(bind=db.get_bind())

        print("Ładuję movies…")
        _bulk_insert(db, Movie, _load_movies())

        print("Ładuję links…")
        _bulk_insert(db, Link, _load_links())

        print("Ładuję ratings…")
        _bulk_insert(db, Rating, _load_ratings())

        print("Ładuję tags…")
        _bulk_insert(db, Tag, _load_tags())

        db.commit()
        print("Gotowe ✓")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()