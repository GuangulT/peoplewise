import uuid
from fastapi_users import FastAPIUsers
from fastapi_users.authentication import AuthenticationBackend, BearerTransport
from src.auth.user_manager import get_user_manager
from src.auth.jwt_auth import get_jwt_strategy
from src.models.fastapi_user import FastAPIUser

# Bearer transport
bearer_transport = BearerTransport(tokenUrl="/api/v1/auth/login")

# Auth backend
auth_backend = AuthenticationBackend(
    name="jwt",
    transport=bearer_transport,
    get_strategy=get_jwt_strategy,
)

# FastAPI Users instance
fastapi_users = FastAPIUsers[FastAPIUser, uuid.UUID](
    get_user_manager,
    [auth_backend],
)

# Dependencies
current_active_user = fastapi_users.current_user(active=True)
current_superuser = fastapi_users.current_user(active=True, superuser=True)