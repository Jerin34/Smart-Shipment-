from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)


def test_password_hashing():

    password = "TestPassword123"

    hashed = hash_password(password)

    assert hashed != password

    assert verify_password(password, hashed) is True


def test_incorrect_password():

    hashed = hash_password("TestPassword123")

    assert verify_password("WrongPassword", hashed) is False


def test_create_and_decode_token():

    token = create_access_token(1)

    payload = decode_access_token(token)

    assert payload["sub"] == "1"

    assert payload["type"] == "access"

    assert payload["exp"] > payload["iat"]