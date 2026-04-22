import sqlite_utils
from pathlib import Path
from datetime import datetime
from typing import Optional

DB_PATH = Path.home() / ".gemma" / "expenses.db"


def get_db() -> sqlite_utils.Database:
    DB_PATH.parent.mkdir(exist_ok=True)
    db = sqlite_utils.Database(DB_PATH)
    if "expenses" not in db.table_names():
        db["expenses"].create(
            {
                "id": int,
                "description": str,
                "amount": int,
                "category": str,
                "corrected": int,
                "created_at": str,
            },
            pk="id",
        )
    return db


def add_expense(description: str, amount: int, category: str) -> int:
    db = get_db()
    row = {
        "description": description.strip(),
        "amount": amount,
        "category": category,
        "corrected": 0,
        "created_at": datetime.now().isoformat(),
    }
    db["expenses"].insert(row)
    last = db.execute("SELECT last_insert_rowid()").fetchone()[0]
    return last


def list_expenses(month: Optional[str] = None) -> list:
    db = get_db()
    if month is None:
        month = datetime.now().strftime("%Y-%m")
    rows = list(
        db["expenses"].rows_where(
            "created_at LIKE ?", [f"{month}%"], order_by="created_at"
        )
    )
    return rows


def get_summary(month: str) -> dict:
    db = get_db()
    results = {}
    for row in db.execute(
        "SELECT category, SUM(amount) as total FROM expenses "
        "WHERE created_at LIKE ? GROUP BY category ORDER BY total DESC",
        [f"{month}%"],
    ).fetchall():
        results[row[0]] = row[1]
    return results


def get_monthly_total_for_category(category: str, month: Optional[str] = None) -> int:
    db = get_db()
    if month is None:
        month = datetime.now().strftime("%Y-%m")
    row = db.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM expenses "
        "WHERE category = ? AND created_at LIKE ?",
        [category, f"{month}%"],
    ).fetchone()
    return row[0]


def fix_expense(expense_id: int, category: str) -> bool:
    db = get_db()
    rows = list(db["expenses"].rows_where("id = ?", [expense_id]))
    if not rows:
        return False
    db["expenses"].update(expense_id, {"category": category, "corrected": 1})
    return True


def delete_expense(expense_id: int) -> bool:
    db = get_db()
    rows = list(db["expenses"].rows_where("id = ?", [expense_id]))
    if not rows:
        return False
    db["expenses"].delete(expense_id)
    return True


def find_correction(description: str) -> Optional[str]:
    db = get_db()
    row = db.execute(
        "SELECT category FROM expenses "
        "WHERE description = ? AND corrected = 1 "
        "ORDER BY created_at DESC LIMIT 1",
        [description.strip()],
    ).fetchone()
    return row[0] if row else None
