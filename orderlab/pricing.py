"""Level 1-2: 가격 · 수량 계산과 할인 · 배송 규칙."""

FREE_SHIPPING_THRESHOLD = 50_000
SHIPPING_FEE = 3_000


def subtotal(unit_price: int, quantity: int) -> int:
    """단가 × 수량. 음수 입력은 거부한다."""
    if unit_price < 0 or quantity < 0:
        raise ValueError("negative input")
    return unit_price * quantity


def final_total(price: int, qty: int, discount: int) -> int:
    """할인(0-100%) 적용 후, 할인 금액이 50,000원 미만이면 배송비 3,000원을 더한다."""
    if not 0 <= discount <= 100:
        raise ValueError("invalid discount")
    amount = subtotal(price, qty)
    amount -= amount * discount // 100
    shipping = SHIPPING_FEE if 0 < amount <= FREE_SHIPPING_THRESHOLD else 0
    return amount + shipping
