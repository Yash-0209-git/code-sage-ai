from backend.app.shared.security.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_hashing():
    raw_pwd = "my_secure_password_123"
    hashed = hash_password(raw_pwd)
    assert hashed != raw_pwd
    assert verify_password(raw_pwd, hashed) is True
    assert verify_password("wrong_password", hashed) is False


def test_jwt_token_generation_and_decoding():
    payload_data = {"sub": "user-123-abc", "email": "test@codesage.ai", "role": "admin"}
    token = create_access_token(payload_data)
    assert isinstance(token, str)
    assert len(token) > 0

    decoded = decode_access_token(token)
    assert decoded is not None
    assert decoded["sub"] == "user-123-abc"
    assert decoded["email"] == "test@codesage.ai"
    assert decoded["role"] == "admin"
