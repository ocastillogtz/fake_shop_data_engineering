from datetime import datetime
from typing import Optional
from uuid import UUID

from db.client_repo import get_client_by_email, insert_client


def identify_client(
    cur,
    email: Optional[str],
    name: Optional[str],
    address: Optional[str],
) -> tuple[UUID, bool]:
    """
    Returns (client_id, is_new_client)
    """

    if email:
        client = get_client_by_email(cur, email)
        if client:
            return client["client_uuid"], False

    # anonymous or new client
    client_id = insert_client(
        cur,
        name=name or "Anonymous",
        email=email,
        address=address,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )

    return client_id, True
