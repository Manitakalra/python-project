# Bank Management System (Python)

A simple CLI-based Bank Management System written in Python that uses SQLite for persistent storage.

Features:
- Create accounts
- Deposit and withdraw money
- Transfer between accounts
- View balance and transaction history
- Persistent storage in a SQLite database
- Basic unit tests and a seed script for sample data

Requirements:
- Python 3.8+

No external packages required (uses Python standard library).

Quick start:
1. Initialize database (done automatically on first run) or optionally seed with sample data:
   - python seed.py
2. Run the CLI:
   - python app.py
3. Run tests:
   - python -m unittest discover

Project layout:
- app.py                : CLI interface
- bank/db.py            : Database initialization and connection helper
- bank/models.py        : Account and transaction operations
- seed.py               : Creates sample accounts
- tests/test_bank.py    : Unit tests
- README.md             : This file
- .gitignore            : Git ignore file