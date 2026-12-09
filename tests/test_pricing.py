import pytest

from orderlab.pricing import final_total, subtotal

# ---------- Level 1: subtotal ----------


def test_subtotal_normal():
    # Arrange
    price = 10_000
    quantity = 2
    # Act
    result = subtotal(price, quantity)
    # Assert
    assert result == 20_000


def test_subtotal_zero():
    assert subtotal(0, 3) == 0


def test_subtotal_negative():
    with pytest.raises(ValueError):
        subtotal(-100, 2)


def test_subtotal_negative_quantity():
    with pytest.raises(ValueError, match="negative input"):
        subtotal(100, -1)


# ---------- Level 2: final_total (할인 · 배송) ----------


@pytest.mark.parametrize(
    "price, qty, discount, expected",
    [
        (10_000, 2, 0, 23_000),  # 정상: 20,000 + 배송비
        (49_999, 1, 0, 52_999),  # 경계: 무료배송 기준 바로 아래
        (50_000, 1, 0, 50_000),  # 경계: 무료배송 기준
        (50_001, 1, 0, 50_001),  # 경계: 무료배송 기준 바로 위
        (10_000, 2, 10, 21_000),  # 할인 10% 후 18,000 + 배송비
        (60_000, 1, 20, 48_000 + 3_000),  # 할인 후 5만원 미만 -> 배송비
        (10_000, 2, 100, 0),  # 경계: 100% 할인 -> 0원은 배송비 없음
        (0, 5, 0, 0),  # 경계: 0원 주문은 배송비 없음
    ],
)
def test_final_total(price, qty, discount, expected):
    assert final_total(price, qty, discount) == expected


def test_discount_below_zero():
    with pytest.raises(ValueError):
        final_total(10_000, 2, -1)


def test_discount_over_100():
    with pytest.raises(ValueError, match="invalid discount"):
        final_total(10_000, 2, 101)


def test_final_total_keeps_subtotal_validation():
    # Level 1 회귀: 음수 가격은 final_total 에서도 거부
    with pytest.raises(ValueError, match="negative input"):
        final_total(-1, 1, 0)
