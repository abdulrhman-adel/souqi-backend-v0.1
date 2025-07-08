from fastapi import FastAPI
from fastapi.middleware import Middleware
from fastapi.middleware.cors import CORSMiddleware

from app.auth.router import auth_router
from app.core.config import settings
from app.core.infrastructure.monitoring.middleware import MonitoringMiddleware
from app.core.middleware import SQLAlchemyMiddleware
from app.core.middleware.path_restriction import SitePathRestrictionMiddleware
from app.core.middleware.path_rewrite import SubdomainPathRewriteMiddleware
from app.core.middleware.subdomain import SubdomainMiddleware
from app.tenants.routers import router as tenant_router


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
        Middleware(MonitoringMiddleware),
        Middleware(SQLAlchemyMiddleware),
        Middleware(SubdomainMiddleware),
        Middleware(SubdomainPathRewriteMiddleware),
        Middleware(SitePathRestrictionMiddleware),
    ]
    return middleware


def init_routers(app_: FastAPI) -> None:
    app.include_router(auth_router)
    app.include_router(tenant_router)


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    debug=settings.DEBUG,
    docs_url=None if settings.Environment == "production" else "/docs",
    redoc_url=None if settings.Environment == "production" else "/redoc",
    middleware=make_middleware(),
)

init_routers(app)


@app.get("/", tags=["Health"])
async def health_check():
    return {"status": "healthy"}
