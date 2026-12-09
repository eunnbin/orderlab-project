"""Level 5: CI 통과 후 GitHub Pages 에 배포할 정적 보고서를 생성한다."""

from pathlib import Path

from orderlab.csv_report import revenue_from_csv

DATA = Path("data/sample_orders.csv")
SITE = Path("site")


def build(data: Path = DATA, site: Path = SITE) -> Path:
    revenue = revenue_from_csv(data)
    site.mkdir(parents=True, exist_ok=True)
    index = site / "index.html"
    index.write_text(
        "<!DOCTYPE html>\n"
        '<html lang="ko"><head><meta charset="utf-8">'
        "<title>OrderLab Report</title></head><body>"
        f"<h1>OrderLab Report</h1><p>Revenue: {revenue:,} KRW</p>"
        "</body></html>\n",
        encoding="utf-8",
    )
    return index


if __name__ == "__main__":
    print(f"generated {build()}")
