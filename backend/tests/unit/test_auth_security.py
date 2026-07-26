from ftms.modules.auth.security import (
    generate_session_token,
    hash_password,
    hash_session_token,
    verify_password,
)


def test_argon2_password_hash_never_contains_plaintext() -> None:
    password = "correct horse battery staple"

    password_hash = hash_password(password)

    assert password_hash.startswith("$argon2id$")
    assert password not in password_hash
    assert verify_password(password_hash, password)
    assert not verify_password(password_hash, "wrong password")


def test_session_token_hash_is_deterministic_and_one_way() -> None:
    token = generate_session_token()
    token_hash = hash_session_token(token)

    assert len(token_hash) == 64
    assert token not in token_hash
    assert hash_session_token(token) == token_hash
    assert hash_session_token(generate_session_token()) != token_hash
