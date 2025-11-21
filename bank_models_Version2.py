from typing import List, Optional, Dict, Any
from .db import get_connection, init_db
import datetime

# Ensure DB exists
init_db()

def create_account(owner: str, initial_deposit: float = 0.0, db_path: Optional[str] = None) -> int:
    conn = get_connection(db_path)
    cur = conn.cursor()
    cur.execute("INSERT INTO accounts (owner, balance) VALUES (?, ?)", (owner, float(initial_deposit)))
    account_id = cur.lastrowid

    # initial transaction if deposit > 0
    if initial_deposit > 0:
        cur.execute(
            "INSERT INTO transactions (account_id, type, amount, balance_after, note) VALUES (?, ?, ?, ?, ?)",
            (account_id, "deposit", float(initial_deposit), float(initial_deposit), "Initial deposit"),
        )

    conn.commit()
    conn.close()
    return account_id

def get_account(account_id: int, db_path: Optional[str] = None) -> Optional[Dict[str, Any]]:
    conn = get_connection(db_path)
    cur = conn.cursor()
    cur.execute("SELECT * FROM accounts WHERE id = ?", (account_id,))
    row = cur.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None

def list_accounts(db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_connection(db_path)
    cur = conn.cursor()
    cur.execute("SELECT * FROM accounts ORDER BY id")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def _add_transaction(cur, account_id: int, tx_type: str, amount: float, balance_after: float, note: Optional[str]):
    cur.execute(
        "INSERT INTO transactions (account_id, type, amount, balance_after, note) VALUES (?, ?, ?, ?, ?)",
        (account_id, tx_type, amount, balance_after, note),
    )

def deposit(account_id: int, amount: float, note: Optional[str] = None, db_path: Optional[str] = None) -> float:
    if amount <= 0:
        raise ValueError("Deposit amount must be positive")
    conn = get_connection(db_path)
    cur = conn.cursor()
    cur.execute("SELECT balance FROM accounts WHERE id = ?", (account_id,))
    row = cur.fetchone()
    if not row:
        conn.close()
        raise ValueError("Account not found")
    balance = row["balance"] + float(amount)
    cur.execute("UPDATE accounts SET balance = ? WHERE id = ?", (balance, account_id))
    _add_transaction(cur, account_id, "deposit", float(amount), balance, note)
    conn.commit()
    conn.close()
    return balance

def withdraw(account_id: int, amount: float, note: Optional[str] = None, db_path: Optional[str] = None) -> float:
    if amount <= 0:
        raise ValueError("Withdrawal amount must be positive")
    conn = get_connection(db_path)
    cur = conn.cursor()
    cur.execute("SELECT balance FROM accounts WHERE id = ?", (account_id,))
    row = cur.fetchone()
    if not row:
        conn.close()
        raise ValueError("Account not found")
    if row["balance"] < amount:
        conn.close()
        raise ValueError("Insufficient funds")
    balance = row["balance"] - float(amount)
    cur.execute("UPDATE accounts SET balance = ? WHERE id = ?", (balance, account_id))
    _add_transaction(cur, account_id, "withdraw", float(amount), balance, note)
    conn.commit()
    conn.close()
    return balance

def transfer(from_account_id: int, to_account_id: int, amount: float, note: Optional[str] = None, db_path: Optional[str] = None) -> Dict[str, float]:
    if amount <= 0:
        raise ValueError("Transfer amount must be positive")
    conn = get_connection(db_path)
    cur = conn.cursor()

    # Begin transaction
    cur.execute("SELECT balance FROM accounts WHERE id = ?", (from_account_id,))
    from_row = cur.fetchone()
    cur.execute("SELECT balance FROM accounts WHERE id = ?", (to_account_id,))
    to_row = cur.fetchone()

    if not from_row or not to_row:
        conn.rollback()
        conn.close()
        raise ValueError("One or both accounts not found")

    if from_row["balance"] < amount:
        conn.rollback()
        conn.close()
        raise ValueError("Insufficient funds in source account")

    new_from_balance = from_row["balance"] - float(amount)
    new_to_balance = to_row["balance"] + float(amount)

    cur.execute("UPDATE accounts SET balance = ? WHERE id = ?", (new_from_balance, from_account_id))
    cur.execute("UPDATE accounts SET balance = ? WHERE id = ?", (new_to_balance, to_account_id))

    _add_transaction(cur, from_account_id, "transfer_out", float(amount), new_from_balance, f"To account {to_account_id}: {note or ''}")
    _add_transaction(cur, to_account_id, "transfer_in", float(amount), new_to_balance, f"From account {from_account_id}: {note or ''}")

    conn.commit()
    conn.close()
    return {"from_balance": new_from_balance, "to_balance": new_to_balance}

def get_transactions(account_id: int, limit: int = 100, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_connection(db_path)
    cur = conn.cursor()
    cur.execute("SELECT * FROM transactions WHERE account_id = ? ORDER BY created_at DESC LIMIT ?", (account_id, limit))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]