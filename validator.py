from typing import Callable


SCHEME_LUHN = "Luhn (Mod 10)"
SCHEME_UPC_A = "UPC-A (12-digit)"
SCHEME_EAN_13 = "EAN-13 (13-digit)"


def sanitize_digits(raw_value: str) -> str:
    """Strip spaces and hyphens, then verify the string contains only ASCII digits."""
    if not isinstance(raw_value, str):
        raise ValueError("Input must be a text string.")

    cleaned = raw_value.strip().replace("-", "").replace(" ", "")
    if not cleaned:
        raise ValueError("Input cannot be empty.")
    if not cleaned.isdigit():
        raise ValueError("Input must contain digits only (spaces and hyphens are allowed).")
    return cleaned


def luhn_breakdown(payload: str) -> tuple[int, list[str]]:
    """Calculate Luhn check digit for a payload and return (check_digit, step_lines)."""
    cleaned = sanitize_digits(payload)
    if not cleaned:
        raise ValueError("Payload cannot be empty for Luhn calculation.")

    digits = [int(ch) for ch in cleaned]
    total = 0
    steps: list[str] = []

    # Walk right-to-left: the digit immediately left of the check digit (rev_idx == 0) is doubled.
    for rev_idx, digit in enumerate(reversed(digits)):
        pos_from_right = rev_idx + 1
        if rev_idx % 2 == 0:
            doubled = digit * 2
            adjusted = doubled - 9 if doubled > 9 else doubled
            total += adjusted
            if doubled > 9:
                steps.append(
                    f"Right-pos {pos_from_right} (digit {digit}): {digit} x 2 = {doubled} -> {doubled} - 9 = {adjusted} (running sum: {total})"
                )
            else:
                steps.append(
                    f"Right-pos {pos_from_right} (digit {digit}): {digit} x 2 = {adjusted} (running sum: {total})"
                )
        else:
            total += digit
            steps.append(
                f"Right-pos {pos_from_right} (digit {digit}): {digit} x 1 = {digit} (running sum: {total})"
            )

    check_digit = (10 - (total % 10)) % 10
    steps.append(f"Total sum = {total} -> Check digit = (10 - ({total} % 10)) % 10 = {check_digit}")
    return check_digit, steps


def upc_a_breakdown(payload_11: str) -> tuple[int, list[str]]:
    """Calculate UPC-A check digit from an 11-digit payload and return (check_digit, step_lines)."""
    cleaned = sanitize_digits(payload_11)
    if len(cleaned) != 11:
        raise ValueError(f"UPC-A payload must be exactly 11 digits (got {len(cleaned)}).")

    odd_digits = [int(cleaned[i]) for i in range(0, 11, 2)]   # 1st, 3rd, 5th, 7th, 9th, 11th (weight 3)
    even_digits = [int(cleaned[i]) for i in range(1, 10, 2)]  # 2nd, 4th, 6th, 8th, 10th (weight 1)

    odd_sum = sum(odd_digits) * 3
    even_sum = sum(even_digits)
    total = odd_sum + even_sum
    check_digit = (10 - (total % 10)) % 10

    steps = [
        f"Odd positions (1,3,5,7,9,11) {odd_digits}: {sum(odd_digits)} x 3 = {odd_sum}",
        f"Even positions (2,4,6,8,10) {even_digits}: {sum(even_digits)} x 1 = {even_sum}",
        f"Weighted sum = {odd_sum} + {even_sum} = {total}",
        f"Check digit = (10 - ({total} % 10)) % 10 = {check_digit}",
    ]
    return check_digit, steps


def ean_13_breakdown(payload_12: str) -> tuple[int, list[str]]:
    """Calculate EAN-13 check digit from a 12-digit payload and return (check_digit, step_lines)."""
    cleaned = sanitize_digits(payload_12)
    if len(cleaned) != 12:
        raise ValueError(f"EAN-13 payload must be exactly 12 digits (got {len(cleaned)}).")

    total = 0
    weighted_terms: list[str] = []
    # In EAN-13, positions 1..12 alternate weights 1 and 3 from left to right.
    for idx, ch in enumerate(cleaned):
        digit = int(ch)
        weight = 1 if idx % 2 == 0 else 3
        term = digit * weight
        total += term
        weighted_terms.append(f"pos{idx + 1}({digit}x{weight}={term})")

    check_digit = (10 - (total % 10)) % 10
    steps = [
        "Weighted terms: " + ", ".join(weighted_terms),
        f"Weighted sum = {total}",
        f"Check digit = (10 - ({total} % 10)) % 10 = {check_digit}",
    ]
    return check_digit, steps


# Canonical scheme -> (exact_full_length_or_None, breakdown_fn)
_SCHEME_CONFIG: dict[str, tuple[int | None, Callable[[str], tuple[int, list[str]]]]] = {
    SCHEME_LUHN: (None, luhn_breakdown),
    SCHEME_UPC_A: (12, upc_a_breakdown),
    SCHEME_EAN_13: (13, ean_13_breakdown),
}

# Maps UI/CLI/caller variants to canonical scheme names
_SCHEME_ALIASES: dict[str, str] = {
    "luhn (mod 10)": SCHEME_LUHN,
    "luhn 10": SCHEME_LUHN,
    "luhn-10": SCHEME_LUHN,
    "mod 10": SCHEME_LUHN,
    "mod10": SCHEME_LUHN,
    "luhn": SCHEME_LUHN,
    "16-digit card": SCHEME_LUHN,
    "16-digit card (luhn)": SCHEME_LUHN,
    "card number (16-digit)": SCHEME_LUHN,
    "card (16-digit)": SCHEME_LUHN,
    "upc-a (12-digit)": SCHEME_UPC_A,
    "upc-a": SCHEME_UPC_A,
    "upca": SCHEME_UPC_A,
    "upc 12": SCHEME_UPC_A,
    "ean-13 (13-digit)": SCHEME_EAN_13,
    "ean-13": SCHEME_EAN_13,
    "ean13": SCHEME_EAN_13,
    "ean 13": SCHEME_EAN_13,
}


def resolve_scheme(scheme: str) -> str:
    """Resolve a scheme name or alias to its canonical scheme name."""
    if not isinstance(scheme, str):
        raise ValueError(f"Unsupported scheme: {scheme}")
    if scheme in _SCHEME_CONFIG:
        return scheme
    normalized = " ".join(scheme.strip().lower().split())
    if normalized in _SCHEME_ALIASES:
        return _SCHEME_ALIASES[normalized]
    raise ValueError(f"Unsupported scheme: {scheme}")


def get_supported_schemes() -> list[str]:
    """Return available canonical checksum scheme names."""
    return list(_SCHEME_CONFIG.keys())


def calculate_check_digit(scheme: str, payload: str) -> dict:
    """Compute the check digit for a payload under the selected scheme."""
    canonical_scheme = resolve_scheme(scheme)
    expected_full_len, breakdown_fn = _SCHEME_CONFIG[canonical_scheme]
    cleaned = sanitize_digits(payload)

    if expected_full_len is not None:
        required_payload_len = expected_full_len - 1
        if len(cleaned) != required_payload_len:
            raise ValueError(
                f"{canonical_scheme} requires {required_payload_len} payload digits to calculate the check digit (got {len(cleaned)})."
            )
    elif len(cleaned) < 1:
        raise ValueError("Enter at least 1 payload digit (e.g., 15 digits for a 16-digit card) to calculate a Luhn check digit.")

    check_digit, steps = breakdown_fn(cleaned)
    full_number = f"{cleaned}{check_digit}"

    return {
        "scheme": canonical_scheme,
        "payload": cleaned,
        "check_digit": check_digit,
        "full_number": full_number,
        "steps": steps,
    }


def validate_number(scheme: str, full_number: str) -> dict:
    """Validate a complete number against the selected checksum scheme."""
    canonical_scheme = resolve_scheme(scheme)
    expected_full_len, breakdown_fn = _SCHEME_CONFIG[canonical_scheme]
    cleaned = sanitize_digits(full_number)

    if expected_full_len is not None:
        if len(cleaned) != expected_full_len:
            raise ValueError(
                f"{canonical_scheme} requires exactly {expected_full_len} digits (got {len(cleaned)})."
            )
    elif len(cleaned) < 2:
        raise ValueError("Enter at least 2 digits (payload + check digit) for Luhn validation.")

    payload = cleaned[:-1]
    actual_check = int(cleaned[-1])
    expected_check, steps = breakdown_fn(payload)

    return {
        "scheme": canonical_scheme,
        "cleaned_number": cleaned,
        "payload": payload,
        "expected_check": expected_check,
        "actual_check": actual_check,
        "is_valid": expected_check == actual_check,
        "steps": steps,
    }