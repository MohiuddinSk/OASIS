"""BMI Calculator entry point."""

import argparse
import sys


def main() -> None:
    parser = argparse.ArgumentParser(
        description="BMI Calculator — command-line or graphical interface.",
    )
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("cli", help="Run the beginner command-line calculator")
    subparsers.add_parser("gui", help="Run the advanced graphical calculator")

    args = parser.parse_args()

    if args.command == "cli":
        from bmi_calculator.cli import run_cli

        run_cli()
    elif args.command == "gui":
        from bmi_calculator.gui import run_gui

        run_gui()
    else:
        if len(sys.argv) == 1:
            from bmi_calculator.gui import run_gui

            run_gui()
        else:
            parser.print_help()
            sys.exit(1)


if __name__ == "__main__":
    main()
