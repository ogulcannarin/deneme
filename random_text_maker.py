"""Cryptographically secure random password generation."""

import secrets
import string


def build_pool(include_extras: bool) -> str:
    if include_extras:
        return string.ascii_letters + string.digits + string.punctuation
    return string.ascii_letters


def generate_password(length: int, include_extras: bool = False) -> str:
    if isinstance(length, bool) or not isinstance(length, int):
        raise ValueError("length must be an integer")
    if length < 1:
        raise ValueError("length must be at least 1")
    pool = build_pool(bool(include_extras))
    return "".join(secrets.choice(pool) for _ in range(length))
