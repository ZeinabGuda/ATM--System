from datetime import datetime
from decimal import Decimal, InvalidOperation
import hashlib
import hmac
import os
import secrets

DAILY_WITHDRAW_LIMIT = Decimal("3000.00")
MAX_PIN_ATTEMPTS = 3
STATEMENT_FILE = "atm_statement.txt"


def hash_pin(pin: str, salt_hex: str) -> str:
    salt = bytes.fromhex(salt_hex)
    digest = hashlib.pbkdf2_hmac("sha256", pin.encode("utf-8"), salt, 100_000)
    return digest.hex()


def load_pin_credentials() -> tuple[str, str]:
    """
    Loads PIN hash and salt from environment variables.
    If absent, generates an ephemeral session credential instead of hardcoding a PIN.
    """
    pin_hash = os.getenv("ATM_PIN_HASH")
    pin_salt = os.getenv("ATM_PIN_SALT")
    if pin_hash and pin_salt:
        return pin_hash, pin_salt

    ephemeral_pin = os.getenv("ATM_DEV_PIN")
    if not ephemeral_pin:
        ephemeral_pin = f"{secrets.randbelow(10000):04d}"
        print(
            "[Notice] ATM_PIN_HASH / ATM_PIN_SALT not set. "
            f"Ephemeral session PIN generated for local testing: {ephemeral_pin}"
        )
    salt_hex = secrets.token_hex(16)
    return hash_pin(ephemeral_pin, salt_hex), salt_hex


def verify_pin(expected_hash: str, salt_hex: str) -> bool:
    print(f"Policy: Invalid or non-numeric entries count toward the {MAX_PIN_ATTEMPTS}-attempt limit.")
    attempts = 0

    while attempts < MAX_PIN_ATTEMPTS:
        user_pin = input("Enter PIN: ").strip()
        attempts += 1
        remaining = MAX_PIN_ATTEMPTS - attempts

        if not user_pin.isdigit():
            print(f"Invalid format (counted as attempt). Attempts remaining: {remaining}")
            continue

        candidate_hash = hash_pin(user_pin, salt_hex)
        if hmac.compare_digest(candidate_hash, expected_hash):
            print("PIN verified.")
            return True

        print(f"Wrong PIN. Attempts remaining: {remaining}")

    print("Card locked due to too many failed attempts.")
    return False


def get_positive_amount(prompt: str) -> Decimal | None:
    raw = input(prompt).strip()
    try:
        amount = Decimal(raw)
    except InvalidOperation:
        print("Invalid number.")
        return None

    if amount.is_nan() or amount.is_infinite() or amount <= Decimal("0"):
        print("Amount must be greater than zero.")
        return None

    return amount.quantize(Decimal("0.01"))


def record_transaction(history: list[str], entry: str) -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    history.append(f"[{timestamp}] {entry}")


def append_statement(history: list[str], balance: Decimal, session_start: str) -> None:
    session_end = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(STATEMENT_FILE, "a", encoding="utf-8") as file:
        file.write("\n" + "=" * 44 + "\n")
        file.write(f"SESSION START: {session_start}\n")
        file.write("-" * 44 + "\n")
        if history:
            for item in history:
                file.write(item + "\n")
        else:
            file.write("No transactions recorded in this session.\n")
        file.write("-" * 44 + "\n")
        file.write(f"Final Balance: {balance:.2f}\n")
        file.write(f"SESSION END:   {session_end}\n")
        file.write("=" * 44 + "\n")
    print(f"Statement appended to {STATEMENT_FILE}")


def run_atm() -> None:
    expected_hash, salt_hex = load_pin_credentials()
    balance = Decimal("5000.00")
    withdrawn_today = Decimal("0.00")
    history: list[str] = []
    session_start = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if not verify_pin(expected_hash, salt_hex):
        append_statement(history, balance, session_start)
        return

    while True:
        print("\n1 - Check balance")
        print("2 - Withdraw")
        print("3 - Deposit")
        print("4 - Transaction history")
        print("5 - Exit")

        choice = input("Choose: ").strip()

        if choice == "1":
            print(f"Current balance: {balance:.2f}")

        elif choice == "2":
            amount = get_positive_amount("Enter withdrawal amount: ")
            if amount is None:
                continue
            if amount > balance:
                print("Insufficient funds.")
            elif withdrawn_today + amount > DAILY_WITHDRAW_LIMIT:
                remaining_limit = DAILY_WITHDRAW_LIMIT - withdrawn_today
                print(f"Daily limit exceeded. Remaining limit today: {remaining_limit:.2f}")
            else:
                balance -= amount
                withdrawn_today += amount
                record_transaction(history, f"Withdraw: -{amount:.2f} | Balance: {balance:.2f}")
                print(f"Withdrawal successful. New balance: {balance:.2f}")

        elif choice == "3":
            amount = get_positive_amount("Enter deposit amount: ")
            if amount is None:
                continue
            balance += amount
            record_transaction(history, f"Deposit: +{amount:.2f} | Balance: {balance:.2f}")
            print(f"Deposit successful. New balance: {balance:.2f}")

        elif choice == "4":
            if not history:
                print("No transactions in this session.")
            else:
                print("\n--- Transaction History ---")
                for item in history:
                    print(item)

        elif choice == "5":
            append_statement(history, balance, session_start)
            print("Thank you for using our bank.")
            break

        else:
            print("Invalid choice.")


if __name__ == "__main__":
    run_atm()
        
        