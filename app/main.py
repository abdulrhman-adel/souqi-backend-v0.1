from fastapi import Depends, FastAPI, Request
from fastapi.middleware import Middleware
from fastapi.middleware.cors import CORSMiddleware

from app.core.middleware import SQLAlchemyMiddleware
from app.core.config import settings


def make_middleware() -> list[Middleware]:
    middleware = [
        Middleware(
            CORSMiddleware,
            allow_origins=settings.CORS_ALLOW_ORIGINS,
            allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
            allow_methods=settings.CORS_ALLOW_METHODS,
            allow_headers=settings.CORS_ALLOW_HEADERS,
            expose_headers=settings.CORS_EXPOSE_HEADERS,
            max_age=settings.CORS_MAX_AGE,
        ),
        Middleware(SQLAlchemyMiddleware),
    ]
    return middleware


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    debug=settings.DEBUG,
    docs_url=None if settings.Environment == "production" else "/docs",
    redoc_url=None if settings.Environment == "production" else "/redoc",
    middleware=make_middleware()
)

@app.get("/", tags=["Health"])
async def health_check():
    return {"status": "healthy"}