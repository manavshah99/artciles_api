from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator

from app.models.article import ArticleStatus


class ArticleCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    company_name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Name of the company (required, non-empty).",
    )
    title: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Article title (required, non-empty).",
    )
    url: HttpUrl = Field(
        ...,
        description="Unique valid HTTP/HTTPS URL for the article.",
    )
    content: str = Field(
        ...,
        min_length=1,
        max_length=256,
        description="Article content (required, max 256 characters).",
    )
    status: ArticleStatus = Field(
        default=ArticleStatus.PENDING,
        description="Article status: pending, processing, completed, or failed.",
    )
    category: str | None = Field(
        default=None,
        max_length=100,
        description="Optional article category.",
    )
    summary: str | None = Field(
        default=None,
        description="Optional article summary.",
    )

    @field_validator("url")
    @classmethod
    def validate_url_length(cls, value: HttpUrl) -> HttpUrl:
        if len(str(value)) > 2048:
            raise ValueError("URL must not exceed 2048 characters.")
        return value

    @field_validator("category", "summary", mode="before")
    @classmethod
    def empty_string_to_none(cls, value: str | None) -> str | None:
        if isinstance(value, str) and not value.strip():
            return None
        return value


class ArticleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_name: str
    title: str
    url: str
    content: str
    status: ArticleStatus
    category: str | None
    summary: str | None
    created_at: datetime


class PaginatedArticleResponse(BaseModel):
    total: int
    page: int
    page_size: int
    total_pages: int
    items: list[ArticleResponse]


class ErrorDetail(BaseModel):
    field: str
    message: str


class ErrorResponse(BaseModel):
    error: str
    message: str
    details: list[ErrorDetail] | None = None