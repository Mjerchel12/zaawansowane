import time
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from database import get_db, init_db
from models import Link, Movie, Rating, Tag, User
from schemas import (
    LinkCreate,
    LinkUpdate,
    MovieCreate,
    MovieUpdate,
    RatingCreate,
    RatingUpdate,
    TagCreate,
    TagUpdate,
    Token,
    UserCreate,
    UserOut,
)
from security import (
    create_access_token,
    get_current_active_user,
    hash_password,
    verify_password,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="MovieLens API", lifespan=lifespan)


# ================================================================
# SERIALIZERY
# ================================================================
def serialize_movie(m: Movie) -> dict:
    return {
        "movieId": m.movie_id,
        "title": m.title,
        "genres": m.genres.split("|") if m.genres else [],
    }


def serialize_link(l: Link) -> dict:
    return {"movieId": l.movie_id, "imdbId": l.imdb_id, "tmdbId": l.tmdb_id}


def serialize_rating(r: Rating) -> dict:
    return {
        "userId": r.user_id,
        "movieId": r.movie_id,
        "rating": r.rating,
        "timestamp": r.timestamp,
    }


def serialize_tag(t: Tag) -> dict:
    return {
        "userId": t.user_id,
        "movieId": t.movie_id,
        "tag": t.tag,
        "timestamp": t.timestamp,
    }


# ================================================================
# AUTH — rejestracja i logowanie
# ================================================================
@app.post("/register", response_model=UserOut, status_code=201)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.username == payload.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already taken")

    user = User(
        username=payload.username,
        hashed_password=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/token", response_model=Token)
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}


# ================================================================
# READ — listy (publiczne)
# ================================================================
@app.get("/movies")
def list_movies(db: Session = Depends(get_db)):
    return [serialize_movie(m) for m in db.execute(select(Movie)).scalars().all()]


@app.get("/links")
def list_links(db: Session = Depends(get_db)):
    return [serialize_link(l) for l in db.execute(select(Link)).scalars().all()]


@app.get("/ratings")
def list_ratings(db: Session = Depends(get_db)):
    return [serialize_rating(r) for r in db.execute(select(Rating)).scalars().all()]


@app.get("/tags")
def list_tags(db: Session = Depends(get_db)):
    return [serialize_tag(t) for t in db.execute(select(Tag)).scalars().all()]


# ================================================================
# MOVIES — CRUD
# ================================================================
@app.post("/movies", status_code=201)
def create_movie(
    payload: MovieCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if payload.movie_id is None:
        max_id = db.execute(select(func.max(Movie.movie_id))).scalar() or 0
        movie_id = max_id + 1
    else:
        movie_id = payload.movie_id

    if db.get(Movie, movie_id):
        raise HTTPException(status_code=400, detail="Movie already exists")

    movie = Movie(
        movie_id=movie_id,
        title=payload.title,
        genres="|".join(payload.genres),
    )
    db.add(movie)
    db.commit()
    db.refresh(movie)
    return serialize_movie(movie)


@app.get("/movies/{movie_id}")
def read_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = db.get(Movie, movie_id)
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    return serialize_movie(movie)


@app.put("/movies/{movie_id}")
def update_movie(
    movie_id: int,
    payload: MovieUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    movie = db.get(Movie, movie_id)
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    if payload.title is not None:
        movie.title = payload.title
    if payload.genres is not None:
        movie.genres = "|".join(payload.genres)

    db.commit()
    db.refresh(movie)
    return serialize_movie(movie)


@app.delete("/movies/{movie_id}", status_code=204)
def delete_movie(
    movie_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    movie = db.get(Movie, movie_id)
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    db.delete(movie)
    db.commit()
    return Response(status_code=204)


# ================================================================
# LINKS — CRUD
# ================================================================
@app.post("/links", status_code=201)
def create_link(
    payload: LinkCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not db.get(Movie, payload.movie_id):
        raise HTTPException(status_code=400, detail="Movie does not exist")
    if db.get(Link, payload.movie_id):
        raise HTTPException(status_code=400, detail="Link already exists")

    link = Link(
        movie_id=payload.movie_id,
        imdb_id=payload.imdb_id,
        tmdb_id=payload.tmdb_id,
    )
    db.add(link)
    db.commit()
    db.refresh(link)
    return serialize_link(link)


@app.get("/links/{movie_id}")
def read_link(movie_id: int, db: Session = Depends(get_db)):
    link = db.get(Link, movie_id)
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")
    return serialize_link(link)


@app.put("/links/{movie_id}")
def update_link(
    movie_id: int,
    payload: LinkUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    link = db.get(Link, movie_id)
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")

    if payload.imdb_id is not None:
        link.imdb_id = payload.imdb_id
    if payload.tmdb_id is not None:
        link.tmdb_id = payload.tmdb_id

    db.commit()
    db.refresh(link)
    return serialize_link(link)


@app.delete("/links/{movie_id}", status_code=204)
def delete_link(
    movie_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    link = db.get(Link, movie_id)
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")
    db.delete(link)
    db.commit()
    return Response(status_code=204)


# ================================================================
# RATINGS — CRUD (klucz: user_id, movie_id, timestamp)
# ================================================================
@app.post("/ratings", status_code=201)
def create_rating(
    payload: RatingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not db.get(Movie, payload.movie_id):
        raise HTTPException(status_code=400, detail="Movie does not exist")

    ts = payload.timestamp if payload.timestamp is not None else int(time.time())
    key = (payload.user_id, payload.movie_id, ts)
    if db.get(Rating, key):
        raise HTTPException(status_code=400, detail="Rating already exists")

    rating = Rating(
        user_id=payload.user_id,
        movie_id=payload.movie_id,
        rating=payload.rating,
        timestamp=ts,
    )
    db.add(rating)
    db.commit()
    db.refresh(rating)
    return serialize_rating(rating)


@app.get("/ratings/{user_id}/{movie_id}/{timestamp}")
def read_rating(
    user_id: int,
    movie_id: int,
    timestamp: int,
    db: Session = Depends(get_db),
):
    r = db.get(Rating, (user_id, movie_id, timestamp))
    if not r:
        raise HTTPException(status_code=404, detail="Rating not found")
    return serialize_rating(r)


@app.put("/ratings/{user_id}/{movie_id}/{timestamp}")
def update_rating(
    user_id: int,
    movie_id: int,
    timestamp: int,
    payload: RatingUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    r = db.get(Rating, (user_id, movie_id, timestamp))
    if not r:
        raise HTTPException(status_code=404, detail="Rating not found")
    r.rating = payload.rating
    db.commit()
    db.refresh(r)
    return serialize_rating(r)


@app.delete("/ratings/{user_id}/{movie_id}/{timestamp}", status_code=204)
def delete_rating(
    user_id: int,
    movie_id: int,
    timestamp: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    r = db.get(Rating, (user_id, movie_id, timestamp))
    if not r:
        raise HTTPException(status_code=404, detail="Rating not found")
    db.delete(r)
    db.commit()
    return Response(status_code=204)


# ================================================================
# TAGS — CRUD (klucz: user_id, movie_id, tag, timestamp)
# ================================================================
@app.post("/tags", status_code=201)
def create_tag(
    payload: TagCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if not db.get(Movie, payload.movie_id):
        raise HTTPException(status_code=400, detail="Movie does not exist")

    ts = payload.timestamp if payload.timestamp is not None else int(time.time())
    key = (payload.user_id, payload.movie_id, payload.tag, ts)
    if db.get(Tag, key):
        raise HTTPException(status_code=400, detail="Tag already exists")

    tag = Tag(
        user_id=payload.user_id,
        movie_id=payload.movie_id,
        tag=payload.tag,
        timestamp=ts,
    )
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return serialize_tag(tag)


@app.get("/tags/{user_id}/{movie_id}/{tag}/{timestamp}")
def read_tag(
    user_id: int,
    movie_id: int,
    tag: str,
    timestamp: int,
    db: Session = Depends(get_db),
):
    t = db.get(Tag, (user_id, movie_id, tag, timestamp))
    if not t:
        raise HTTPException(status_code=404, detail="Tag not found")
    return serialize_tag(t)


@app.put("/tags/{user_id}/{movie_id}/{tag}/{timestamp}")
def update_tag(
    user_id: int,
    movie_id: int,
    tag: str,
    timestamp: int,
    payload: TagUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    t = db.get(Tag, (user_id, movie_id, tag, timestamp))
    if not t:
        raise HTTPException(status_code=404, detail="Tag not found")

    new_tag = payload.tag if payload.tag is not None else t.tag
    new_ts = payload.timestamp if payload.timestamp is not None else t.timestamp

    if new_tag != t.tag or new_ts != t.timestamp:
        new_key = (user_id, movie_id, new_tag, new_ts)
        if db.get(Tag, new_key):
            raise HTTPException(status_code=400, detail="Tag already exists")

        db.delete(t)
        new_record = Tag(
            user_id=user_id,
            movie_id=movie_id,
            tag=new_tag,
            timestamp=new_ts,
        )
        db.add(new_record)
        db.commit()
        db.refresh(new_record)
        return serialize_tag(new_record)

    db.commit()
    db.refresh(t)
    return serialize_tag(t)


@app.delete("/tags/{user_id}/{movie_id}/{tag}/{timestamp}", status_code=204)
def delete_tag(
    user_id: int,
    movie_id: int,
    tag: str,
    timestamp: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    t = db.get(Tag, (user_id, movie_id, tag, timestamp))
    if not t:
        raise HTTPException(status_code=404, detail="Tag not found")
    db.delete(t)
    db.commit()
    return Response(status_code=204)