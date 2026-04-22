import re
import sys
from datetime import datetime

import click

from gemma import db, report
from gemma.categorizer import VALID_CATEGORIES, categorize
from gemma.report import _prev_month


def validate_month(ctx, param, value):
    if value is None:
        return None
    if not re.match(r"^\d{4}-\d{2}$", value):
        raise click.BadParameter("YYYY-MM 형식으로 입력해주세요 (예: 2026-04)")
    return value


@click.group()
def cli():
    """Gemma - 한국어 CLI 가계부 (가계부)"""
    pass


@cli.command()
@click.argument("description")
@click.argument("amount", type=int)
def add(description: str, amount: int):
    """지출 기록 추가 (자동 타임스탬프 + 자동 분류)"""
    desc = description.strip()
    if not desc:
        click.echo("설명을 입력해주세요.", err=True)
        sys.exit(1)
    if amount <= 0:
        click.echo("금액은 양의 정수여야 합니다.", err=True)
        sys.exit(1)

    try:
        category = categorize(desc)
        db.add_expense(desc, amount, category)
        month = datetime.now().strftime("%Y-%m")
        monthly_total = db.get_monthly_total_for_category(category, month)
        report.render_add_feedback(desc, category, amount, monthly_total)
    except (PermissionError, OSError) as e:
        click.echo(f"DB 접근 실패: {e}", err=True)
        sys.exit(1)


@cli.command("list")
@click.option("--month", default=None, callback=validate_month, help="조회할 월 (YYYY-MM)")
def list_cmd(month: str):
    """지출 목록 조회 (기본: 이번 달)"""
    try:
        if month is None:
            month = datetime.now().strftime("%Y-%m")
        rows = db.list_expenses(month)
        report.render_list(rows, month)
    except (PermissionError, OSError) as e:
        click.echo(f"DB 접근 실패: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option("--month", default=None, callback=validate_month, help="조회할 월 (YYYY-MM)")
def summary(month: str):
    """월별 카테고리 요약 리포트"""
    try:
        if month is None:
            month = datetime.now().strftime("%Y-%m")
        current = db.get_summary(month)
        prev = db.get_summary(_prev_month(month))
        report.render_summary(current, prev, month)
    except (PermissionError, OSError) as e:
        click.echo(f"DB 접근 실패: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("expense_id", type=int)
@click.argument("category")
def fix(expense_id: int, category: str):
    """카테고리 교정 (학습에 반영)"""
    if category not in VALID_CATEGORIES:
        valid = ", ".join(sorted(VALID_CATEGORIES))
        click.echo(f"허용 카테고리: {valid}", err=True)
        sys.exit(1)

    try:
        if not db.fix_expense(expense_id, category):
            click.echo("해당 id를 찾을 수 없습니다.", err=True)
            sys.exit(1)
        click.echo(f"  ✓ #{expense_id} → {category}")
    except (PermissionError, OSError) as e:
        click.echo(f"DB 접근 실패: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("expense_id", type=int)
def delete(expense_id: int):
    """지출 기록 삭제"""
    try:
        if not db.delete_expense(expense_id):
            click.echo("해당 id를 찾을 수 없습니다.", err=True)
            sys.exit(1)
        click.echo(f"  ✓ #{expense_id} 삭제 완료")
    except (PermissionError, OSError) as e:
        click.echo(f"DB 접근 실패: {e}", err=True)
        sys.exit(1)
