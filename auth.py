"""Authentication, password hashing and security utilities."""

from pwdlib import PasswordHash


password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Generate a secure password hash using Argon2."""

    return password_hasher.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    """Verify a plain password against its stored hash."""

    return password_hasher.verify(
        plain_password,
        hashed_password,
    )