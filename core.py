"""Core logic for calculating real specimen size under a microscope."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from typing import Dict, List

# I keep microscope options here so every interface uses the same values.
MAG_BY_MICROSCOPE: Dict[str, float] = {
    "Light Microscope": 40.0,
    "Electron Microscope": 1000.0,
    "Scanning Microscope": 5000.0,
}

# This is how I convert from mm to any unit the user picks.
UNIT_SCALE_FROM_MM: Dict[str, float] = {
    "nm": 1_000_000.0,
    "um": 1_000.0,
    "mm": 1.0,
    "cm": 0.1,
    "m": 0.001,
}

# People type micrometer in different ways, so I normalize here.
UNIT_SHORTCUTS: Dict[str, str] = {
    "micrometer": "um",
    "micrometers": "um",
    "micrometre": "um",
    "micrometres": "um",
    "μm": "um",
    "µm": "um",
}


@dataclass(frozen=True)
class CalculationResult:
    """Final values from one calculation run."""

    measured_size_mm: float
    microscope_type: str
    magnification_factor: float
    real_size_mm: float
    output_unit: str
    converted_size: float


def get_supported_microscopes() -> List[str]:
    return list(MAG_BY_MICROSCOPE.keys())


def get_supported_units() -> List[str]:
    return list(UNIT_SCALE_FROM_MM.keys())


def normalize_unit(unit: str) -> str:
    clean_unit = unit.strip().lower()
    return UNIT_SHORTCUTS.get(clean_unit, clean_unit)


def validate_measured_size(measured_size_mm: float) -> float:
    # A specimen size cannot be zero or negative.
    if measured_size_mm <= 0:
        raise ValueError("Measured size must be a positive number.")
    return float(measured_size_mm)


def validate_microscope_type(microscope_type: str) -> str:
    if microscope_type not in MAG_BY_MICROSCOPE:
        choices = ", ".join(get_supported_microscopes())
        raise ValueError(f"Unknown microscope type. Choose one of: {choices}")
    return microscope_type


def validate_unit(unit: str) -> str:
    clean_unit = normalize_unit(unit)
    if clean_unit not in UNIT_SCALE_FROM_MM:
        choices = ", ".join(get_supported_units())
        raise ValueError(f"Unknown output unit. Choose one of: {choices}")
    return clean_unit


def convert_mm_to_unit(size_mm: float, output_unit: str) -> float:
    unit_name = validate_unit(output_unit)
    return size_mm * UNIT_SCALE_FROM_MM[unit_name]


def calculate_real_size(
    measured_size_mm: float,
    microscope_type: str,
    output_unit: str = "mm",
) -> CalculationResult:
    # This function is the main formula used by CLI, GUI, and web.
    measured_mm = validate_measured_size(measured_size_mm)
    microscope_name = validate_microscope_type(microscope_type)
    unit_name = validate_unit(output_unit)

    magnification_x = MAG_BY_MICROSCOPE[microscope_name]
    real_size_mm = measured_mm / magnification_x
    converted_value = convert_mm_to_unit(real_size_mm, unit_name)

    return CalculationResult(
        measured_size_mm=measured_mm,
        microscope_type=microscope_name,
        magnification_factor=magnification_x,
        real_size_mm=real_size_mm,
        output_unit=unit_name,
        converted_size=converted_value,
    )


def format_breakdown(result: CalculationResult) -> str:
    # Nice plain-text explanation for terminal and UI output.
    return (
        "Formula: Real Size = Measured Size (mm) / Magnification Factor\n"
        f"Measured Size: {result.measured_size_mm:.6f} mm\n"
        f"Microscope: {result.microscope_type} ({result.magnification_factor:.0f}x)\n"
        f"Real Size (mm): {result.real_size_mm:.10f} mm\n"
        f"Converted Size: {result.converted_size:.10f} {result.output_unit}"
    )


def _prompt_positive_float(prompt: str) -> float:
    # Keep asking until the user gives a good number.
    while True:
        typed_text = input(prompt).strip()
        try:
            entered_value = float(typed_text)
            return validate_measured_size(entered_value)
        except ValueError:
            print("Please enter a valid positive number.")


def _prompt_choice(prompt: str, options: List[str]) -> str:
    for item_number, item_name in enumerate(options, start=1):
        print(f"{item_number}. {item_name}")

    while True:
        typed_text = input(prompt).strip()
        if typed_text.isdigit():
            picked_number = int(typed_text)
            if 1 <= picked_number <= len(options):
                return options[picked_number - 1]
        print("Invalid selection. Please choose a valid option number.")


def run_cli_interactive() -> None:
    print("Microscope Specimen Size Calculator")
    print("-" * 42)

    measured_mm = _prompt_positive_float("Enter measured specimen size in mm: ")

    microscope_list = get_supported_microscopes()
    print("\nSelect microscope type:")
    selected_scope = _prompt_choice("Choice: ", microscope_list)

    unit_list = get_supported_units()
    print("\nSelect output unit:")
    selected_unit = _prompt_choice("Choice: ", unit_list)

    calc_result = calculate_real_size(measured_mm, selected_scope, selected_unit)

    print("\nCalculation Result")
    print("-" * 42)
    print(format_breakdown(calc_result))


def build_parser() -> argparse.ArgumentParser:
    # I left command mode in place for quick testing from terminal.
    parser = argparse.ArgumentParser(
        description="Calculate the real-world size of a microscope specimen.",
    )
    parser.add_argument("--measured", type=float, help="Measured specimen size in millimeters")
    parser.add_argument("--microscope", type=str, help="Microscope type")
    parser.add_argument("--unit", type=str, default="mm", help="Output unit")
    return parser


def main() -> None:
    parser = build_parser()
    cli_args = parser.parse_args()

    is_command_mode = cli_args.measured is not None or cli_args.microscope is not None

    if not is_command_mode:
        run_cli_interactive()
        return

    if cli_args.measured is None or cli_args.microscope is None:
        parser.error("--measured and --microscope are required when using command-line mode.")

    try:
        calc_result = calculate_real_size(cli_args.measured, cli_args.microscope, cli_args.unit)
    except ValueError as err:
        parser.error(str(err))
        return

    print(format_breakdown(calc_result))


if __name__ == "__main__":
    main()
