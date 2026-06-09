"""
OOP-Encapsulation-Banking-System — Bank Account Management
Concepts: Encapsulation, Data Hiding, Access Modifiers, Validation
Author  : Kushagra Bansal — Project Lab India
Run     : python main.py
"""
from datetime import datetime
from enum import Enum
import hashlib
import re

class TransactionType(Enum):
    DEPOSIT    = "DEPOSIT"
    WITHDRAWAL = "WITHDRAWAL"
    TRANSFER   = "TRANSFER"
    INTEREST   = "INTEREST"
    FEE        = "FEE"

class Transaction:
    """Immutable transaction record — encapsulation of financial event"""

    def __init__(self, t_type, amount, balance_after, description=""):
        self.__type         = t_type           # Private
        self.__amount       = amount           # Private
        self.__balance_after= balance_after    # Private
        self.__timestamp    = datetime.now()   # Private
        self.__description  = description      # Private

    # Read-only properties — no setter
    @property
    def type(self):        return self.__type
    @property
    def amount(self):      return self.__amount
    @property
    def balance_after(self):return self.__balance_after
    @property
    def timestamp(self):   return self.__timestamp
    @property
    def description(self): return self.__description

    def __str__(self):
        sign = "+" if self.__type in [TransactionType.DEPOSIT, TransactionType.INTEREST] else "-"
        return (f"  {self.__timestamp.strftime('%Y-%m-%d %H:%M:%S')}  "
                f"{self.__type.value:<12}  "
                f"{sign}₹{self.__amount:>10,.2f}  "
                f"Balance: ₹{self.__balance_after:>12,.2f}  "
                f"{self.__description}")


class BankAccount:
    """
    Demonstrates ENCAPSULATION:
    - Private attributes (name mangling with __)
    - Public interface via properties and methods
    - Data validation in setters
    - Controlled state changes
    """

    _account_counter = 100000  # Class-level auto-increment

    def __init__(self, holder_name, initial_deposit, pin):
        # Private attributes — cannot be accessed directly
        self.__account_number  = self.__generate_account_number()
        self.__holder_name     = self.__validate_name(holder_name)
        self.__balance         = 0.0
        self.__pin_hash        = self.__hash_pin(pin)
        self.__transactions    = []
        self.__is_frozen       = False
        self.__daily_limit     = 50000.0
        self.__daily_withdrawn = 0.0
        self.__last_reset_date = datetime.now().date()

        # Deposit initial amount
        if initial_deposit < 500:
            raise ValueError("Minimum initial deposit is ₹500")
        self._deposit_internal(initial_deposit, "Account opening deposit")

    # ── Private Methods ─────────────────────────────────────
    @staticmethod
    def __hash_pin(pin):
        """Never store PIN in plaintext"""
        if not (isinstance(pin, str) and len(pin) == 4 and pin.isdigit()):
            raise ValueError("PIN must be exactly 4 digits")
        return hashlib.sha256(pin.encode()).hexdigest()

    @staticmethod
    def __validate_name(name):
        if not name or len(name.strip()) < 2:
            raise ValueError("Name must be at least 2 characters")
        return name.strip().title()

    @classmethod
    def __generate_account_number(cls):
        cls._account_counter += 1
        return f"PLI{cls._account_counter:08d}"

    def __verify_pin(self, pin):
        return self.__pin_hash == hashlib.sha256(str(pin).encode()).hexdigest()

    def __check_daily_limit(self, amount):
        today = datetime.now().date()
        if today != self.__last_reset_date:
            self.__daily_withdrawn  = 0.0
            self.__last_reset_date  = today
        if self.__daily_withdrawn + amount > self.__daily_limit:
            raise ValueError(f"Daily withdrawal limit ₹{self.__daily_limit:,.2f} exceeded")

    def __log_transaction(self, t_type, amount, description):
        txn = Transaction(t_type, amount, self.__balance, description)
        self.__transactions.append(txn)
        return txn

    def _deposit_internal(self, amount, description="Deposit"):
        """Protected method — accessible to subclasses"""
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self.__balance += amount
        return self.__log_transaction(TransactionType.DEPOSIT, amount, description)

    # ── Public Interface ─────────────────────────────────────
    @property
    def account_number(self):
        """Read-only account number"""
        return self.__account_number

    @property
    def holder_name(self):
        return self.__holder_name

    @holder_name.setter
    def holder_name(self, name):
        """Validated setter"""
        self.__holder_name = self.__validate_name(name)

    @property
    def balance(self):
        """Read-only — cannot be set directly from outside"""
        return self.__balance

    @property
    def is_frozen(self):
        return self.__is_frozen

    @property
    def daily_limit(self):
        return self.__daily_limit

    @daily_limit.setter
    def daily_limit(self, limit):
        if not 1000 <= limit <= 200000:
            raise ValueError("Daily limit must be between ₹1,000 and ₹2,00,000")
        self.__daily_limit = limit

    def deposit(self, amount, pin):
        """Public deposit with authentication"""
        if not self.__verify_pin(str(pin)):
            raise PermissionError("Invalid PIN")
        if self.__is_frozen:
            raise PermissionError("Account is frozen")
        return self._deposit_internal(amount)

    def withdraw(self, amount, pin):
        """Public withdrawal with full validation"""
        if not self.__verify_pin(str(pin)):
            raise PermissionError("Invalid PIN")
        if self.__is_frozen:
            raise PermissionError("Account is frozen")
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if amount > self.__balance:
            raise ValueError(f"Insufficient balance. Available: ₹{self.__balance:,.2f}")
        self.__check_daily_limit(amount)
        self.__balance         -= amount
        self.__daily_withdrawn += amount
        return self.__log_transaction(TransactionType.WITHDRAWAL, amount, "Withdrawal")

    def transfer(self, target_account, amount, pin):
        """Transfer to another account"""
        self.withdraw(amount, pin)
        target_account._deposit_internal(amount, f"Transfer from {self.__account_number}")
        self.__log_transaction(TransactionType.TRANSFER, amount, f"Transfer to {target_account.account_number}")
        print(f"  🔁 Transferred ₹{amount:,.2f} → {target_account.account_number}")

    def freeze(self, reason="Security"):
        self.__is_frozen = True
        self.__log_transaction(TransactionType.FEE, 0, f"Account frozen: {reason}")

    def unfreeze(self, pin):
        if not self.__verify_pin(str(pin)):
            raise PermissionError("Invalid PIN")
        self.__is_frozen = False

    def change_pin(self, old_pin, new_pin):
        if not self.__verify_pin(str(old_pin)):
            raise PermissionError("Invalid current PIN")
        self.__pin_hash = self.__hash_pin(str(new_pin))
        print("  ✅ PIN changed successfully")

    def get_mini_statement(self, last_n=5):
        """Show last n transactions"""
        print(f"\n  {'─'*80}")
        print(f"  MINI STATEMENT | Account: {self.__account_number} | {self.__holder_name}")
        print(f"  {'─'*80}")
        for txn in self.__transactions[-last_n:]:
            print(txn)
        print(f"  {'─'*80}")
        print(f"  Current Balance: ₹{self.__balance:>12,.2f}")
        print(f"  {'─'*80}")

    def __str__(self):
        status = "🔒 FROZEN" if self.__is_frozen else "✅ ACTIVE"
        return (f"Account[{self.__account_number}] | {self.__holder_name} | "
                f"₹{self.__balance:,.2f} | {status}")

    def __repr__(self):
        return f"BankAccount(account={self.__account_number!r}, holder={self.__holder_name!r})"


class SavingsAccount(BankAccount):
    """Savings with interest calculation"""
    INTEREST_RATE = 0.04  # 4% per annum

    def __init__(self, holder_name, initial_deposit, pin, min_balance=1000):
        super().__init__(holder_name, initial_deposit, pin)
        self._min_balance = min_balance

    def apply_monthly_interest(self):
        interest = round(self.balance * self.INTEREST_RATE / 12, 2)
        self._deposit_internal(interest, f"Monthly interest @{self.INTEREST_RATE*100}% p.a.")
        print(f"  💰 Interest credited: ₹{interest:,.2f} to {self.account_number}")

    def withdraw(self, amount, pin):
        if self.balance - amount < self._min_balance:
            raise ValueError(f"Cannot go below minimum balance ₹{self._min_balance:,.2f}")
        return super().withdraw(amount, pin)


class CurrentAccount(BankAccount):
    """Current with overdraft facility"""

    def __init__(self, holder_name, initial_deposit, pin, overdraft_limit=25000):
        super().__init__(holder_name, initial_deposit, pin)
        self.__overdraft_limit = overdraft_limit

    def withdraw(self, amount, pin):
        if amount > self.balance + self.__overdraft_limit:
            raise ValueError(f"Exceeds overdraft limit of ₹{self.__overdraft_limit:,.2f}")
        # Bypass balance check in parent — use overdraft
        if amount <= 0: raise ValueError("Amount must be positive")
        # Direct internal operation since we override balance check
        print(f"  ⚠️  Using overdraft facility")
        return super().withdraw(min(amount, self.balance), pin)


if __name__ == "__main__":
    print("═"*65)
    print("  OOP Encapsulation — Bank Account Management System")
    print("  Project Lab India")
    print("═"*65)

    # Create accounts
    savings = SavingsAccount("Kushagra Bansal", 10000, "1234")
    current = CurrentAccount("Project Lab India", 50000, "5678")

    print(f"\n  {savings}")
    print(f"  {current}")

    # Operations
    savings.deposit(5000, "1234")
    savings.withdraw(2000, "1234")
    savings.apply_monthly_interest()
    savings.transfer(current, 3000, "1234")

    savings.get_mini_statement()
    current.get_mini_statement()

    # Test encapsulation
    print("\n  Testing Encapsulation:")
    try:
        savings.__balance = 999999  # Cannot access private
        print("  ❌ Private attribute accessed (should not happen)")
    except AttributeError:
        print("  ✅ Private attribute protected — encapsulation working!")

    try:
        savings.withdraw(1000, "9999")  # Wrong PIN
    except PermissionError as e:
        print(f"  ✅ Invalid PIN blocked: {e}")
