from simulator import SUPPORTED_ERROR_TYPES


def explain_escape(scheme: str, case: dict) -> str:
    """Provide a concise explanation of why an error type/case can slip past validation."""
    err_type = case.get("error_type", "")
    detail = case.get("detail", "")

    if err_type == "Single-Digit Substitution":
        return (
            "Changing a single digit alters the weighted checksum unless the new digit produces "
            "an identical modulo-10 contribution (which does not happen for standard single-digit "
            "changes in Luhn, UPC-A, or EAN-13)."
        )

    if err_type == "Adjacent Transposition":
        if "Luhn" in scheme:
            if "'09'" in detail or "'90'" in detail:
                return (
                    "In Luhn, doubling 9 gives 18 -> 1+8 = 9 and doubling 0 gives 0, while "
                    "un-doubled 9 and 0 add to 9. Swapping 09 and 90 can leave the total sum "
                    "unchanged modulo 10."
                )
            return (
                "In Luhn, doubling shifts when adjacent digits swap. When the net change after "
                "the Luhn doubling/digit-sum rule is a multiple of 10 (such as 09 <-> 90), "
                "the check digit still matches."
            )
        if "UPC-A" in scheme or "EAN-13" in scheme:
            return (
                "UPC-A and EAN-13 use alternating weights of 1 and 3 on adjacent digits. "
                "Swapping two adjacent digits a and b changes the weighted sum by "
                "3b + a - (3a + b) = 2(b - a), which is divisible by 10 whenever |b - a| = 5 "
                "(e.g., 16 <-> 61, 27 <-> 72, 38 <-> 83, 49 <-> 94)."
            )

    if err_type == "Twin Error":
        if "Luhn" in scheme:
            return (
                "In Luhn, one digit of an adjacent pair is doubled (with >9 digit-sum folding) "
                "and the other is not. Certain digit-pair replacements can yield the same "
                "combined contribution modulo 10."
            )
        if "UPC-A" in scheme or "EAN-13" in scheme:
            return (
                "In UPC-A and EAN-13, adjacent positions carry weights 1 and 3, so replacing "
                "(d, d) with (r, r) changes the sum by 4(r - d). Whenever 4(r - d) is a "
                "multiple of 10 (for example, |r - d| = 5, such as 11 <-> 66 or 22 <-> 77), "
                "the error escapes detection."
            )

    return "The modified digits produced an equivalent modulo-10 checksum remainder."


def build_simulation_report(simulation_result: dict) -> dict:
    """Aggregate caught vs. missed statistics overall, by category, and for escaped cases."""
    scheme = simulation_result["scheme"]
    base_number = simulation_result["base_number"]
    selected_types = simulation_result["selected_types"]
    cases = simulation_result["cases"]

    summary_rows: list[dict] = []
    escaped_cases: list[dict] = []

    for err_type in selected_types:
        type_cases = [c for c in cases if c["error_type"] == err_type]
        tested = len(type_cases)
        caught = sum(1 for c in type_cases if c["caught"])
        missed = tested - caught
        detection_rate = (caught / tested * 100.0) if tested > 0 else None

        summary_rows.append(
            {
                "error_type": err_type,
                "tested": tested,
                "caught": caught,
                "missed": missed,
                "detection_rate": detection_rate,
            }
        )

    for c in cases:
        if c["escaped"]:
            escaped_cases.append(
                {
                    **c,
                    "reason": explain_escape(scheme, c),
                }
            )

    total_tested = len(cases)
    total_caught = sum(1 for c in cases if c["caught"])
    total_missed = total_tested - total_caught
    overall_detection_rate = (
        (total_caught / total_tested * 100.0) if total_tested > 0 else None
    )

    return {
        "scheme": scheme,
        "base_number": base_number,
        "total_tested": total_tested,
        "total_caught": total_caught,
        "total_missed": total_missed,
        "overall_detection_rate": overall_detection_rate,
        "summary_rows": summary_rows,
        "escaped_cases": escaped_cases,
    }


def format_text_report(report: dict) -> str:
    """Render a clean, readable plain-text summary of the simulation report."""
    lines: list[str] = [
        f"=== Error Simulation Report: {report['scheme']} ===",
        f"Base Valid Number: {report['base_number']}",
    ]

    overall_rate = report["overall_detection_rate"]
    rate_str = f"{overall_rate:.2f}%" if overall_rate is not None else "N/A (0 tests)"
    lines.append(
        f"Overall: {report['total_caught']}/{report['total_tested']} caught "
        f"({report['total_missed']} missed) | Detection Rate: {rate_str}"
    )
    lines.append("")
    lines.append("By Error Category:")

    for row in report["summary_rows"]:
        if row["tested"] == 0:
            lines.append(f"  - {row['error_type']}: 0 applicable test cases (N/A)")
        else:
            lines.append(
                f"  - {row['error_type']}: {row['caught']}/{row['tested']} caught, "
                f"{row['missed']} missed ({row['detection_rate']:.2f}%)"
            )

    lines.append("")
    escaped = report["escaped_cases"]
    lines.append(f"Escaped (Undetected) Mutations: {len(escaped)}")
    for item in escaped[:25]:
        lines.append(
            f"  * [{item['error_type']}] {item['mutated']} ({item['detail']}) -> {item['reason']}"
        )
    if len(escaped) > 25:
        lines.append(f"  ... and {len(escaped) - 25} more escaped cases.")

    return "\n".join(lines)