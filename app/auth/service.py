from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
import random

from app.users.models import User
from app.auth.jwt import create_access_token, create_refresh_token, decode_token
from app.auth.password import verify_password, get_password_hash
from app.auth.config import auth_config

# authenticate user
async def authenticate_user(session: AsyncSession, email: str, password: str) -> User:
    """Authenticate a user by email and password"""
    query = select(User).where(User.email == email)
    result = await session.execute(query)
    user = result.scalar_one_or_none()

    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Error_Code_{SQ-003}",  # Invalid authentication credentials
            headers={"WWW-Authenticate": "Bearer"}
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
            headers={"WWW-Authenticate": "Bearer"}
        )

    return user

async def generate_token(session: AsyncSession, user: User) -> dict:
    access_token = await create_access_token(session, subject=str(user.id))
    refresh_token = await create_refresh_token(session, subject=str(user.id))

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": auth_config.ACCESS_TOKEN_HEADERS
    }

async def register_new_user(session: AsyncSession, data: dict) -> User:
    query = select(User).where(
        (User.email == data["email"]) | (User.username == data["username"])
    )
    result = await session.execute(query)
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error_Code_{SQ-004)"
        )

    hashed_password = get_password_hash(data["password"])
    verification_token = ''.join(str(random.randint(0, 9)) for _ in range(6))

    user = User(
        email=data["email"],
        username=data["username"],
        password_hash=hashed_password,
        verification_token=verification_token
    )

    session.add(user)
    await session.commit()
    await session.refresh(user)

    return user


# TODO: Adding rate limiting for verification attempts
# TODO: Setting an expiration time for verification codes
async def verify_user(session: AsyncSession, email: str, verification_token: str):
    query = select(User).where(User.email == email)
    result = await session.execute(query)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Error_Code_{SQ-003}",  # Invalid authentication credentials
        )

    # Check verification token
    if user.verification_token != verification_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error_Code_{SQ-009}"    # Invalid verification token
        )

    # Mark user as verified
    user.is_verified = True
    user.verification_token = None
    session.add(user)
    await session.commit()

    return {"message": "Email verified successfully"}
