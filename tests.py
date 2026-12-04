import unittest

from CheckMate.reporter import build_simulation_report, format_text_report
from CheckMate.simulator import (
    generate_adjacent_transpositions,
    generate_single_digit_substitutions,
    generate_twin_errors,
    simulate_typing_errors,
)

from CheckMate.validator import (
    SCHEME_EAN_13,
    SCHEME_LUHN,
    SCHEME_UPC_A,
    calculate_check_digit,
    ean_13_breakdown,
    get_supported_schemes,
    luhn_breakdown,
    resolve_scheme,
    sanitize_digits,
    upc_a_breakdown,
    validate_number,
)

class TestValidator(unittest.TestCase):
    def test_supported_schemes_contains_prd1_algorithms(self) -> None:
        schemes = get_supported_schemes()
        self.assertIn("Luhn (Mod 10)", schemes)
        self.assertIn("UPC-A (12-digit)", schemes)
        self.assertIn("EAN-13 (13-digit)", schemes)

    def test_sanitize_digits_strips_spaces_and_hyphens(self) -> None:
        self.assertEqual(sanitize_digits(" 7992-7398-713 "), "79927398713")
        self.assertEqual(sanitize_digits("036000-29145-2"), "036000291452")

    def test_sanitize_digits_rejects_empty_and_non_digits(self) -> None:
        for bad in ["", "   ", "---", "1234-ABCD-5678", "12.34", "+79927398713"]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    sanitize_digits(bad)

    def test_luhn_breakdown_and_validation(self) -> None:
        # Payload "7992739871" -> check digit 3 -> full "79927398713"
        check_digit, steps = luhn_breakdown("7992739871")
        self.assertEqual(check_digit, 3)
        self.assertTrue(any("- 9 =" in line for line in steps))

        valid_res = validate_number("Luhn (Mod 10)", "79927398713")
        self.assertTrue(valid_res["is_valid"])
        self.assertEqual(valid_res["expected_check"], 3)
        self.assertEqual(valid_res["actual_check"], 3)

        invalid_res = validate_number("Luhn (Mod 10)", "79927398714")
        self.assertFalse(invalid_res["is_valid"])
        self.assertEqual(invalid_res["expected_check"], 3)
        self.assertEqual(invalid_res["actual_check"], 4)

    def test_upc_a_breakdown_and_length_guards(self) -> None:
        check_digit, steps = upc_a_breakdown("03600029145")
        self.assertEqual(check_digit, 2)
        self.assertEqual(len(steps), 4)

        calc = calculate_check_digit("UPC-A (12-digit)", "03600029145")
        self.assertEqual(calc["full_number"], "036000291452")

        res = validate_number("UPC-A (12-digit)", "036000291452")
        self.assertTrue(res["is_valid"])

        for wrong_len_payload in ["0360002914", "036000291452"]:
            with self.subTest(payload=wrong_len_payload):
                with self.assertRaises(ValueError):
                    calculate_check_digit("UPC-A (12-digit)", wrong_len_payload)

        with self.assertRaises(ValueError):
            validate_number("UPC-A (12-digit)", "03600029145")

    def test_ean_13_breakdown_and_length_guards(self) -> None:
        check_digit, steps = ean_13_breakdown("400638133393")
        self.assertEqual(check_digit, 1)
        self.assertEqual(len(steps), 3)

        calc = calculate_check_digit("EAN-13 (13-digit)", "400638133393")
        self.assertEqual(calc["full_number"], "4006381333931")

        res = validate_number("EAN-13 (13-digit)", "4006381333931")
        self.assertTrue(res["is_valid"])

        with self.assertRaises(ValueError):
            calculate_check_digit("EAN-13 (13-digit)", "40063813339")

        with self.assertRaises(ValueError):
            validate_number("EAN-13 (13-digit)", "400638133393")

    def test_invalid_scheme_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            validate_number("Unknown Scheme", "123456")
        with self.assertRaises(ValueError):
            calculate_check_digit("Unknown Scheme", "12345")

    def test_scheme_aliases_and_sixteen_digit_luhn_card(self) -> None:
        self.assertEqual(resolve_scheme("Luhn 10"), SCHEME_LUHN)
        self.assertEqual(resolve_scheme("16-digit card"), SCHEME_LUHN)

        payload_15 = "453201511283036"
        calc = calculate_check_digit("Luhn 10", payload_15)
        self.assertEqual(calc["scheme"], SCHEME_LUHN)
        self.assertEqual(len(calc["full_number"]), 16)

        validated = validate_number("16-digit card", calc["full_number"])
        self.assertTrue(validated["is_valid"])


class TestSimulatorAndReporter(unittest.TestCase):
    def test_simulate_rejects_invalid_base_number(self) -> None:
        with self.assertRaises(ValueError):
            simulate_typing_errors("Luhn (Mod 10)", "79927398714")

    def test_mutations_exclude_original_and_avoid_duplicates(self) -> None:
        base = "036000291452"
        subs = generate_single_digit_substitutions(base)
        trans = generate_adjacent_transpositions(base)
        twins = generate_twin_errors(base)

        for group in (subs, trans, twins):
            mutated_values = [item["mutated"] for item in group]
            self.assertNotIn(base, mutated_values)
            self.assertEqual(len(mutated_values), len(set(mutated_values)))

    def test_twin_error_zero_cases_no_division_by_zero(self) -> None:
        # "123463" is a valid Luhn number with no adjacent identical digits.
        sim = simulate_typing_errors("Luhn (Mod 10)", "123463", ["Twin Error"])
        report = build_simulation_report(sim)
        self.assertEqual(report["total_tested"], 0)
        self.assertIsNone(report["overall_detection_rate"])
        text = format_text_report(report)
        self.assertIn("N/A (0 tests)", text)

    def test_report_counts_and_escape_detection(self) -> None:
        sim = simulate_typing_errors("UPC-A (12-digit)", "036000291452")
        report = build_simulation_report(sim)
        self.assertEqual(
            report["total_tested"],
            report["total_caught"] + report["total_missed"],
        )
        self.assertGreater(report["total_caught"], 0)

        sum_by_category = sum(row["tested"] for row in report["summary_rows"])
        self.assertEqual(sum_by_category, report["total_tested"])

        for escaped_item in report["escaped_cases"]:
            self.assertTrue(escaped_item["escaped"])
            self.assertFalse(escaped_item["caught"])
            self.assertTrue(len(escaped_item["reason"]) > 0)

    def test_ean13_with_twin_digits_includes_twin_errors(self) -> None:
        # "4006381333931" has 3 adjacent twin pairs ('00', '33', '33') * 9 replacements = 27 cases
        sim = simulate_typing_errors("EAN-13 (13-digit)", "4006381333931", ["Twin Error"])
        report = build_simulation_report(sim)
        self.assertEqual(report["total_tested"], 27)
        self.assertIsNotNone(report["overall_detection_rate"])


if __name__ == "__main__":
    unittest.main()