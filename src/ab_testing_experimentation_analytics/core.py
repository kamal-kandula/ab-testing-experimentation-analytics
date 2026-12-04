"""User-level A/B conversion analysis with basic data-quality checks."""
from __future__ import annotations

from typing import Any
import math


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
    control_n = groups["control"]["users"]
    treatment_n = groups["treatment"]["users"]
    control_conversions = groups["control"]["conversions"]
    treatment_conversions = groups["treatment"]["conversions"]
    absolute_lift = treatment_rate - control_rate

    pooled_rate = (control_conversions + treatment_conversions) / (control_n + treatment_n)
    pooled_se = math.sqrt(
        pooled_rate * (1 - pooled_rate) * (1 / control_n + 1 / treatment_n)
    )
    if pooled_se == 0:
        z_score = 0.0
        p_value = 1.0
    else:
        z_score = absolute_lift / pooled_se
        p_value = math.erfc(abs(z_score) / math.sqrt(2))

    unpooled_se = math.sqrt(
        control_rate * (1 - control_rate) / control_n
        + treatment_rate * (1 - treatment_rate) / treatment_n
    )
    ci_margin = 1.96 * unpooled_se

    return {
        "status": "calculated",
        "control": {
            "users": control_n,
            "conversions": control_conversions,
            "conversion_rate": round(control_rate, 6),
        },
        "treatment": {
            "users": treatment_n,
            "conversions": treatment_conversions,
            "conversion_rate": round(treatment_rate, 6),
        },
        "absolute_lift": round(absolute_lift, 6),
        "relative_lift": round(absolute_lift / control_rate, 6) if control_rate else None,
        "inference": {
            "method": "two-sided pooled two-proportion z-test (normal approximation)",
            "z_score": round(z_score, 6),
            "p_value": round(p_value, 8),
            "absolute_lift_95ci": [
                round(absolute_lift - ci_margin, 6),
                round(absolute_lift + ci_margin, 6),
            ],
            "statistically_significant_at_0_05": p_value < 0.05,
            "warning": "Observational or non-randomized assignments invalidate the causal interpretation; check sample-ratio mismatch and experiment design before acting.",
        },
    }
