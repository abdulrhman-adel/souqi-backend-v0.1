from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse


class SitePathRestrictionMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Check if this is a base domain request to /api/sites
        subdomain = getattr(request.state, "subdomain", None)

        if not subdomain and request.url.path.startswith("/api/sites"):
            return JSONResponse(
                status_code=403,
                content={
                    "detail": "Site content must be accessed via tenant subdomain"
                },
            )

        # Process normal request
        return await call_next(request)
