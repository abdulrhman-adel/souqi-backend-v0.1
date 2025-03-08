from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db.session import get_db
from app.users.schemas import UserCreate, UserResponse, Token, UserLogin, RefreshTokenRequest, VerificationTokenRequest, ResendVerificationTokenRequest
from app.auth.jwt import create_access_token, create_refresh_token, decode_token, regenerate_token
from app.auth.service import register_new_user, authenticate_user, generate_token, verify_user, resend_verification_token

auth_router = APIRouter(prefix="/auth", tags=["auth"])

@auth_router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    return await register_new_user(db, {
        "email": user_in.email,
        "username": user_in.username,
        "password": user_in.password
    })

@auth_router.post("/login", response_model=Token)
async def login(form_data: UserLogin, db: AsyncSession = Depends(get_db)):
    user = await authenticate_user(db, form_data.email, form_data.password)
    return await generate_token(db, user)

@auth_router.post("/refresh", response_model=Token)
async def refresh_token(request: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    return await regenerate_token(db, request.refresh_token)


@auth_router.post("/verify", status_code=status.HTTP_200_OK)
async def verify_email(request: VerificationTokenRequest, db: AsyncSession = Depends(get_db)):
    return await verify_user(db, request.email, request.verification_token)

@auth_router.post("/verification/resend", status_code=status.HTTP_201_CREATED)
async def resend_verification(request: ResendVerificationTokenRequest, db: AsyncSession = Depends(get_db)):
    return await resend_verification_token(db, request.email)