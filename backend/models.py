from __future__ import annotations

import re
from datetime import datetime
from typing import Literal
from urllib.parse import unquote, urlsplit

from pydantic import BaseModel, Field, HttpUrl, field_validator

from backend.content_class import ContentClass


SortMode = Literal["relevance", "newest", "views", "rating", "longest", "shortest"]
MAX_SEARCH_OFFSET = 2_147_483_647
_VIDEO_PATH = re.compile(r"\.(?:mp4|m3u8|webm|mov|avi|wmv|flv)(?:/|$)", re.IGNORECASE)


class SearchItem(BaseModel):
    id: str
    provider: str
    title: str
    url: HttpUrl
    thumbnail: HttpUrl | None = None
    preview_url: HttpUrl | None = None
    duration_seconds: int | None = Field(default=None, ge=0)
    published_at: datetime | None = None
    views: int | None = Field(default=None, ge=0)
    rating_percent: float | None = Field(default=None, ge=0, le=100)
    rating_count: int | None = Field(default=None, ge=0)
    quality: str | None = None
    tags: list[str] = Field(default_factory=list)
    content_class: ContentClass = "unknown"
    studio: str | None = None
    age_check_status: Literal["required", "not_required", "unknown"] = "unknown"
    score: float = 0.0
    alternate_sources: list["SourceVariant"] = Field(default_factory=list)

    @field_validator("thumbnail", mode="before")
    @classmethod
    def reject_video_as_thumbnail(cls, value: object) -> object:
        if value and _VIDEO_PATH.search(unquote(urlsplit(str(value)).path)):
            return None
        return value

    @field_validator("published_at")
    @classmethod
    def require_timezone_aware_published_at(cls, value: datetime | None) -> datetime | None:
        if value is not None and (value.tzinfo is None or value.utcoffset() is None):
            raise ValueError("published_at must be timezone-aware")
        return value


class SourceVariant(BaseModel):
    provider: str
    url: HttpUrl
    quality: str | None = None


class SearchRequest(BaseModel):
    q: str = Field(default="", max_length=200)
    provider: str | None = None
    quality: str | None = None
    content_class: ContentClass | None = None
    age_check: Literal["required", "not_required", "unknown"] | None = None
    min_duration: int | None = Field(default=None, ge=0)
    max_duration: int | None = Field(default=None, ge=0)
    sort: SortMode = "relevance"
    offset: int = Field(default=0, ge=0, le=MAX_SEARCH_OFFSET)
    limit: int = Field(default=40, ge=1, le=100)
    exclude_ids: list[str] = Field(default_factory=list, max_length=800)


class SearchResponse(BaseModel):
    query: str
    total: int
    total_is_capped: bool = False
    offset: int
    limit: int
    has_more: bool
    providers: list[str]
    items: list[SearchItem]


class LiveRefreshRequest(BaseModel):
    q: str = Field(min_length=1, max_length=200)
    provider: str | None = None
    quality: str | None = None
    content_class: ContentClass | None = None
    age_check: Literal["required", "not_required", "unknown"] | None = None
    min_duration: int | None = Field(default=None, ge=0)
    max_duration: int | None = Field(default=None, ge=0)
    sort: SortMode = "relevance"
    page: int = Field(default=1, ge=1, le=5000)
    limit_per_provider: int = Field(default=24, ge=1, le=100)


class LiveProviderStatus(BaseModel):
    provider: str
    fetched: int
    total: int | None = None
    page: int
    elapsed_ms: int
    error: str | None = None


class LiveRefreshResponse(BaseModel):
    query: str
    cached_items: int
    indexed_items: int
    providers: list[LiveProviderStatus]
    items: list[SearchItem] = Field(default_factory=list)
