from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from fastapi import HTTPException, status
from jose import jwt
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.config import auth_config
from app.users.models import User


async def create_access_token(
    session: AsyncSession, subject: str, expires_delta: Optional[timedelta] = None
) -> str:
    user = await session.get(User, str(subject))

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Error_Code_{SQ-007}",  # Invalid user id
            headers={"WWW-Authenticate": auth_config.ACCESS_TOKEN_HEADERS},
        )

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=auth_config.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    to_encode = {"exp": expire, "sub": str(subject), "type": "access"}
    encoded = jwt.encode(
        to_encode, auth_config.JWT_SECRET_KEY, algorithm=auth_config.JWT_ALGORITHM
    )

    return encoded


async def create_refresh_token(session: AsyncSession, subject: str) -> str:
    user = await session.get(User, str(subject))

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Error_Code_{SQ-007}",  # Invalid user id
            headers={"WWW-Authenticate": auth_config.ACCESS_TOKEN_HEADERS},
        )

    expire = datetime.utcnow() + timedelta(
        minutes=auth_config.REFRESH_TOKEN_EXPIRE_MINUTES
    )

    to_encode = {"exp": expire, "sub": str(subject), "type": "refresh"}
    encoded = jwt.encode(
        to_encode, auth_config.JWT_SECRET_KEY, algorithm=auth_config.JWT_ALGORITHM
    )

    return encoded


def decode_token(token: str) -> Dict[str, Any]:
    decoded = jwt.decode(
        token, auth_config.JWT_SECRET_KEY, algorithms=[auth_config.JWT_ALGORITHM]
    )

    return decoded


async def regenerate_token(session: AsyncSession, refresh_token: str):
    try:
        payload = decode_token(refresh_token)
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Error_Code_{SQ-008}",  # Invalid refresh token
            )

        user_id = payload.get("sub")
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Error_Code_{SQ-008}",  # Invalid refresh token
            headers={"WWW-Authenticate": auth_config.ACCESS_TOKEN_HEADERS},
        )

    access_token = await create_access_token(session, subject=str(user_id))
    new_refresh_token = await create_refresh_token(session, subject=str(user_id))

    return {
        "access_token": access_token,
        "refresh_token": new_refresh_token,
        "token_type": auth_config.ACCESS_TOKEN_HEADERS,
    }
