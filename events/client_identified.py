from datetime import datetime
from uuid import UUID

from events.schemas import ClientIdentifiedEvent
from services.client_service import identify_client


def handle_client_identified(
    cur,
    order_id: UUID,
    email: str | None,
    name: str | None,
    address: str | None,
) -> ClientIdentifiedEvent:

    client_id, is_new = identify_client(
        cur=cur,
        email=email,
        name=name,
        address=address,
    )

    return ClientIdentifiedEvent(
        event_type="ClientIdentified",
        order_id=order_id,
        client_id=client_id,
        is_new_client=is_new,
        email=email,
        occurred_at=datetime.utcnow(),
    )
