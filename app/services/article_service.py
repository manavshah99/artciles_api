from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.article import Article, ArticleStatus
from app.schemas.article import ArticleCreate


def create_article(db: Session, article_in: ArticleCreate) -> Article:
    url_str = str(article_in.url)

    existing = db.scalar(select(Article).where(Article.url == url_str))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"An article with URL '{url_str}' already exists.",
        )

    article_data = article_in.model_dump()
    article_data["url"] = url_str
    db_article = Article(**article_data)

    db.add(db_article)
    try:
        db.commit()
        db.refresh(db_article)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"An article with URL '{url_str}' already exists.",
        )

    finally:
        db.close()
        
    return db_article['id']


def get_articles(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    company_name: str | None = None,
    article_status: ArticleStatus | None = None,
) -> tuple[int, list[Article]]:
    stmt = select(Article)

    if company_name:
        cleaned_name = company_name.strip()
        if cleaned_name:
            stmt = stmt.where(Article.company_name.ilike(f"%{cleaned_name}%"))

    if article_status:
        stmt = stmt.where(Article.status == article_status)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0

    offset = (page - 1) * page_size
    items = list(
        db.scalars(
            stmt.order_by(Article.created_at.desc()).offset(offset).limit(page_size)
        ).all()
    )
    return total, items