from datetime import datetime
from pydantic import BaseModel, HttpUrl


class ShortenRequest(BaseModel):
    original_url: HttpUrl


class ShortenResponse(BaseModel):
    short_code: str
    original_url: HttpUrl
    short_url: str


class StatsResponse(BaseModel):
    short_code: str
    original_url: HttpUrl
    created_at: datetime
    total_clicks: int
