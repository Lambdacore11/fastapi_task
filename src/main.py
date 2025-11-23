from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from .create_admin import create_admin_user
from .dependencies.database import async_engine
from .models.base import Base
from .routers.admin.users import router as admin_users_router
from .routers.auth import router as auth_router
from .routers.users import router as users_router


async def init_db() -> None:
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    # await init_db()
    await create_admin_user()
    yield


app = FastAPI(debug=True, lifespan=lifespan)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(admin_users_router)
