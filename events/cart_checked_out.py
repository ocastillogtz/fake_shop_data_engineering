from datetime import datetime
from typing import List, Optional

from events.schemas import CartCheckedOutEvent, CartItem
from services.order_service import checkout_cart


def handle_cart_checked_out(
    cur,
    items: List[dict],
    client_email: Optional[str],
):
    order_uuid = checkout_cart(
        cur=cur,
        items=items,
        client_id=None,  # client may be anonymous for now
    )

    return CartCheckedOutEvent(
        event_type="CartCheckedOut",
        order_id=order_uuid,
        client_email=client_email,
        items=[
            CartItem(
                item_id=i["item_id"],
                quantity=i["quantity"],
                unit_price=i["unit_price"],
            )
            for i in items
        ],
        occurred_at=datetime.utcnow(),
    )
