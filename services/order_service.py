from datetime import datetime
from typing import List, Optional

from db.order_repo import create_order, add_order_item


def checkout_cart(
    cur,
    items: List[dict],
    client_id: Optional[int] = None,
):
    """
    Creates a PENDING order and order items.
    """

    total_amount = sum(
        item["quantity"] * item["unit_price"]
        for item in items
    )

    order_id, order_uuid = create_order(
        cur,
        client_id=client_id,
        order_date=datetime.utcnow(),
        status="PENDING",
        total_amount=total_amount,
    )

    for item in items:
        add_order_item(
            cur,
            purchase_order_id=order_id,
            item_id=item["item_id"],
            quantity=item["quantity"],
            unit_price=item["unit_price"],
        )

    return order_uuid
