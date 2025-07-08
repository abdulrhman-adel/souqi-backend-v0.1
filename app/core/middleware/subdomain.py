import logging

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware


class SubdomainMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        host = request.headers.get("host", "")

        # Extract subdomain from host header
        subdomain = None
        if host:
            parts = host.split(".")
            # Handle cases like: test-tenant.localhost:8000 or test-tenant.example.com
            if len(parts) >= 2 and parts[0] != "www" and "localhost" in host:
                subdomain = parts[0]
                # Handle port if present
                if ":" in subdomain:
                    subdomain = subdomain.split(":")[0]

        # For debugging
        logging.debug(f"Extracted subdomain: {subdomain} from host: {host}")

        # Set subdomain in request state
        request.state.subdomain = subdomain
        return await call_next(request)
