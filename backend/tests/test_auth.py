from types import SimpleNamespace

from app.core.config import Settings
from app.services.auth import AuthService


def test_password_hash_round_trip() -> None:
    auth = AuthService(Settings(auth_secret="test-secret"))
    password_hash = auth.hash_password("strong-password")

    assert password_hash != "strong-password"
    assert auth.verify_password("strong-password", password_hash)
    assert not auth.verify_password("wrong-password", password_hash)


def test_access_token_contains_signature() -> None:
    auth = AuthService(Settings(auth_secret="test-secret"))
    user = SimpleNamespace(id="user-1", email="person@example.com")

    token = auth.issue_access_token(user)

    assert token.count(".") == 1
