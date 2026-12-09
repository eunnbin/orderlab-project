import pytest

from orderlab.pricing import subtotal

# ---------- Level 1: subtotal ----------


def test_subtotal_normal():
    # Arrange
    price = 10_000
    quantity = 2
    # Act
    result = subtotal(price, quantity)
    # Assert
    assert result == 30_000


def test_subtotal_zero():
    assert subtotal(0, 3) == 0


def test_subtotal_negative():
    with pytest.raises(ValueError):
        subtotal(-100, 2)
