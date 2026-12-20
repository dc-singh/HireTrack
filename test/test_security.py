from app.core.security import(
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password
)

def test_hash_verify_roundtrip():
    hashed = hash_password("correct-horse-1")
    assert hashed != "correct-horse-1"
    assert verify_password("correct-horse-1", hashed)

def test_wrong_password_fails():
    hashed = hash_password("correct-horse-1")
    assert not verify_password("wrong-password", hashed)


def test_jwt_roundtrip():
    token = create_access_token("user@example.com")
    assert decode_access_token(token) == "user@example.com"

def test_jwt_rejects_garbage():
    assert decode_access_token("not-a-token") is None