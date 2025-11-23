from functools import cached_property
from pathlib import Path

from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).parent.parent


class JWTSettings(BaseSettings):
    private_key_path: Path = BASE_DIR / "certs/jwt/private.pem"
    public_key_path: Path = BASE_DIR / "certs/jwt/public.pem"
    algorithm: str = "RS256"
    access_token_expire_seconds: int = 15 * 60
    refresh_token_expire_seconds: int = 30 * 24 * 60 * 60

    @cached_property
    def private_key(self) -> str:
        return self.private_key_path.read_text(encoding="utf-8")

    @cached_property
    def public_key(self) -> str:
        return self.public_key_path.read_text(encoding="utf-8")
