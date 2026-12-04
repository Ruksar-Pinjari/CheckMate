from CheckMate.validator import validate_number


SUPPORTED_ERROR_TYPES = (
    "Single-Digit Substitution",
    "Adjacent Transposition",
    "Twin Error",
)


def generate_single_digit_substitutions(valid_number: str) -> list[dict]:
    """Change each digit at index i to every other digit 0..9 (9 * N candidates)."""
    mutations: list[dict] = []
    seen: set[str] = set()

    for idx, orig_char in enumerate(valid_number):
        for replacement in "0123456789":
            if replacement == orig_char:
                continue
            mutated = f"{valid_number[:idx]}{replacement}{valid_number[idx + 1:]}"
            if mutated != valid_number and mutated not in seen:
                seen.add(mutated)
                mutations.append(
                    {
                        "error_type": "Single-Digit Substitution",
                        "original": valid_number,
                        "mutated": mutated,
                        "position": idx + 1,
                        "detail": f"Pos {idx + 1}: '{orig_char}' -> '{replacement}'",
                    }
                )
    return mutations


def generate_adjacent_transpositions(valid_number: str) -> list[dict]:
    """Swap neighboring digits at (i, i+1) across all adjacent pairs (N - 1 pairs)."""
    mutations: list[dict] = []
    seen: set[str] = set()

    for idx in range(len(valid_number) - 1):
        left, right = valid_number[idx], valid_number[idx + 1]
        if left == right:
            continue
        mutated = f"{valid_number[:idx]}{right}{left}{valid_number[idx + 2:]}"
        if mutated != valid_number and mutated not in seen:
            seen.add(mutated)
            mutations.append(
                {
                    "error_type": "Adjacent Transposition",
                    "original": valid_number,
                    "mutated": mutated,
                    "position": idx + 1,
                    "detail": f"Swap pos {idx + 1} & {idx + 2}: '{left}{right}' -> '{right}{left}'",
                }
            )
    return mutations


def generate_twin_errors(valid_number: str) -> list[dict]:
    """Replace adjacent identical digits (d, d) with (d', d') where d' != d."""
    mutations: list[dict] = []
    seen: set[str] = set()

    for idx in range(len(valid_number) - 1):
        left, right = valid_number[idx], valid_number[idx + 1]
        if left != right:
            continue
        for replacement in "0123456789":
            if replacement == left:
                continue
            mutated = f"{valid_number[:idx]}{replacement}{replacement}{valid_number[idx + 2:]}"
            if mutated != valid_number and mutated not in seen:
                seen.add(mutated)
                mutations.append(
                    {
                        "error_type": "Twin Error",
                        "original": valid_number,
                        "mutated": mutated,
                        "position": idx + 1,
                        "detail": f"Twin pos {idx + 1}-{idx + 2}: '{left}{right}' -> '{replacement}{replacement}'",
                    }
                )
    return mutations


def simulate_typing_errors(
    scheme: str,
    full_number: str,
    selected_types: list[str] | None = None,
) -> dict:
    """Validate a base number, generate mutated variants, and run each through the validator."""
    base_result = validate_number(scheme, full_number)
    if not base_result["is_valid"]:
        raise ValueError(
            f"Cannot simulate typing errors on an already INVALID {scheme} number "
            f"({base_result['cleaned_number']}: expected check digit {base_result['expected_check']}, "
            f"got {base_result['actual_check']}). Provide a valid number first."
        )

    valid_num = base_result["cleaned_number"]
    active_types = list(SUPPORTED_ERROR_TYPES) if not selected_types else selected_types

    for err_type in active_types:
        if err_type not in SUPPORTED_ERROR_TYPES:
            raise ValueError(f"Unsupported error type: {err_type}")

    generators = {
        "Single-Digit Substitution": generate_single_digit_substitutions,
        "Adjacent Transposition": generate_adjacent_transpositions,
        "Twin Error": generate_twin_errors,
    }

    all_cases: list[dict] = []
    for err_type in active_types:
        raw_mutations = generators[err_type](valid_num)
        for item in raw_mutations:
            check_res = validate_number(scheme, item["mutated"])
            caught = not check_res["is_valid"]
            all_cases.append(
                {
                    **item,
                    "caught": caught,
                    "escaped": not caught,
                    "expected_check": check_res["expected_check"],
                    "actual_check": check_res["actual_check"],
                }
            )

    return {
        "scheme": scheme,
        "base_number": valid_num,
        "selected_types": active_types,
        "cases": all_cases,
    }