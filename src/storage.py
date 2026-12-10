"""SQLite persistence for budgets and transaction history (local demo data)."""
from __future__ import annotations
import sqlite3
from pathlib import Path
from datetime import date

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "smartfin.db"


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS profiles (
          user_id TEXT PRIMARY KEY, monthly_income REAL NOT NULL DEFAULT 0,
          updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS transactions (
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL,
          category TEXT NOT NULL, amount REAL NOT NULL CHECK(amount >= 0),
          note TEXT DEFAULT '', txn_date TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS goals (
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL,
          name TEXT NOT NULL, target REAL NOT NULL CHECK(target > 0),
          current REAL NOT NULL DEFAULT 0 CHECK(current >= 0), deadline TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS budgets (
          user_id TEXT NOT NULL, category TEXT NOT NULL, monthly_limit REAL NOT NULL CHECK(monthly_limit >= 0),
          PRIMARY KEY(user_id, category)
        );
        """)


def get_income(user_id="demo"):
    with connect() as con:
        row = con.execute("SELECT monthly_income FROM profiles WHERE user_id=?", (user_id,)).fetchone()
    return float(row[0]) if row else 0.0


def set_income(amount, user_id="demo"):
    with connect() as con:
        con.execute("INSERT INTO profiles(user_id,monthly_income) VALUES(?,?) ON CONFLICT(user_id) DO UPDATE SET monthly_income=excluded.monthly_income, updated_at=CURRENT_TIMESTAMP", (user_id, float(amount)))


def add_transaction(category, amount, note="", txn_date=None, user_id="demo"):
    with connect() as con:
        cur = con.execute("INSERT INTO transactions(user_id,category,amount,note,txn_date) VALUES(?,?,?,?,?)", (user_id, category.lower(), float(amount), note, txn_date or date.today().isoformat()))
        return cur.lastrowid


def update_transaction(txn_id, category, amount, note="", user_id="demo"):
    with connect() as con:
        cur = con.execute("UPDATE transactions SET category=?,amount=?,note=? WHERE id=? AND user_id=?", (category.lower(), float(amount), note, int(txn_id), user_id))
        return cur.rowcount > 0


def list_transactions(user_id="demo", month=None):
    query = "SELECT id,category,amount,note,txn_date FROM transactions WHERE user_id=?"
    args = [user_id]
    if month:
        query += " AND substr(txn_date,1,7)=?"; args.append(month)
    query += " ORDER BY txn_date DESC,id DESC"
    with connect() as con:
        return [dict(r) for r in con.execute(query, args).fetchall()]


def set_budget(category, limit_amount, user_id="demo"):
    with connect() as con:
        con.execute("INSERT INTO budgets(user_id,category,monthly_limit) VALUES(?,?,?) ON CONFLICT(user_id,category) DO UPDATE SET monthly_limit=excluded.monthly_limit", (user_id, category.lower(), float(limit_amount)))


def list_budgets(user_id="demo"):
    with connect() as con:
        return [dict(r) for r in con.execute("SELECT category,monthly_limit FROM budgets WHERE user_id=? ORDER BY category", (user_id,)).fetchall()]


def add_goal(name, target, current, deadline, user_id="demo"):
    with connect() as con:
        cur = con.execute("INSERT INTO goals(user_id,name,target,current,deadline) VALUES(?,?,?,?,?)", (user_id,name,float(target),float(current),deadline))
        return cur.lastrowid


def list_goals(user_id="demo"):
    with connect() as con:
        return [dict(r) for r in con.execute("SELECT id,name,target,current,deadline FROM goals WHERE user_id=? ORDER BY deadline", (user_id,)).fetchall()]
