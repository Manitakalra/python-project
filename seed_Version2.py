from bank.models import create_account, list_accounts, deposit, get_account

def seed():
    print("Seeding sample accounts...")
    alice = create_account("Alice", 100.0)
    bob = create_account("Bob", 50.0)
    carol = create_account("Carol", 0.0)
    # some sample transactions
    deposit(alice, 25.0, note="Paycheck")
    deposit(bob, 10.0, note="Gift")
    print("Created accounts:")
    for a in list_accounts():
        print(f"[{a['id']}] {a['owner']} - Balance {a['balance']:.2f}")

if __name__ == '__main__':
    seed()