from passlib.context import CryptContext

from app.auth.config import auth_config

# Password hashing context
pwd_context = CryptContext(
    schemes=[auth_config.PASSWORD_HASHING_ALGORITHM], deprecated="auto"
)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a password against a hashed password"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hashes a password using the configured hashing algorithm"""
    return pwd_context.hash(password)
