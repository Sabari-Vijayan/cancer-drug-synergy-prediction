"""Validation helpers for the provisional feature-table contract."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd


@dataclass(frozen=True)
class DataContract:
    contract_version: str
    status: str
    identifiers: tuple[str, ...]
    target: str
    features: tuple[str, ...]

    @classmethod
    def from_json(cls, path: str | Path) -> "DataContract":
        raw: dict[str, Any] = json.loads(Path(path).read_text(encoding="utf-8"))
        contract = cls(
            contract_version=raw["contract_version"],
            status=raw["status"],
            identifiers=tuple(raw["identifiers"]),
            target=raw["target"],
            features=tuple(raw["features"]),
        )
        if not contract.features or len(set(contract.features)) != len(contract.features):
            raise ValueError("Contract must list unique, non-empty feature columns")
        reserved = set(contract.identifiers) | {contract.target}
        if reserved.intersection(contract.features):
            raise ValueError("Identifier/target columns cannot also be model features")
        return contract

    def validate(self, frame: pd.DataFrame, *, require_target: bool = True) -> pd.DataFrame:
        """Return model inputs in contract order, failing on incompatible columns."""
        required = list(self.identifiers) + ([self.target] if require_target else []) + list(self.features)
        missing = [column for column in required if column not in frame.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
        for column in list(self.features) + ([self.target] if require_target else []):
            if not pd.api.types.is_numeric_dtype(frame[column]):
                raise TypeError(f"Column {column!r} must be numeric")
        if require_target and frame[self.target].isna().any():
            raise ValueError(f"Target {self.target!r} contains missing values")
        return frame.loc[:, list(self.features)].copy()
