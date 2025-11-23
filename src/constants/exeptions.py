from fastapi import HTTPException, status

REFRESH_COOKIE_NOT_FOUND_EXC = HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Refresh cookie not found",
)

TOKEN_INVALID_EXC = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Invalid token",
)
USER_NOT_FOUND_EXC = HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="User not found",
)
USER_INACTIVE_EXC = HTTPException(
    status_code=status.HTTP_403_FORBIDDEN,
    detail="User inactive",
)
USER_EXISTS_EXC = HTTPException(
    status_code=status.HTTP_409_CONFLICT,
    detail="User with this username already exists",
)
USER_UNAUTHED_EXC = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Invalid credentials",
)
USER_FORBIDDEN_EXC = HTTPException(
    status_code=status.HTTP_403_FORBIDDEN,
    detail="Don't have permission to access",
)
