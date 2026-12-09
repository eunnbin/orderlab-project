"""Level 1-2: 가격 · 수량 계산과 할인 · 배송 규칙."""
import os


def subtotal(unit_price: int, quantity: int) -> int:
    """단가 × 수량. 음수 입력은 거부한다."""
    if unit_price < 0 or quantity < 0:
        raise ValueError("negative input")
    return unit_price * quantity
