from typing import Annotated

from pydantic import BaseModel, Field


class Token(BaseModel):
    access_token: str
    token_type: Annotated[str, Field(default="bearer")]
