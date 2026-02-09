from datetime import datetime

from events.schemas import (
    InventoryReserveRequestedEvent,
    InventoryReservedEvent,
    InventoryRejectedEvent,
)
from inventory_service import reserve_inventory


def handle_inventory_reserve_requested(cur, event_payload):
    success = reserve_inventory(
        cur=cur,
        items=event_payload["items"],
    )

    if success:
        return InventoryReservedEvent(
            event_type="InventoryReserved",
            order_id=event_payload["order_id"],
            occurred_at=datetime.utcnow(),
        )

    return InventoryRejectedEvent(
        event_type="InventoryRejected",
        order_id=event_payload["order_id"],
        reason="Insufficient stock",
        occurred_at=datetime.utcnow(),
    )
