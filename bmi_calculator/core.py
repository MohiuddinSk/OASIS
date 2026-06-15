"""Core BMI calculation, validation, and categorization."""

from dataclasses import dataclass

# Reasonable physiological ranges for validation
MIN_WEIGHT_KG = 2.0
MAX_WEIGHT_KG = 500.0
MIN_HEIGHT_M = 0.5
MAX_HEIGHT_M = 3.0


@dataclass(frozen=True)
class BMICategory:
    name: str
    description: str


BMI_CATEGORIES: tuple[tuple[float, float, BMICategory], ...] = (
    (0.0, 18.5, BMICategory("Underweight", "Below the healthy weight range")),
    (18.5, 25.0, BMICategory("Normal weight", "Within the healthy weight range")),
    (25.0, 30.0, BMICategory("Overweight", "Above the healthy weight range")),
    (30.0, float("inf"), BMICategory("Obese", "Significantly above the healthy weight range")),
)


class ValidationError(ValueError):
    """Raised when user input fails validation."""


def validate_weight(weight_kg: float) -> float:
    """Validate weight is a positive number within a reasonable range."""
    try:
        value = float(weight_kg)
    except (TypeError, ValueError) as exc:
        raise ValidationError("Weight must be a valid number.") from exc

    if value <= 0:
        raise ValidationError("Weight must be greater than zero.")
    if value < MIN_WEIGHT_KG or value > MAX_WEIGHT_KG:
        raise ValidationError(
            f"Weight must be between {MIN_WEIGHT_KG} and {MAX_WEIGHT_KG} kg."
        )
    return value


def validate_height(height_m: float) -> float:
    """Validate height is a positive number within a reasonable range."""
    try:
        value = float(height_m)
    except (TypeError, ValueError) as exc:
        raise ValidationError("Height must be a valid number.") from exc

    if value <= 0:
        raise ValidationError("Height must be greater than zero.")
    if value < MIN_HEIGHT_M or value > MAX_HEIGHT_M:
        raise ValidationError(
            f"Height must be between {MIN_HEIGHT_M} and {MAX_HEIGHT_M} meters."
        )
    return value


def calculate_bmi(weight_kg: float, height_m: float) -> float:
    """Calculate BMI using weight (kg) and height (m)."""
    weight = validate_weight(weight_kg)
    height = validate_height(height_m)
    return round(weight / (height**2), 2)


def categorize_bmi(bmi: float) -> BMICategory:
    """Classify a BMI value into a health category."""
    if bmi < 0:
        raise ValidationError("BMI cannot be negative.")

    for lower, upper, category in BMI_CATEGORIES:
        if lower <= bmi < upper:
            return category

    return BMI_CATEGORIES[-1][2]
