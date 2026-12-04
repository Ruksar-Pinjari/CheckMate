# import streamlit as st

# from reporter import build_simulation_report, format_text_report
# from simulator import SUPPORTED_ERROR_TYPES, simulate_typing_errors
# from validator import calculate_check_digit, get_supported_schemes, validate_number


# st.set_page_config(
#     page_title="Check-Digit Validator & Error Lab (PRD 1)",
#     page_icon="🔢",
#     layout="wide",
# )

# PRESETS = {
#     "Luhn (Mod 10)": {
#         "valid_full": "79927398713",
#         "payload": "7992739871",
#         "escape_demo": "4539091000000014",
#         "note": "Classic Luhn test number (79927398713) plus a card payload containing '09' for transposition demos.",
#     },
#     "UPC-A (12-digit)": {
#         "valid_full": "036000291452",
#         "payload": "03600029145",
#         "escape_demo": "016000291459",
#         "note": "12-digit retail barcode (11 payload digits + 1 check digit) with alternating weights 3 and 1.",
#     },
#     "EAN-13 (13-digit)": {
#         "valid_full": "4006381333931",
#         "payload": "400638133393",
#         "escape_demo": "4006381163937",
#         "note": "13-digit international barcode (12 payload digits + 1 check digit), including twin digits '33'.",
#     },
# }


# def init_state() -> None:
#     if "scheme" not in st.session_state:
#         st.session_state.scheme = "Luhn (Mod 10)"
#     if "validate_input" not in st.session_state:
#         st.session_state.validate_input = PRESETS["Luhn (Mod 10)"]["valid_full"]
#     if "calc_input" not in st.session_state:
#         st.session_state.calc_input = PRESETS["Luhn (Mod 10)"]["payload"]
#     if "sim_input" not in st.session_state:
#         st.session_state.sim_input = PRESETS["Luhn (Mod 10)"]["valid_full"]


# def apply_preset(kind: str) -> None:
#     scheme = st.session_state.scheme
#     preset = PRESETS[scheme]
#     if kind == "valid":
#         st.session_state.validate_input = preset["valid_full"]
#         st.session_state.sim_input = preset["valid_full"]
#         st.session_state.calc_input = preset["payload"]
#     elif kind == "escape_demo":
#         st.session_state.sim_input = preset["escape_demo"]
#         st.session_state.validate_input = preset["escape_demo"]


# init_state()

# st.title("Check-Digit Validator & Typing-Error Simulation Lab")
# st.caption("PRD 1 Base Edition — Luhn (Mod 10), UPC-A (12-digit), and EAN-13 (13-digit)")

# schemes = get_supported_schemes()
# selected_scheme = st.selectbox(
#     "Checksum Scheme",
#     options=schemes,
#     index=schemes.index(st.session_state.scheme) if st.session_state.scheme in schemes else 0,
# )
# st.session_state.scheme = selected_scheme

# st.info(PRESETS[selected_scheme]["note"])

# preset_col1, preset_col2, _ = st.columns([1.2, 1.4, 3.4])
# with preset_col1:
#     if st.button("Load Valid Sample", use_container_width=True):
#         apply_preset("valid")
#         st.rerun()
# with preset_col2:
#     if st.button("Load Escape-Demo Sample", use_container_width=True):
#         apply_preset("escape_demo")
#         st.rerun()

# st.divider()

# tab_validate, tab_calc, tab_sim = st.tabs(
#     ["Validate & Step-by-Step Trace", "Calculate Check Digit", "Typing-Error Simulator"]
# )

# with tab_validate:
#     st.subheader("Validate Complete Number")
#     raw_val = st.text_input(
#         "Enter full number (spaces and hyphens are stripped automatically)",
#         key="validate_input",
#     )
#     if st.button("Validate Number", type="primary"):
#         try:
#             result = validate_number(selected_scheme, raw_val)
#             c1, c2, c3 = st.columns(3)
#             c1.metric("Cleaned Digits", result["cleaned_number"])
#             c2.metric("Expected Check Digit", str(result["expected_check"]))
#             c3.metric("Actual Check Digit", str(result["actual_check"]))

#             if result["is_valid"]:
#                 st.success(f"VALID {result['scheme']} number.")
#             else:
#                 st.error(
#                     f"INVALID {result['scheme']} number: expected check digit "
#                     f"{result['expected_check']}, got {result['actual_check']}."
#                 )

#             st.markdown("**Step-by-Step Calculation Trace**")
#             for step in result["steps"]:
#                 st.code(step, language="text")
#         except ValueError as exc:
#             st.warning(str(exc))

# with tab_calc:
#     st.subheader("Calculate Check Digit From Payload")
#     raw_payload = st.text_input(
#         "Enter payload digits (11 for UPC-A, 12 for EAN-13, 1+ for Luhn)",
#         key="calc_input",
#     )
#     if st.button("Calculate Check Digit", type="primary"):
#         try:
#             calc_res = calculate_check_digit(selected_scheme, raw_payload)
#             m1, m2, m3 = st.columns(3)
#             m1.metric("Payload", calc_res["payload"])
#             m2.metric("Calculated Check Digit", str(calc_res["check_digit"]))
#             m3.metric("Complete Number", calc_res["full_number"])

#             st.markdown("**Step-by-Step Calculation Trace**")
#             for step in calc_res["steps"]:
#                 st.code(step, language="text")
#         except ValueError as exc:
#             st.warning(str(exc))

# with tab_sim:
#     st.subheader("Simulate Typing Errors & Inspect Escaped Cases")
#     sim_raw = st.text_input(
#         "Enter a valid number to mutate",
#         key="sim_input",
#     )
#     chosen_errors = st.multiselect(
#         "Error categories to simulate",
#         options=list(SUPPORTED_ERROR_TYPES),
#         default=list(SUPPORTED_ERROR_TYPES),
#     )

#     if st.button("Run Simulation", type="primary"):
#         try:
#             if not chosen_errors:
#                 st.warning("Select at least one error category to run the simulation.")
#             else:
#                 sim_data = simulate_typing_errors(selected_scheme, sim_raw, chosen_errors)
#                 report = build_simulation_report(sim_data)

#                 k1, k2, k3, k4 = st.columns(4)
#                 k1.metric("Variants Tested", str(report["total_tested"]))
#                 k2.metric("Caught", str(report["total_caught"]))
#                 k3.metric("Escaped (Missed)", str(report["total_missed"]))
#                 rate = report["overall_detection_rate"]
#                 k4.metric("Detection Rate", f"{rate:.2f}%" if rate is not None else "N/A")

#                 st.markdown("**Summary by Error Category**")
#                 table_rows = []
#                 for row in report["summary_rows"]:
#                     table_rows.append(
#                         {
#                             "Error Type": row["error_type"],
#                             "Tested": row["tested"],
#                             "Caught": row["caught"],
#                             "Missed": row["missed"],
#                             "Detection Rate": (
#                                 f"{row['detection_rate']:.2f}%"
#                                 if row["detection_rate"] is not None
#                                 else "N/A (0 cases)"
#                             ),
#                         }
#                     )
#                 st.dataframe(table_rows, use_container_width=True, hide_index=True)

#                 escaped = report["escaped_cases"]
#                 st.markdown(f"**Escaped Cases ({len(escaped)})**")
#                 if not escaped:
#                     st.success("No simulated typing errors slipped past validation for this input.")
#                 else:
#                     for item in escaped:
#                         st.warning(
#                             f"**{item['mutated']}** ({item['detail']}) — {item['reason']}"
#                         )

#                 with st.expander("Plain-Text Report Summary"):
#                     st.code(format_text_report(report), language="text")
#         except ValueError as exc:
#             st.warning(str(exc))

#v2
import streamlit as st

from CheckMate.reporter import build_simulation_report, format_text_report
from CheckMate.simulator import SUPPORTED_ERROR_TYPES, simulate_typing_errors
from CheckMate.validator import (
    SCHEME_EAN_13,
    SCHEME_LUHN,
    SCHEME_UPC_A,
    calculate_check_digit,
    get_supported_schemes,
    validate_number,
)


st.set_page_config(
    page_title="CheckMate ID",
    page_icon="🔍",
    layout="centered",
)

st.markdown(
    """
    <style>
    .hero-box {
        background: linear-gradient(135deg, #4f46e5 0%, #db2777 100%);
        padding: 1.8rem 1.4rem;
        border-radius: 18px;
        text-align: center;
        color: white;
        margin-bottom: 1.4rem;
    }
    .hero-title {
        font-size: 2rem;
        font-weight: 700;
        margin: 0;
    }
    .hero-sub {
        font-size: 1rem;
        opacity: 0.92;
        margin-top: 0.45rem;
    }
    .verdict-real {
        background: linear-gradient(135deg, #059669 0%, #047857 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 16px;
        text-align: center;
        margin-top: 1rem;
    }
    .verdict-fake {
        background: linear-gradient(135deg, #e11d48 0%, #be123c 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 16px;
        text-align: center;
        margin-top: 1rem;
    }
    .verdict-title {
        font-size: 1.75rem;
        font-weight: 700;
        margin: 0;
    }
    .verdict-desc {
        font-size: 0.98rem;
        margin-top: 0.4rem;
        opacity: 0.95;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

SCHEME_LABELS = {
    SCHEME_EAN_13: "EAN-13 (13-digit: packets, snacks, books)",
    SCHEME_UPC_A: "UPC-A (12-digit: retail barcode)",
    SCHEME_LUHN: "Luhn (Mod 10: 16-digit cards, IMEI)",
}

SAMPLES = {
    SCHEME_EAN_13: "4006381333931",
    SCHEME_UPC_A: "036000291452",
    SCHEME_LUHN: "4532015112830366",
}
VALID_SAMPLES = {
    SCHEME_EAN_13: "4006381333931",
    SCHEME_UPC_A: "036000291452",
    SCHEME_LUHN: "4532015112830366",
}

INVALID_SAMPLES = {
    SCHEME_EAN_13: "4006381333932",  
    SCHEME_UPC_A: "036000291453",    
    SCHEME_LUHN: "4532015112830367",   
}

st.markdown(
    """
    <div class="hero-box">
        <div class="hero-title">CheckMate ID</div>
        <div class="hero-sub">Enter a barcode, card, or ID number to see if its check digit matches.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

schemes = get_supported_schemes()
selected_scheme = st.selectbox(
    "Type of number",
    options=schemes,
    format_func=lambda s: SCHEME_LABELS.get(s, s),
)

col_valid, col_false = st.columns(2)
with col_valid:
    if st.button("Load Valid Sample", key="load_valid_sample", use_container_width=True):
        st.session_state["user_barcode"] = VALID_SAMPLES[selected_scheme]
with col_false:
    if st.button("Load False Sample", key="load_false_sample", use_container_width=True):
        st.session_state["user_barcode"] = INVALID_SAMPLES[selected_scheme]

barcode_input = st.text_input(
    "Enter number to check",
    key="user_barcode",
    placeholder="Paste or type a barcode, card, or ID number",
)

if st.button("Check Number", type="primary", use_container_width=True):
    try:
        res = validate_number(selected_scheme, barcode_input)
        if res["is_valid"]:
            st.markdown(
                f"""
                <div class="verdict-real">
                    <div class="verdict-title">Safe Move</div>
                    <div class="verdict-desc">
                        <b>{res['cleaned_number']}</b> passed the check digit test (check digit: <b>{res['actual_check']}</b>).
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"""
                <div class="verdict-fake">
                    <div class="verdict-title">Trap Detected</div>
                    <div class="verdict-desc">
                        <b>{res['cleaned_number']}</b> has check digit <b>{res['actual_check']}</b>, expected <b>{res['expected_check']}</b>.
                        This usually means a typo or a non-matching number.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with st.expander("Calculation steps"):
            for step in res["steps"]:
                st.text(step)

    except ValueError as err:
        st.warning(str(err))

st.write("")
st.divider()

with st.expander("More options: Generate check digit & error test"):
    tab_gen, tab_sim = st.tabs(["Generate Check Digit", "Error Simulation"])

    with tab_gen:
        payload_in = st.text_input(
            "Digits before the check digit",
            placeholder="e.g., 03600029145",
            key="gen_payload",
        )
        if st.button("Generate"):
            try:
                calc = calculate_check_digit(selected_scheme, payload_in)
                st.success(f"Full number: **{calc['full_number']}** (Check digit: **{calc['check_digit']}**)")
            except ValueError as err:
                st.warning(str(err))

    with tab_sim:
        sim_in = st.text_input(
            "Valid number to test",
            value=SAMPLES.get(selected_scheme, ""),
            key="sim_number",
        )
        if st.button("Run Test"):
            try:
                sim_data = simulate_typing_errors(selected_scheme, sim_in, list(SUPPORTED_ERROR_TYPES))
                report = build_simulation_report(sim_data)
                rate = report["overall_detection_rate"]
                rate_str = f"{rate:.1f}%" if rate is not None else "N/A"
                st.info(
                    f"Tested: **{report['total_tested']}** | "
                    f"Caught: **{report['total_caught']}** | "
                    f"Missed: **{report['total_missed']}** | "
                    f"Caught rate: **{rate_str}**"
                )
                st.dataframe(report["summary_rows"], use_container_width=True, hide_index=True)
                if report["escaped_cases"]:
                    st.markdown("**Missed cases:**")
                    for item in report["escaped_cases"]:
                        st.caption(f"`{item['mutated']}` ({item['error_type']}): {item['reason']}")
                st.code(format_text_report(report), language="text")
            except ValueError as err:
                st.warning(str(err))