
from pydantic import BaseModel


class Photo(BaseModel):
    albumId: int
    id: int
    title: str
    url: str
    thumbnailUrl: str


class Photos(BaseModel):
    photos: list[Photo]