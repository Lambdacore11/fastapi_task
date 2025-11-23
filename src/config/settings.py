from pydantic_settings import BaseSettings

from .database import DBSettings
from .jwt import JWTSettings
from .redis import RedisSettings


class Settings(BaseSettings):
    database: DBSettings = DBSettings()
    redis: RedisSettings = RedisSettings()
    jwt: JWTSettings = JWTSettings()


settings = Settings()
