from functools import wraps

from app.core.db import session


class Transaction:
    """
    A decorator class that manages database transactions for asynchronous functions.

    This decorator wraps async functions to automatically handle committing
    successful transactions and rolling back failed transactions.

    Usage:
        @Transaction()
        async def create_user(user_data: dict):
            user = User(**user_data)
            session.add(user)
            return user
    """

    def __call__(self, func):
        @wraps(func)
        async def _transaction(*args, **kwargs):
            try:
                result = await func(*args, **kwargs)
                await session.commit()
            except Exception as e:
                await session.rollback()
                raise e

            return result

        return _transaction
