import argparse
import sys

from CheckMate.reporter import build_simulation_report, format_text_report
from CheckMate.simulator import SUPPORTED_ERROR_TYPES, simulate_typing_errors
from CheckMate.validator import (
    calculate_check_digit,
    resolve_scheme,
    validate_number,
)

# SCHEME_ALIASES = {
#     "luhn": SCHEME_LUHN,
#     "upca": SCHEME_UPC_A,
#     "upc-a": SCHEME_UPC_A,
#     "ean13": SCHEME_EAN_13,
#     "ean-13": SCHEME_EAN_13,
# }


# def resolve_scheme(name: str) -> str:
#     key = name.strip().lower()
#     if key in SCHEME_ALIASES:
#         return SCHEME_ALIASES[key]
#     raise ValueError(f"Unknown scheme '{name}'. Use one of: luhn, upc-a, ean-13.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="checkdigit",
        description="CLI for check-digit validation, calculation, and typing-error simulation.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_val = sub.add_parser("validate", help="Validate a complete number")
    p_val.add_argument("scheme", help="luhn | upc-a | ean-13")
    p_val.add_argument("number", help="Number to validate")
    p_val.add_argument("--steps", action="store_true", help="Show calculation steps")

    p_calc = sub.add_parser("calc", help="Calculate check digit from payload")
    p_calc.add_argument("scheme", help="luhn | upc-a | ean-13")
    p_calc.add_argument("payload", help="Payload digits without check digit")
    p_calc.add_argument("--steps", action="store_true", help="Show calculation steps")

    p_sim = sub.add_parser("sim", help="Simulate typing errors on a valid number")
    p_sim.add_argument("scheme", help="luhn | upc-a | ean-13")
    p_sim.add_argument("number", help="Valid number to mutate")
    p_sim.add_argument(
        "--types",
        nargs="+",
        default=list(SUPPORTED_ERROR_TYPES),
        help="Error types to run",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        scheme = resolve_scheme(args.scheme)

        if args.command == "validate":
            res = validate_number(scheme, args.number)
            status = "VALID" if res["is_valid"] else "INVALID"
            print(f"[{status}] {res['scheme']} | Number: {res['cleaned_number']}")
            print(f"Expected check: {res['expected_check']} | Actual check: {res['actual_check']}")
            if args.steps:
                print("\nSteps:")
                for line in res["steps"]:
                    print(f"  {line}")
            return 0 if res["is_valid"] else 1

        if args.command == "calc":
            res = calculate_check_digit(scheme, args.payload)
            print(f"Scheme: {res['scheme']}")
            print(f"Payload: {res['payload']} | Check digit: {res['check_digit']} | Full: {res['full_number']}")
            if args.steps:
                print("\nSteps:")
                for line in res["steps"]:
                    print(f"  {line}")
            return 0

        if args.command == "sim":
            sim_data = simulate_typing_errors(scheme, args.number, args.types)
            report = build_simulation_report(sim_data)
            print(format_text_report(report))
            return 0

    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())