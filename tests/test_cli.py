import pytest
from click.testing import CliRunner
from gemma import db
from gemma.cli import cli


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    test_db_path = tmp_path / "test.db"
    monkeypatch.setattr(db, "DB_PATH", test_db_path)
    yield test_db_path


@pytest.fixture
def runner():
    return CliRunner()


def test_add_and_feedback(runner):
    result = runner.invoke(cli, ["add", "스타벅스 아메리카노", "6500"])
    assert result.exit_code == 0
    assert "식비" in result.output
    assert "6,500" in result.output


def test_add_empty_description(runner):
    result = runner.invoke(cli, ["add", "  ", "5000"])
    assert result.exit_code != 0


def test_add_zero_amount(runner):
    result = runner.invoke(cli, ["add", "테스트", "0"])
    assert result.exit_code != 0


def test_list_empty(runner):
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "기록이 없습니다" in result.output


def test_list_with_data(runner):
    runner.invoke(cli, ["add", "커피", "5000"])
    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "커피" in result.output


def test_summary_empty(runner):
    result = runner.invoke(cli, ["summary"])
    assert result.exit_code == 0
    assert "기록이 없습니다" in result.output


def test_summary_with_data(runner):
    runner.invoke(cli, ["add", "커피", "5000"])
    runner.invoke(cli, ["add", "택시", "12000"])
    result = runner.invoke(cli, ["summary"])
    assert result.exit_code == 0
    assert "식비" in result.output
    assert "교통" in result.output


def test_fix_valid(runner):
    runner.invoke(cli, ["add", "알수없음", "3000"])
    result = runner.invoke(cli, ["fix", "1", "식비"])
    assert result.exit_code == 0
    assert "식비" in result.output


def test_fix_invalid_category(runner):
    runner.invoke(cli, ["add", "테스트", "1000"])
    result = runner.invoke(cli, ["fix", "1", "존재안함"])
    assert result.exit_code != 0
    assert "허용 카테고리" in result.output


def test_fix_nonexistent_id(runner):
    result = runner.invoke(cli, ["fix", "9999", "식비"])
    assert result.exit_code != 0


def test_delete_valid(runner):
    runner.invoke(cli, ["add", "삭제테스트", "1000"])
    result = runner.invoke(cli, ["delete", "1"])
    assert result.exit_code == 0
    assert "삭제 완료" in result.output


def test_delete_nonexistent(runner):
    result = runner.invoke(cli, ["delete", "9999"])
    assert result.exit_code != 0


def test_month_format_validation(runner):
    result = runner.invoke(cli, ["list", "--month", "04"])
    assert result.exit_code != 0
    assert "YYYY-MM" in result.output
