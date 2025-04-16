from typing import Dict, List

# Centralized error code documentation
ERROR_CODES = {
    "SQ-001": "User email is not verified",
    "SQ-002": "User account is inactive",
    "SQ-003": "Invalid authentication credentials",
    "SQ-004": "Email already registered",
    "SQ-005": "User not found",
    "SQ-006": "Insufficient permissions",
    "SQ-007": "Invalid registration data",
    "SQ-008": "Refresh token expired",
    "SQ-009": "Invalid verification token",
    "SQ-010": "Too many verification attempts",
    "SQ-011": "Verification token expired",
    "SQ-012": "User already verified",
    "SQ-013": "Please wait before requesting another verification code",
    "SQ-101": "Domain already registered",
    "SQ-102": "Subdomain already registered",
    "SQ-103": "Invalid subdomain format",
    "SQ-104": "Theme not found",
    "SQ-105": "Page not found",
    "SQ-106": "Theme with this name already exists",
    "SQ-107": "Page with this slug already exists",
    "SQ-108": "Invalid slug format",
    "SQ-109": "Not authorized for this tenant",
    "SQ-110": "Tenant not found",
    "SQ-111": "Tenant name already exists",
    "SQ-112": "Tenant domain conflict",
    "SQ-113": "Tenant deletion blocked",
    "SQ-114": "Invalid tenant settings",
    "SQ-115": "Plan feature restriction",
    "SQ-116": "Site config not found",
    "SQ-117": "Missing subdomain",
    "SQ-118": "Base domain site access",
}

AUTH_RESPONSES = {
    "email_exists": {
        "status_code": 400,
        "description": "Email already exists",
        "example": {"detail": "Error_Code_{SQ-004}"},
    },
    "invalid_data": {
        "status_code": 400,
        "description": "Invalid data provided",
        "example": {"detail": "Error_Code_{SQ-007}"},
    },
    "invalid_credentials": {
        "status_code": 401,
        "description": "Invalid credentials",
        "example": {"detail": "Error_Code_{SQ-003}"},
    },
    "unverified_user": {
        "status_code": 401,
        "description": "User not verified",
        "example": {"detail": "Error_Code_{SQ-001}"},
    },
    "inactive_user": {
        "status_code": 401,
        "description": "User is inactive",
        "example": {"detail": "Error_Code_{SQ-002}"},
    },
    "invalid_token": {
        "status_code": 401,
        "description": "Invalid token",
        "example": {"detail": "Error_Code_{SQ-003}"},
    },
    "expired_token": {
        "status_code": 401,
        "description": "Token expired",
        "example": {"detail": "Error_Code_{SQ-008}"},
    },
    "user_not_found": {
        "status_code": 404,
        "description": "User not found",
        "example": {"detail": "Error_Code_{SQ-005}"},
    },
    "rate_limited": {
        "status_code": 429,
        "description": "Too many attempts",
        "example": {"detail": "Error_Code_{SQ-010}"},
    },
    "already_verified": {
        "status_code": 400,
        "description": "User already verified",
        "example": {"detail": "Error_Code_{SQ-012}"},
    },
    "cooldown_period": {
        "status_code": 429,
        "description": "Please wait before requesting another code",
        "example": {"detail": "Error_Code_{SQ-013}"},
    },
}


def get_auth_responses(error_keys: List[str]) -> Dict:
    """
    Generate structured responses for OpenAPI documentation based on error keys
    """
    responses = {}

    # Group responses by status code
    for key in error_keys:
        if key in AUTH_RESPONSES:
            response = AUTH_RESPONSES[key]
            status_code = response["status_code"]

            if status_code not in responses:
                responses[status_code] = {
                    "description": response["description"],
                    "content": {"application/json": {"examples": {}}},
                }

            # Add example to the appropriate status code
            responses[status_code]["content"]["application/json"]["examples"][key] = {
                "summary": response["description"],
                "value": response["example"],
            }

    return responses


# Create an endpoint to document all error codes
def get_error_codes_docs():
    """Returns documentation for all error codes used in the API"""
    return ERROR_CODES


TENANT_RESPONSES = {
    "domain_exists": {
        "status_code": 409,
        "description": "Domain already registered",
        "example": {"detail": "Error_Code_{SQ-101}"},
    },
    "subdomain_exists": {
        "status_code": 409,
        "description": "Subdomain already registered",
        "example": {"detail": "Error_Code_{SQ-102}"},
    },
    "invalid_subdomain": {
        "status_code": 422,
        "description": "Invalid subdomain format",
        "example": {"detail": "Error_Code_{SQ-103}"},
    },
    "theme_not_found": {
        "status_code": 404,
        "description": "Theme not found",
        "example": {"detail": "Error_Code_{SQ-104}"},
    },
    "page_not_found": {
        "status_code": 404,
        "description": "Page not found",
        "example": {"detail": "Error_Code_{SQ-105}"},
    },
    "theme_exists": {
        "status_code": 409,
        "description": "Theme already exists",
        "example": {"detail": "Error_Code_{SQ-106}"},
    },
    "slug_exists": {
        "status_code": 409,
        "description": "Page slug already exists",
        "example": {"detail": "Error_Code_{SQ-107}"},
    },
    "invalid_slug": {
        "status_code": 422,
        "description": "Invalid slug format",
        "example": {"detail": "Error_Code_{SQ-108}"},
    },
    "unauthorized_tenant": {
        "status_code": 403,
        "description": "Not authorized for this tenant",
        "example": {"detail": "Error_Code_{SQ-109}"},
    },
    "tenant_not_found": {
        "status_code": 404,
        "description": "Tenant not found",
        "example": {"detail": "Error_Code_{SQ-110}"},
    },
    "tenant_name_exists": {
        "status_code": 409,
        "description": "Tenant name already exists",
        "example": {"detail": "Error_Code_{SQ-111}"},
    },
    "tenant_domain_conflict": {
        "status_code": 409,
        "description": "Tenant domain conflict",
        "example": {"detail": "Error_Code_{SQ-112}"},
    },
    "tenant_deletion_blocked": {
        "status_code": 400,
        "description": "Cannot delete tenant with active users",
        "example": {"detail": "Error_Code_{SQ-113}"},
    },
    "invalid_tenant_settings": {
        "status_code": 422,
        "description": "Invalid tenant settings",
        "example": {"detail": "Error_Code_{SQ-114}"},
    },
    "plan_restriction": {
        "status_code": 403,
        "description": "Feature not available on this tenant plan",
        "example": {"detail": "Error_Code_{SQ-115}"},
    },
    "site_config_not_found": {
        "status_code": 404,
        "description": "Site configuration not found",
        "example": {"detail": "Error_Code_{SQ-116}"},
    },
    "missing_subdomain": {
        "status_code": 400,
        "description": "No subdomain provided",
        "example": {"detail": "Error_Code_{SQ-117}"},
    },
    "base_domain_site_access": {
        "status_code": 403,
        "description": "Site content must be accessed via tenant subdomain",
        "example": {"detail": "Error_Code_{SQ-118}"},
    },
}


# Add a function to generate tenant responses
def get_tenant_responses(error_keys: List[str]) -> Dict:
    """
    Generate structured responses for tenant endpoints
    """
    responses = {}

    # Group responses by status code
    for key in error_keys:
        if key in TENANT_RESPONSES:
            response = TENANT_RESPONSES[key]
            status_code = response["status_code"]

            if status_code not in responses:
                responses[status_code] = {
                    "description": response["description"],
                    "content": {"application/json": {"examples": {}}},
                }

            # Add example to the appropriate status code
            responses[status_code]["content"]["application/json"]["examples"][key] = {
                "summary": response["description"],
                "value": response["example"],
            }

    return responses
