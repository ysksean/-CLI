from rich.console import Console
from rich.table import Table

console = Console()


def render_add_feedback(description: str, category: str, amount: int, monthly_total: int) -> None:
    console.print(
        f"  [green]✓[/green] {category} | {description} | "
        f"₩{amount:,} | 이번 달 {category} ₩{monthly_total:,}"
    )


def render_list(rows: list[dict], month: str) -> None:
    if not rows:
        console.print(f"  {month} 기록이 없습니다.")
        return

    table = Table(title=f"{month} 지출 목록")
    table.add_column("ID", style="dim", width=5)
    table.add_column("날짜", width=12)
    table.add_column("설명")
    table.add_column("금액", justify="right")
    table.add_column("카테고리")

    for row in rows:
        created = row["created_at"][:16].replace("T", " ")
        cat_display = row["category"]
        if not row["corrected"]:
            cat_display += " ?"
        table.add_row(
            str(row["id"]),
            created,
            row["description"],
            f"₩{row['amount']:,}",
            cat_display,
        )

    console.print(table)


def render_summary(
    current: dict[str, int],
    previous: dict[str, int],
    month: str,
) -> None:
    total = sum(current.values())
    if total == 0:
        console.print(f"  {month} 기록이 없습니다.")
        return

    year, mon = month.split("-")
    title = f"{year}년 {int(mon)}월 지출 요약"

    table = Table(title=title)
    table.add_column("카테고리", width=8)
    table.add_column("금액", justify="right", width=12)
    table.add_column("비중", width=20)
    table.add_column("전월 대비", width=10)

    for category, amount in current.items():
        pct = amount / total * 100
        bar_len = int(pct / 10)
        bar = "█" * bar_len

        prev_amount = previous.get(category, 0)
        if prev_amount > 0:
            delta = (amount - prev_amount) / prev_amount * 100
            if delta > 0:
                delta_str = f"[red]↑ {delta:.0f}%[/red]"
            elif delta < 0:
                delta_str = f"[green]↓ {abs(delta):.0f}%[/green]"
            else:
                delta_str = "—"
        else:
            delta_str = "—"

        table.add_row(
            category,
            f"₩{amount:,}",
            f"{bar} {pct:.0f}%",
            delta_str,
        )

    table.add_section()
    table.add_row("[bold]합계[/bold]", f"[bold]₩{total:,}[/bold]", "", "")
    console.print(table)


def _prev_month(month: str) -> str:
    year, mon = map(int, month.split("-"))
    if mon == 1:
        return f"{year - 1}-12"
    return f"{year}-{mon - 1:02d}"
