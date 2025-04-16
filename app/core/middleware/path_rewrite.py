from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware


class SubdomainPathRewriteMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Check if request is from a subdomain
        subdomain = getattr(request.state, "subdomain", None)

        # Skip rewriting for Swagger docs and other API paths
        if (
            request.url.path.startswith("/docs")
            or request.url.path.startswith("/openapi.json")
            or request.url.path.startswith("/redoc")
        ):
            return await call_next(request)

        if subdomain and (
            request.url.path == "/"
            or (
                request.url.path.startswith("/")
                and not request.url.path.startswith("/api/")
            )
        ):
            # Clone the scope to avoid modifying the original
            scope = dict(request.scope)

            # Rewrite the path to prepend /api/sites
            original_path = scope["path"]
            if original_path == "/":
                scope["path"] = "/api/sites"
            else:
                scope["path"] = f"/api/sites{original_path}"

            print(f"Rewriting path: {original_path} → {scope['path']}")

            # Update the request's scope with the new path
            request.scope["path"] = scope["path"]

            # Continue with the modified request
            return await call_next(request)

        # Regular request processing for non-subdomain requests
        return await call_next(request)
