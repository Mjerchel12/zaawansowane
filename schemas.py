from typing import List, Optional

from pydantic import BaseModel, Field


class MovieCreate(BaseModel):
    movie_id: Optional[int] = None
    title: str
    genres: List[str] = Field(default_factory=list)


class MovieUpdate(BaseModel):
    title: Optional[str] = None
    genres: Optional[List[str]] = None


class LinkCreate(BaseModel):
    movie_id: int
    imdb_id: Optional[int] = None
    tmdb_id: Optional[int] = None


class LinkUpdate(BaseModel):
    imdb_id: Optional[int] = None
    tmdb_id: Optional[int] = None


class RatingCreate(BaseModel):
    user_id: int
    movie_id: int
    rating: float
    timestamp: Optional[int] = None


class RatingUpdate(BaseModel):
    rating: float


class TagCreate(BaseModel):
    user_id: int
    movie_id: int
    tag: str
    timestamp: Optional[int] = None


class TagUpdate(BaseModel):
    tag: Optional[str] = None
    timestamp: Optional[int] = None