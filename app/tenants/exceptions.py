class TenantError(Exception):
    """Base exception for tenant-related errors"""

    pass


class DomainExistsError(TenantError):
    """Raised when trying to create a tenant with an existing domain"""

    pass


class SubdomainExistsError(TenantError):
    """Raised when trying to create a tenant with an existing subdomain"""

    pass


class InvalidSubdomainError(TenantError):
    """Raised when the subdomain format is invalid"""

    pass


class TenantNotFoundError(TenantError):
    """Raised when a tenant is not found"""

    pass


class ThemeNotFoundError(TenantError):
    """Raised when a theme is not found"""

    pass


class PageNotFoundError(TenantError):
    """Raised when a page is not found"""

    pass


class UnauthorizedTenantAccessError(TenantError):
    """Raised when a user tries to access a tenant they don't have permissions for"""

    pass


class TemplateNotFoundError(Exception):
    """Raised when a template is not found"""

    pass
