from sqlalchemy import select

from .dependencies.database import async_session
from .models.users import User
from .utils.passwords import hash_password


async def create_admin_user() -> None:
    async with async_session() as session:
        if not await session.scalar(
            select(User).where(User.username == "admin")
        ):
            user = User(
                username="admin", password=hash_password("123"), is_admin=True
            )
            session.add(user)
            await session.commit()
