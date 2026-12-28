# ATM CLI Simulator

A Python CLI ATM simulation focused on `Decimal` arithmetic, PBKDF2-HMAC PIN verification, input validation, and session statement logging.

> Local simulation only; not for production banking.



## Standard Library Imports
- `datetime` (`datetime`): Timestamps for transactions and session start/end.
- `decimal` (`Decimal`, `InvalidOperation`): Exact monetary math and validation.
- `hashlib`: PBKDF2-HMAC-SHA256 PIN hashing.
- `hmac`: Constant-time digest comparison (`compare_digest`).
- `os`: Environment variable lookup (`getenv`).
- `secrets`: Cryptographically secure random PIN/salt generation.

## Functions
- `hash_pin(pin, salt_hex)`: Derives a 100,000-iteration PBKDF2-HMAC-SHA256 hex digest.
- `load_pin_credentials()`: Loads `ATM_PIN_HASH`/`ATM_PIN_SALT` from env, or generates an ephemeral dev PIN/salt.
- `verify_pin(expected_hash, salt_hex)`: Enforces up to 3 attempts (invalid inputs count) with constant-time checks.
- `get_positive_amount(prompt)`: Parses, validates, and quantizes input to `0.01` `Decimal`.
- `record_transaction(history, entry)`: Appends a timestamped entry to the session list.
- `append_statement(history, balance, session_start)`: Appends the session report to `atm_statement.txt`.
- `run_atm()`: Runs the auth gate, menu loop, daily withdrawal limit (`3000.00`), and statement export.

## Run
```bash
python atm.py
```
## Demo Screenshot
![CLI Demo](screenshots/dome.png)

Optional env vars: `ATM_DEV_PIN`, or `ATM_PIN_HASH` + `ATM_PIN_SALT`.

## Limitations
- Balance (`5000.00`) and `withdrawn_today` reset each session.
- Ephemeral mode generates a fresh salt per run.
- No `pytest` suite yet (CLI I/O is coupled inside `run_atm`).