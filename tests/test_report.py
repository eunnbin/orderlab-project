from generate_report import build


def test_report_contains_revenue(tmp_path, sample_csv):
    # Level 5 회귀 테스트: 보고서에 집계 금액이 들어가는지 확인
    index = build(data=sample_csv, site=tmp_path / "site")
    html = index.read_text(encoding="utf-8")
    assert index.name == "index.html"
    assert "<h1>OrderLab Report</h1>" in html
    assert "Revenue: 35,000 KRW" in html


def test_report_with_sample_data(tmp_path):
    index = build(site=tmp_path / "site")
    assert "Revenue: 82,000 KRW" in index.read_text(encoding="utf-8")
