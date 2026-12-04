# CheckMate
A barcode validator 
Offline Checksum Validation & Calculation: Validates full numbers and computes check digits from payloads without relying on external web APIs or network calls.

Supported Schemes:

Luhn (Mod 10): Used for payment cards, IMEIs, and variable-length numbers with a trailing check digit.

UPC-A (12-digit): 11 payload digits plus 1 check digit using alternating weights of 3 and 1.

EAN-13 (13-digit): 12 payload digits plus 1 check digit using alternating weights of 1 and 3.

Step-by-Step Breakdowns: Exposes intermediate sums, folding/weighting steps, and expected vs. actual check digits for debugging and viva explanations.

Typing-Error Simulation & Reporting: Generates realistic typos (single-digit substitutions, adjacent transpositions, and twin-digit errors), measures detection rates, and highlights escaped ("trap") cases that still pass checksum verification.

Dual Interfaces: Includes a Streamlit web app (app.py) and a CLI (cli.py), backed by a unittest suite (tests.py).

Project Structure
Plaintext
CheckMate/
├── app.py          # Streamlit frontend UI and session state handling
├── cli.py          # Command-line interface for validation, calculation, and simulation
├── validator.py    # Input sanitization, scheme resolution, breakdown traces, and validation logic
├── simulator.py    # Mutation generators and typing-error simulation runner
├── reporter.py     # Simulation metrics aggregation and plain-text report formatting
└── tests.py        # Unit tests for validator, simulator, and reporter modules
How Frontend and Backend Connect
CheckMate runs locally in a single Python process with no external APIs or remote servers:

Direct Python Imports: app.py and cli.py import functions directly from validator.py, simulator.py, and reporter.py.

Session State (st.session_state): In app.py, sample loader buttons and text inputs sync through st.session_state across Streamlit reruns before invoking backend functions.

Setup & Running Commands
1. Navigate to the Project Folder
Bash
cd "/Users/ruksarpinjari/Documents/fast batch/CheckMate"
2. Run the Streamlit Web App
Bash
python3 -m streamlit run app.py
3. Run Unit Tests
Bash
python3 -m unittest -b tests.py
4. Run CLI Commands
Bash
# Validate a number
python3 cli.py validate "Luhn (Mod 10)" 79927398713

# Calculate a check digit from a payload
python3 cli.py calc "UPC-A (12-digit)" 03600029145

# Run typing-error simulation
python3 cli.py sim "EAN-13 (13-digit)" 4006381333931
Notes & Limitations
No External Catalog Lookup: CheckMate verifies mathematical checksum integrity only; product names, prices, brands, or live account/device records are not fetched from external databases.

IMEI vs. IMEISV: Standard 15-digit IMEIs use Luhn over the first 14 digits to compute the 15th check digit; 16-digit IMEISVs include a software version rather than a standard Luhn check digit.
