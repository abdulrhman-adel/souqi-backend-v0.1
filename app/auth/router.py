from typing import Any

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_active_verified_user
from app.auth.jwt import regenerate_token
from app.auth.service import (
    authenticate_user,
    generate_token,
    register_new_user,
    resend_verification_token,
    verify_user,
)
from app.core.db.session import get_db
from app.core.errors import get_auth_responses
from app.users.schemas import (
    RefreshTokenRequest,
    ResendVerificationTokenRequest,
    Token,
    TokenWithUserData,
    UserCreate,
    UserLogin,
    UserResponse,
    VerificationTokenRequest,
)

auth_router = APIRouter(prefix="/auth", tags=["Auth"])


@auth_router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    responses=get_auth_responses(["email_exists", "invalid_data"]),
)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    """
    Register a new user with email, username and password.

    A verification token will be sent to the user's email.
    The user must verify their email before being able to log in.
    """
    return await register_new_user(
        db,
        {
            "email": user_in.email,
            "first_name": user_in.first_name,
            "last_name": user_in.last_name,
            "password": user_in.password,
        },
    )


@auth_router.post(
    "/login",
    response_model=TokenWithUserData,
    summary="Login with user credentials",
    responses=get_auth_responses(
        ["invalid_credentials", "unverified_user", "inactive_user"]
    ),
)
async def login(form_data: UserLogin, db: AsyncSession = Depends(get_db)):
    """
    Authenticate a user using email and password.

    Returns access_token and refresh_token when successful.
    """
    user = await authenticate_user(db, form_data.email, form_data.password)
    tokens = await generate_token(db, user, form_data.remember)

    return {
        **tokens,
        "id": user.id,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": user.email,
        "is_active": user.is_active,
        "is_verified": user.is_verified,
    }


@auth_router.post(
    "/verify/me",
    summary="verify users token",
    responses=get_auth_responses(["invalid_token", "user_not_found"]),
)
async def verify_me(current_user: Any = Depends(get_current_active_verified_user)):
    """
    Check the status of a user using their email.
    """
    return status.HTTP_200_OK


@auth_router.post(
    "/refresh",
    response_model=Token,
    summary="Refresh access token",
    responses=get_auth_responses(["invalid_token", "expired_token", "user_not_found"]),
)
async def refresh_token(
    request: RefreshTokenRequest, db: AsyncSession = Depends(get_db)
):
    """
    Refresh authentication tokens using a valid refresh token.

    Returns a new access token and refresh token pair.
    """
    return await regenerate_token(db, request.refresh_token)


@auth_router.post(
    "/verify",
    response_model=Token,
    status_code=status.HTTP_200_OK,
    summary="Verify user email",
    responses=get_auth_responses(
        [
            "invalid_token",
            "already_verified",
            "expired_token",
            "user_not_found",
            "rate_limited",
        ]
    ),
)
async def verify_email(
    request: VerificationTokenRequest, db: AsyncSession = Depends(get_db)
):
    """
    Verify a user's email using the token sent during registration.

    Rate limited to prevent brute force attempts.
    """
    return await verify_user(db, request.email, request.verification_token)


@auth_router.post(
    "/verification/resend",
    status_code=status.HTTP_201_CREATED,
    summary="Resend verification token",
    responses=get_auth_responses(
        ["already_verified", "user_not_found", "rate_limited", "cooldown_period"]
    ),
)
async def resend_verification(
    request: ResendVerificationTokenRequest, db: AsyncSession = Depends(get_db)
):
    """
    Resend verification token to a user's email.

    Rate limited to 5 attempts per hour with a cooldown between requests.
    """
    return await resend_verification_token(db, request.email)


@auth_router.get(
    "/error-codes",
    summary="Authentication Error Codes Reference",
    description="Reference for all authentication error codes used in the API",
    include_in_schema=True,
)
async def error_codes_reference():
    """Returns a reference of all error codes used in the authentication system."""
    from app.core.errors import get_error_codes_docs

    return get_error_codes_docs()
