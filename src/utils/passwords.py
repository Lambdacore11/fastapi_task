import bcrypt


def hash_password(password: str) -> bytes:
    salt = bcrypt.gensalt(rounds=8)
    pwd_bytes = password.encode()
    return bcrypt.hashpw(pwd_bytes, salt)


def validate_password(password: str, hashed_password: bytes) -> bool:
    return bcrypt.checkpw(password.encode(), hashed_password)
