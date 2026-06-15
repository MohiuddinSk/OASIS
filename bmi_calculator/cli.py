"""Command-line BMI calculator for beginners."""

from bmi_calculator.core import ValidationError, calculate_bmi, categorize_bmi


def prompt_float(prompt: str) -> float:
    """Prompt until the user enters a valid number."""
    while True:
        raw = input(prompt).strip()
        try:
            return float(raw)
        except ValueError:
            print("Invalid input. Please enter a numeric value.")


def run_cli() -> None:
    """Run the interactive command-line BMI calculator."""
    print("=" * 40)
    print("       BMI Calculator (CLI)")
    print("=" * 40)
    print("Enter your measurements in metric units.\n")

    while True:
        try:
            weight = prompt_float("Weight (kg): ")
            height = prompt_float("Height (m): ")
            bmi = calculate_bmi(weight, height)
            category = categorize_bmi(bmi)
            break
        except ValidationError as exc:
            print(f"Error: {exc}\nPlease try again.\n")

    print("\n--- Results ---")
    print(f"BMI:      {bmi}")
    print(f"Category: {category.name}")
    print(f"Note:     {category.description}")
    print("\nThank you for using the BMI Calculator!")


if __name__ == "__main__":
    run_cli()
