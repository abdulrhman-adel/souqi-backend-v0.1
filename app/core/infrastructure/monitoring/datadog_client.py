from datadog import initialize, statsd
from app.core.infrastructure.config.settings import get_settings

settings = get_settings()

class DatadogClient:
    """
    Singleton client for Datadog metrics reporting.
    Lazy-initializes the connection when first used.
    """
    _initialized = False

    @classmethod
    def initialize(cls):
        """
        Initialize the Datadog client if not already done.
        Uses API and APP keys from settings.
        """
        if not cls._initialized:
            initialize(
                api_key=settings.DATADOG_API_KEY,
                app_key=settings.DATADOG_APP_KEY
            )
            cls._initialized = True

    @classmethod
    def timing(cls, metric: str, value: float, tags: list = None):
        """
        Report timing data to Datadog.

        Args:
            metric: Name of the metric to report
            value: Timing value in milliseconds
            tags: List of tags for metric segmentation
        """
        cls.initialize()
        statsd.timing(metric, value, tags=tags)

    @classmethod
    def increment(cls, metric: str, tags: list = None):
        """
        Increment a counter metric in Datadog.

        Args:
            metric: Name of the metric to increment
            tags: List of tags for metric segmentation
        """
        cls.initialize()
        statsd.increment(metric, tags=tags)