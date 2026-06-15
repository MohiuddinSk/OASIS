"""User authentication with JSON file storage."""

from __future__ import annotations

import hashlib
import json
import secrets
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from bmi_calculator.core import ValidationError

MIN_PASSWORD_LENGTH = 4
PBKDF2_ITERATIONS = 600_000


class AuthError(Exception):
    """Raised when authentication or registration fails."""


class StorageError(OSError):
    """Raised when auth data cannot be read or written."""


@dataclass
class UserAccount:
    username: str
    password_hash: str
    salt: str
    created_at: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> UserAccount:
        return cls(
            username=data["username"],
            password_hash=data["password_hash"],
            salt=data["salt"],
            created_at=data["created_at"],
        )


def _hash_password(password: str, salt: bytes) -> str:
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PBKDF2_ITERATIONS,
    )
    return digest.hex()


class AuthStorage:
    """Persist user accounts to a JSON file."""

    def __init__(self, data_path: Path | None = None) -> None:
        self.data_path = data_path or Path(__file__).resolve().parent.parent / "data" / "users.json"
        self.data_path.parent.mkdir(parents=True, exist_ok=True)

    def _load_accounts(self) -> list[UserAccount]:
        if not self.data_path.exists():
            return []

        try:
            raw = json.loads(self.data_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise StorageError(f"Unable to read accounts from {self.data_path}.") from exc

        if not isinstance(raw, list):
            raise StorageError("Stored account data is corrupted: expected a list.")

        return [UserAccount.from_dict(item) for item in raw]

    def _save_accounts(self, accounts: list[UserAccount]) -> None:
        payload = [
            {
                "username": account.username,
                "password_hash": account.password_hash,
                "salt": account.salt,
                "created_at": account.created_at,
            }
            for account in accounts
        ]
        try:
            self.data_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        except OSError as exc:
            raise StorageError(f"Unable to write accounts to {self.data_path}.") from exc

    def _validate_username(self, username: str) -> str:
        name = username.strip()
        if not name:
            raise ValidationError("Username cannot be empty.")
        if len(name) > 50:
            raise ValidationError("Username must be 50 characters or fewer.")
        return name

    def _validate_password(self, password: str) -> None:
        if len(password) < MIN_PASSWORD_LENGTH:
            raise ValidationError(f"Password must be at least {MIN_PASSWORD_LENGTH} characters.")

    def user_exists(self, username: str) -> bool:
        name = self._validate_username(username)
        return any(account.username == name for account in self._load_accounts())

    def register(self, username: str, password: str) -> UserAccount:
        name = self._validate_username(username)
        self._validate_password(password)

        accounts = self._load_accounts()
        if any(account.username == name for account in accounts):
            raise AuthError("Username already exists. Choose a different username.")

        salt = secrets.token_bytes(32)
        account = UserAccount(
            username=name,
            password_hash=_hash_password(password, salt),
            salt=salt.hex(),
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        accounts.append(account)
        self._save_accounts(accounts)
        return account

    def authenticate(self, username: str, password: str) -> UserAccount:
        name = self._validate_username(username)
        if not password:
            raise AuthError("Password cannot be empty.")

        accounts = self._load_accounts()
        account = next((item for item in accounts if item.username == name), None)
        if account is None:
            raise AuthError("Invalid username or password.")

        salt = bytes.fromhex(account.salt)
        if _hash_password(password, salt) != account.password_hash:
            raise AuthError("Invalid username or password.")

        return account
