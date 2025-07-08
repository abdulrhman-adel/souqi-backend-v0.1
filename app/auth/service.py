import random
from datetime import datetime, timedelta

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.config import auth_config
from app.auth.jwt import create_access_token, create_refresh_token
from app.auth.password import get_password_hash, verify_password
from app.users.models import User


# authenticate user
async def authenticate_user(session: AsyncSession, email: str, password: str) -> User:
    """Authenticate a user by email and password"""
    query = select(User).where(User.email == email)
    result = await session.execute(query)
    user = result.scalar_one_or_none()

    if (
        not user
        or len(password) < 8
        or not verify_password(password, user.password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Error_Code_{SQ-003}",  # Invalid authentication credentials
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Error_Code_{SQ-002}",  # Inactive user
        )

    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Error_Code_{SQ-001}",  # Un verified user
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


async def generate_token(session: AsyncSession, user: User, refresh=False) -> dict:
    access_token = await create_access_token(session, subject=str(user.id))

    response = {
        "access_token": access_token,
        "token_type": auth_config.ACCESS_TOKEN_HEADERS,
    }

    if refresh:
        refresh_token = await create_refresh_token(session, subject=str(user.id))
        response["refresh_token"] = refresh_token

    return response


async def register_new_user(session: AsyncSession, data: dict) -> User:
    if len(data["password"]) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Error_Code_{SQ-003}"
        )

    query = select(User).where((User.email == data["email"]))
    result = await session.execute(query)
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Error_Code_{SQ-004}"
        )

    hashed_password = get_password_hash(data["password"])
    verification_token = "".join(str(random.randint(0, 9)) for _ in range(6))
    expiration_time = datetime.utcnow() + timedelta(
        minutes=auth_config.VERIFICATION_TOKEN_EXPIRE_MINUTES
    )

    user = User(
        email=data["email"],
        first_name=data["first_name"],
        last_name=data["last_name"],
        password_hash=hashed_password,
        verification_token=verification_token,
        verification_token_expires_at=expiration_time,
        verification_attempts=0,
    )

    session.add(user)
    await session.commit()
    await session.refresh(user)

    return user


async def verify_user(session: AsyncSession, email: str, verification_token: str):
    query = select(User).where(User.email == email)
    result = await session.execute(query)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Error_Code_{SQ-003}",  # Invalid authentication credentials
        )

    if user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error_Code_{SQ-012}",  # User already verified
        )

    # Update verification attempts
    user.verification_attempts += 1
    user.last_verification_attempt = datetime.utcnow()

    # Rate limiting
    max_attempts = auth_config.VERIFICATION_TOKEN_MAX_ATTEMPTS
    cooldown_period = timedelta(minutes=auth_config.VERIFICATION_TOKEN_COOLDOWN_PERIOD)

    # Check if user has exceeded max attempts within the cooldown period
    if (
        user.verification_attempts > max_attempts
        and user.last_verification_attempt
        and user.last_verification_attempt > datetime.utcnow() - cooldown_period
    ):
        await session.commit()
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Error_Code_{SQ-010}",  # Too many verification attempts
        )

    # Check if token expired
    if (
        user.verification_token_expires_at
        and user.verification_token_expires_at < datetime.utcnow()
    ):
        await session.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error_Code_{SQ-011}",  # Verification token expired
        )

    # Check verification token
    if user.verification_token != verification_token:
        await session.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error_Code_{SQ-009}",  # Invalid verification token
        )

    # Mark user as verified
    user.is_verified = True
    user.verification_token = None
    user.verification_token_expires_at = None
    user.verification_attempts = 0

    await session.commit()

    return await generate_token(session, user)


async def resend_verification_token(session: AsyncSession, email: str):
    query = select(User).where(User.email == email)
    result = await session.execute(query)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Error_Code_{SQ-003}",  # Invalid authentication credentials
        )

    if user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error_Code_{SQ-012}",  # User already verified
        )

    # Check cooldown period
    cooldown = timedelta(minutes=auth_config.VERIFICATION_TOKEN_COOLDOWN_PERIOD)

    if (
        user.last_verification_attempt
        and user.last_verification_attempt > datetime.utcnow() - cooldown
    ):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Error_Code_{SQ-013}",  # Please wait before requesting another code
        )

    verification_token = "".join(str(random.randint(0, 9)) for _ in range(6))
    expiration_time = datetime.utcnow() + timedelta(
        minutes=auth_config.VERIFICATION_TOKEN_EXPIRE_MINUTES
    )

    user.verification_token = verification_token
    user.verification_token_expires_at = expiration_time
    user.last_verification_attempt = datetime.utcnow()

    await session.commit()

    return {"message": "Verification token resent successfully"}


async def check_user_status(session: AsyncSession, email: str):
    query = select(User).where(User.email == email)
    result = await session.execute(query)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Error_Code_{SQ-003}",  # Invalid authentication credentials
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Error_Code_{SQ-002}",  # Inactive user
        )

    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Error_Code_{SQ-001}",  # Un verified user
            headers={"WWW-Authenticate": "Bearer"},
        )

    return status.HTTP_200_OK
