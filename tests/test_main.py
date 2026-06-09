import pytest, sys
sys.path.insert(0, '..')
from main import BankAccount, SavingsAccount, CurrentAccount, TransactionType

def make_savings(name="Alice", deposit=5000, pin="1234"):
    return SavingsAccount(name, deposit, pin)

def test_account_creation():
    s = make_savings()
    assert s.holder_name == "Alice"
    assert s.balance == 5000

def test_deposit():
    s = make_savings()
    s.deposit(3000, "1234")
    assert s.balance == 8000

def test_withdraw():
    s = make_savings()
    s.withdraw(2000, "1234")
    assert s.balance == 3000

def test_invalid_pin():
    s = make_savings()
    with pytest.raises(PermissionError):
        s.withdraw(1000, "0000")

def test_insufficient_balance():
    s = make_savings()
    with pytest.raises(ValueError):
        s.withdraw(10000, "1234")

def test_min_balance_savings():
    s = make_savings(deposit=2000)
    with pytest.raises(ValueError):
        s.withdraw(1500, "1234")  # Would go below 1000 min

def test_private_attribute_protection():
    s = make_savings()
    original_balance = s.balance
    s.__balance = 999999  # Creates new attribute, doesn't affect private
    assert s.balance == original_balance  # Private still protected

def test_transfer():
    s1 = make_savings("Alice", 10000, "1234")
    s2 = make_savings("Bob",   5000,  "5678")
    initial_s1 = s1.balance
    s1.transfer(s2, 2000, "1234")
    assert s1.balance == initial_s1 - 2000
    assert s2.balance == 7000

def test_freeze_account():
    s = make_savings()
    s.freeze()
    assert s.is_frozen
    with pytest.raises(PermissionError):
        s.deposit(1000, "1234")

def test_invalid_initial_deposit():
    with pytest.raises(ValueError):
        SavingsAccount("Bob", 100, "1234")
