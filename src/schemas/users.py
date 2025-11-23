from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    RootModel,
    TypeAdapter,
    field_validator,
)


class UserBase(BaseModel):
    username: Annotated[str, Field(max_length=50)]


class UserCreate(UserBase):
    password: Annotated[str, Field(max_length=50)]


class UserUpdate(BaseModel):
    username: Annotated[str | None, Field(max_length=50)] = None
    password: Annotated[str | None, Field(max_length=50)] = None


class UserPublic(UserBase):
    pass


class UserAdminCreate(UserCreate):
    is_admin: bool


class UserAdminCreateMultiple(RootModel):
    root: list[UserAdminCreate]

    @field_validator("root", mode="after")
    @classmethod
    def validate_unique(
        cls, value: list[UserAdminCreate]
    ) -> list[UserAdminCreate]:
        usernames = [user.username for user in value]
        if len(set(usernames)) != len(usernames):
            raise ValueError("Usernames must be unique")
        return value


class UserAdminUpdate(UserUpdate):
    is_active: bool | None = None
    is_admin: bool | None = None


class UserAdminPublic(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_admin: bool
    is_active: bool


users_admin_ta = TypeAdapter(
    list[UserAdminPublic], config=ConfigDict(from_attributes=True)
)
