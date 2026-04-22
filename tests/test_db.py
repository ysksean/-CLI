import os
import pytest
from gemma import db


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    test_db_path = tmp_path / "test.db"
    monkeypatch.setattr(db, "DB_PATH", test_db_path)
    yield test_db_path


def test_add_and_list():
    pk = db.add_expense("스타벅스", 6500, "식비")
    assert pk == 1
    rows = db.list_expenses()
    assert len(rows) == 1
    assert rows[0]["description"] == "스타벅스"
    assert rows[0]["amount"] == 6500


def test_get_db_idempotent():
    db1 = db.get_db()
    db2 = db.get_db()
    assert "expenses" in db1.table_names()
    assert "expenses" in db2.table_names()


def test_fix_expense():
    pk = db.add_expense("테스트", 1000, "기타")
    assert db.fix_expense(pk, "식비")
    rows = db.list_expenses()
    assert rows[0]["category"] == "식비"
    assert rows[0]["corrected"] == 1


def test_fix_nonexistent():
    assert not db.fix_expense(9999, "식비")


def test_double_correction_uses_latest():
    db.add_expense("테스트 항목", 1000, "기타")
    pk1 = db.add_expense("테스트 항목", 2000, "기타")
    db.fix_expense(1, "식비")
    db.fix_expense(pk1, "교통")

    result = db.find_correction("테스트 항목")
    assert result == "교통"


def test_delete_expense():
    pk = db.add_expense("삭제 테스트", 5000, "쇼핑")
    assert db.delete_expense(pk)
    rows = db.list_expenses()
    assert len(rows) == 0


def test_delete_nonexistent():
    assert not db.delete_expense(9999)


def test_get_summary():
    db.add_expense("커피", 5000, "식비")
    db.add_expense("택시", 12000, "교통")
    db.add_expense("점심", 8000, "식비")

    summary = db.get_summary(db.datetime.now().strftime("%Y-%m"))
    assert summary["식비"] == 13000
    assert summary["교통"] == 12000


def test_monthly_total_for_category():
    db.add_expense("커피", 5000, "식비")
    db.add_expense("점심", 8000, "식비")
    db.add_expense("택시", 12000, "교통")

    total = db.get_monthly_total_for_category("식비")
    assert total == 13000


def test_empty_month_summary():
    summary = db.get_summary("2020-01")
    assert summary == {}
