"""Level 3: CSV 주문 데이터 매출 집계."""

import csv
from pathlib import Path


def revenue_from_csv(path: str | Path) -> int:
    """price, quantity 열을 가진 CSV 의 총매출(가격 × 수량 합계)을 반환한다."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = csv.DictReader(f)
        return sum(int(row["price"]) * int(row["quantity"]) for row in rows)
