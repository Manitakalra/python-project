import sys
from bank import models
from bank.db import init_db

def print_menu():
    print("""
Bank Management System
1) Create account
2) List accounts
3) Show account
4) Deposit
5) Withdraw
6) Transfer
7) Transaction history
0) Exit
""")

def input_float(prompt: str) -> float:
    while True:
        try:
            return float(input(prompt).strip())
        except ValueError:
            print("Please enter a valid number.")

def main():
    init_db()
    while True:
        print_menu()
        choice = input("Choose an option: ").strip()
        if choice == "1":
            owner = input("Owner name: ").strip()
            initial = input_float("Initial deposit (0 for none): ")
            acc_id = models.create_account(owner, initial)
            print(f"Created account {acc_id} for {owner} with balance {initial:.2f}")
        elif choice == "2":
            accounts = models.list_accounts()
            if not accounts:
                print("No accounts found.")
            else:
                for a in accounts:
                    print(f"[{a['id']}] {a['owner']} - Balance: {a['balance']:.2f}")
        elif choice == "3":
            aid = int(input("Account id: ").strip())
            acc = models.get_account(aid)
            if not acc:
                print("Account not found.")
            else:
                print(f"Account {acc['id']} - Owner: {acc['owner']} - Balance: {acc['balance']:.2f} - Created: {acc['created_at']}")
        elif choice == "4":
            aid = int(input("Account id: ").strip())
            amount = input_float("Amount to deposit: ")
            try:
                new_bal = models.deposit(aid, amount)
                print(f"Deposit successful. New balance: {new_bal:.2f}")
            except Exception as e:
                print("Error:", e)
        elif choice == "5":
            aid = int(input("Account id: ").strip())
            amount = input_float("Amount to withdraw: ")
            try:
                new_bal = models.withdraw(aid, amount)
                print(f"Withdrawal successful. New balance: {new_bal:.2f}")
            except Exception as e:
                print("Error:", e)
        elif choice == "6":
            from_id = int(input("From account id: ").strip())
            to_id = int(input("To account id: ").strip())
            amount = input_float("Amount to transfer: ")
            try:
                res = models.transfer(from_id, to_id, amount)
                print(f"Transfer successful. From balance: {res['from_balance']:.2f}, To balance: {res['to_balance']:.2f}")
            except Exception as e:
                print("Error:", e)
        elif choice == "7":
            aid = int(input("Account id: ").strip())
            txs = models.get_transactions(aid)
            if not txs:
                print("No transactions.")
            else:
                for t in txs:
                    print(f"[{t['created_at']}] {t['type']} {t['amount']:.2f} => balance {t['balance_after']:.2f} ({t['note']})")
        elif choice == "0":
            print("Goodbye.")
            sys.exit(0)
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()