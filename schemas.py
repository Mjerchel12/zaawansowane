from typing import List, Optional

from pydantic import BaseModel, Field


# ---------- MOVIES ----------
class MovieCreate(BaseModel):
    movie_id: Optional[int] = None
    title: str
    genres: List[str] = Field(default_factory=list)


class MovieUpdate(BaseModel):
    title: Optional[str] = None
    genres: Optional[List[str]] = None


# ---------- LINKS ----------
class LinkCreate(BaseModel):
    movie_id: int
    imdb_id: Optional[int] = None
    tmdb_id: Optional[int] = None


class LinkUpdate(BaseModel):
    imdb_id: Optional[int] = None
    tmdb_id: Optional[int] = None


# ---------- RATINGS ----------
class RatingCreate(BaseModel):
    user_id: int
    movie_id: int
    rating: float
    timestamp: Optional[int] = None


class RatingUpdate(BaseModel):
    rating: float


# ---------- TAGS ----------
class TagCreate(BaseModel):
    user_id: int
    movie_id: int
    tag: str
    timestamp: Optional[int] = None


class TagUpdate(BaseModel):
    tag: Optional[str] = None
    timestamp: Optional[int] = None


# ---------- USERS / AUTH ----------
class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6)


class UserOut(BaseModel):
    id: int
    username: str
    is_active: bool

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"