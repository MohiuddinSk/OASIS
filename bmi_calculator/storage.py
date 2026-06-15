"""JSON file storage for BMI records and user history."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from bmi_calculator.core import ValidationError


@dataclass
class BMIRecord:
    username: str
    weight_kg: float
    height_m: float
    bmi: float
    category: str
    timestamp: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BMIRecord:
        return cls(
            username=data["username"],
            weight_kg=float(data["weight_kg"]),
            height_m=float(data["height_m"]),
            bmi=float(data["bmi"]),
            category=data["category"],
            timestamp=data["timestamp"],
        )


class StorageError(OSError):
    """Raised when data cannot be read or written."""


class AccessDeniedError(PermissionError):
    """Raised when a user tries to access another user's data."""


class BMIStorage:
    """Persist BMI records to a JSON file."""

    def __init__(self, data_path: Path | None = None) -> None:
        self.data_path = data_path or Path(__file__).resolve().parent.parent / "data" / "bmi_records.json"
        self.data_path.parent.mkdir(parents=True, exist_ok=True)

    def _load_records(self) -> list[BMIRecord]:
        if not self.data_path.exists():
            return []

        try:
            raw = json.loads(self.data_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise StorageError(f"Unable to read data from {self.data_path}.") from exc

        if not isinstance(raw, list):
            raise StorageError("Stored data is corrupted: expected a list of records.")

        return [BMIRecord.from_dict(item) for item in raw]

    def _save_records(self, records: list[BMIRecord]) -> None:
        payload = [asdict(record) for record in records]
        try:
            self.data_path.write_text(
                json.dumps(payload, indent=2),
                encoding="utf-8",
            )
        except OSError as exc:
            raise StorageError(f"Unable to write data to {self.data_path}.") from exc

    def _ensure_owner(self, username: str, authenticated_user: str) -> str:
        name = username.strip()
        owner = authenticated_user.strip()
        if not owner:
            raise AccessDeniedError("You must be logged in to access records.")
        if name != owner:
            raise AccessDeniedError("You can only access your own records.")
        return name

    def add_record(
        self,
        username: str,
        weight_kg: float,
        height_m: float,
        bmi: float,
        category: str,
        *,
        authenticated_user: str,
    ) -> BMIRecord:
        name = self._ensure_owner(username, authenticated_user)
        if not name:
            raise ValidationError("Username cannot be empty.")

        record = BMIRecord(
            username=name,
            weight_kg=weight_kg,
            height_m=height_m,
            bmi=bmi,
            category=category,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )
        records = self._load_records()
        records.append(record)
        self._save_records(records)
        return record

    def get_user_records(self, username: str, *, authenticated_user: str) -> list[BMIRecord]:
        name = self._ensure_owner(username, authenticated_user)
        records = self._load_records()
        user_records = [record for record in records if record.username == name]
        return sorted(user_records, key=lambda item: item.timestamp)

    def get_statistics(self, username: str, *, authenticated_user: str) -> dict[str, float | int | None]:
        records = self.get_user_records(username, authenticated_user=authenticated_user)
        if not records:
            return {
                "count": 0,
                "latest_bmi": None,
                "average_bmi": None,
                "min_bmi": None,
                "max_bmi": None,
                "change": None,
            }

        bmi_values = [record.bmi for record in records]
        change = None
        if len(bmi_values) >= 2:
            change = round(bmi_values[-1] - bmi_values[0], 2)

        return {
            "count": len(records),
            "latest_bmi": bmi_values[-1],
            "average_bmi": round(sum(bmi_values) / len(bmi_values), 2),
            "min_bmi": min(bmi_values),
            "max_bmi": max(bmi_values),
            "change": change,
        }
