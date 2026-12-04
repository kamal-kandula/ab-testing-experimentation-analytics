"""User-level A/B conversion analysis with basic data-quality checks."""
from __future__ import annotations

from typing import Any


def validate_records(records: Any) -> list[str]:
    if not isinstance(records, list):
        return ["records must be a list"]
    errors: list[str] = []
    seen: set[tuple[str, str]] = set()
    for index, row in enumerate(records):
        if not isinstance(row, dict):
            errors.append(f"record[{index}] must be an object")
            continue
        variant = row.get("variant")
        if not isinstance(variant, str) or variant not in {"control", "treatment"}:
            errors.append(f"record[{index}].variant must be control or treatment")
        user_id = row.get("user_id")
        if not isinstance(user_id, str) or not user_id.strip():
            errors.append(f"record[{index}].user_id must be non-empty text")
        elif isinstance(variant, str):
            key = (variant, user_id)
            if key in seen:
                errors.append(f"record[{index}] duplicates a user within variant {variant}")
            seen.add(key)
        if not isinstance(row.get("converted"), bool):
            errors.append(f"record[{index}].converted must be boolean")
    return errors


def analyze(records: list[dict[str, Any]]) -> dict[str, Any]:
    errors = validate_records(records)
    if errors:
        raise ValueError("; ".join(errors))
    groups: dict[str, dict[str, Any]] = {}
    for row in records:
        variant = row["variant"]
        bucket = groups.setdefault(variant, {"users": 0, "conversions": 0})
        bucket["users"] += 1
        bucket["conversions"] += int(row["converted"])

    if not all(variant in groups and groups[variant]["users"] for variant in ("control", "treatment")):
        return {
            "status": "insufficient_data",
            "control": None,
            "treatment": None,
            "absolute_lift": None,
            "relative_lift": None,
        }
    control_rate = groups["control"]["conversions"] / groups["control"]["users"]
    treatment_rate = groups["treatment"]["conversions"] / groups["treatment"]["users"]
    return {
        "status": "calculated",
        "control": {
            "users": groups["control"]["users"],
            "conversions": groups["control"]["conversions"],
            "conversion_rate": round(control_rate, 6),
        },
        "treatment": {
            "users": groups["treatment"]["users"],
            "conversions": groups["treatment"]["conversions"],
            "conversion_rate": round(treatment_rate, 6),
        },
        "absolute_lift": round(treatment_rate - control_rate, 6),
        "relative_lift": round((treatment_rate - control_rate) / control_rate, 6) if control_rate else None,
    }
