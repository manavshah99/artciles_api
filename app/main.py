from contextlib import asynccontextmanager
from fastapi import FastAPI, status

from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.db.database import Base, engine
from app.models import article  # noqa: F401 - registers Article model with Base
from app.router import articles


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    lifespan=lifespan,
)

register_exception_handlers(app)
app.include_router(articles.router)


@app.get("/", tags=["Health"], status_code=status.HTTP_200_OK)
def health_check():
    return {"status": "ok", "app": settings.app_name}