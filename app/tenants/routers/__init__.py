from fastapi import APIRouter
from .tenant_router import router as tenant_router
from .theme_router import router as theme_router
from .page_router import router as page_router
from .site_router import router as site_router

router = APIRouter(
    prefix="/api",
)

router.include_router(tenant_router)
router.include_router(theme_router)
router.include_router(page_router)
router.include_router(site_router)
