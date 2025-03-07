from fastapi import Depends, HTTPException, status, Security
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from jose import JWTError
from jose import jwt
from uuid import UUID

from app.core.db.session import  get_db
from app.users.models import User
from app.users.schemas import TokenPayload
from app.auth.jwt import decode_token
from app.core.config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)) ->  User:
    """
    Dependency to get the current user from a JWT token
    """
    try:
        payload = decode_token(token)
        token_data = TokenPayload(**payload)

        if token_data.sub is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Error_Code_{SQ-003}",   #   Invalid authentication credentials
                headers={"WWW-Authenticate": "Bearer"},
            )

        user_id = token_data.sub


    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Error_Code_{SQ-003}",  # Invalid authentication credentials
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = await db.get(User, UUID(user_id))

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Error_Code_{SQ-005}",  # User not found
            headers={"WWW-Authenticate": "Bearer"},
        )


    return user

async def get_current_active_verified_user(current_user: User = Depends(get_current_user)) -> User:
    """
    Dependency to get the current user and verify they are active and verified
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Error_Code_{SQ-002}",  # Inactive user
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not current_user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Error_Code_{SQ-001}",  # Un verified user
            headers={"WWW-Authenticate": "Bearer"},
        )

    return current_user

def get_current_admin_user(current_user: User = Depends(get_current_user)) -> User:
    """
    Dependency to get the current user and verify they are an admin
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Error_Code_{SQ-006}",  # Not enough permissions
        )
    return current_user

