import math
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.article import ArticleStatus
from app.schemas.article import (
    ArticleCreate,
    ArticleResponse,
    ErrorResponse,
    PaginatedArticleResponse,
)
from app.services import article_service

router = APIRouter(prefix="/articles", tags=["Articles"])


@router.post(
    "/articles/{id}",
    response_model=ArticleResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        status.HTTP_409_CONFLICT: {
            "model": ErrorResponse,
            "description": "Article with this URL already exists",
        },
        status.HTTP_422_UNPROCESSABLE_ENTITY: {
            "model": ErrorResponse,
            "description": "Request validation failed",
        },
        status.HTTP_500_INTERNAL_SERVER_ERROR: {
            "model": ErrorResponse,
            "description": "Internal server or database error",
        },
    },
)
def create_article(
    payload: ArticleCreate,
    db: Session = Depends(get_db),
):
    return article_service.create_article(db=db, article_in=payload)


@router.get(
    "/",
    response_model=PaginatedArticleResponse,
    status_code=status.HTTP_200_OK,
    responses={
        status.HTTP_422_UNPROCESSABLE_ENTITY: {
            "model": ErrorResponse,
            "description": "Invalid query parameter",
        },
        status.HTTP_500_INTERNAL_SERVER_ERROR: {
            "model": ErrorResponse,
            "description": "Internal server or database error",
        },
    },
)
def list_articles(
    page: int = Query(1, ge=1, description="Page number (must be >= 1)"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page (1 to 100)"),
    company_name: str | None = Query(
        None,
        min_length=1,
        max_length=255,
        description="Optional partial match filter by company name",
    ),
    article_status: ArticleStatus | None = Query(
        None,
        alias="status",
        description="Optional filter by status (pending, processing, completed, failed)",
    ),
    db: Session = Depends(get_db),
):
    total, items = article_service.get_articles(
        db=db,
        page=page,
        page_size=page_size,
        company_name=company_name,
        article_status=article_status,
    )
    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return PaginatedArticleResponse(
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        items=items,
    )