import uuid
from typing import Optional
from fastapi import Depends, Request
from fastapi_users import BaseUserManager, UUIDIDMixin
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher
from pwdlib.hashers.bcrypt import BcryptHasher
from src.models.fastapi_user import FastAPIUser
from src.db.fastapi_users_db import get_user_db
from src.core.config import settings

class UserManager(UUIDIDMixin, BaseUserManager[FastAPIUser, uuid.UUID]):
    reset_password_token_secret = settings.SECRET_KEY
    verification_token_secret = settings.SECRET_KEY
    
    # Configure password hashing to support both bcrypt and argon2 (for mixed hash migration)
    password_helper = PasswordHash((
        Argon2Hasher(),
        BcryptHasher(),
    ))

    async def on_after_register(self, user: FastAPIUser, request: Optional[Request] = None):
        print(f"User {user.id} has registered.")

    async def on_after_forgot_password(
        self, user: FastAPIUser, token: str, request: Optional[Request] = None
    ):
        print(f"User {user.id} has forgot their password. Reset token: {token}")

    async def on_after_request_verify(
        self, user: FastAPIUser, token: str, request: Optional[Request] = None
    ):
        print(f"Verification requested for user {user.id}. Verification token: {token}")

async def get_user_manager(user_db=Depends(get_user_db)):
    yield UserManager(user_db)