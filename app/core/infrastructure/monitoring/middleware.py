import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from .datadog_client import DatadogClient


class MonitoringMiddleware(BaseHTTPMiddleware):
    """
    FastAPI middleware that captures request metrics and sends them to Datadog.
    Tracks request duration, count, and errors with detailed tags.
    """

    async def dispatch(self, request: Request, call_next):
        """
        Process the request and report metrics to Datadog.

        Args:
            request: The incoming FastAPI request
            call_next: The next middleware or endpoint handler

        Returns:
            Response from the next middleware or endpoint

        Raises:
            Exception: Re-raises any exception from downstream handlers
                       after logging the error metric
        """
        start_time = time.time()

        try:
            # Process the request through the rest of the middleware stack
            response = await call_next(request)
            process_time = time.time() - start_time

            # Record successful request metrics
            DatadogClient.timing(
                'web.request_duration',
                process_time * 1000,  # Convert to milliseconds
                tags=[
                    f"endpoint:{request.url.path}",
                    f"method:{request.method}"
                ]
            )

            DatadogClient.increment(
                'web.request_count',
                tags=[
                    f"endpoint:{request.url.path}",
                    f"method:{request.method}",
                    f"status_code:{response.status_code}"
                ]
            )

            return response
        except Exception as e:
            # Record error metrics and re-raise the exception
            process_time = time.time() - start_time
            DatadogClient.increment(
                'web.request_error',
                tags=[
                    f"endpoint:{request.url.path}",
                    f"method:{request.method}",
                    f"error:{type(e).__name__}"
                ]
            )
            raise