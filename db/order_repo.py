from uuid import UUID


def create_order(
    cur,
    client_id: int | None,
    order_date,
    status: str,
    total_amount: float,
):
    cur.execute(
        """
        INSERT INTO purchase_order (
            client_id,
            order_date,
            status,
            total_amount,
            created_at,
            updated_at
        )
        VALUES (%s, %s, %s, %s, NOW(), NOW())
        RETURNING id, purchase_order_uuid
        """,
        (client_id, order_date, status, total_amount)
    )
    return cur.fetchone()


def add_order_item(
    cur,
    purchase_order_id: int,
    item_id: int,
    quantity: int,
    unit_price: float,
):
    cur.execute(
        """
        INSERT INTO purchase_order_item (
            purchase_order_id,
            item_id,
            quantity,
            unit_price_at_purchase,
            created_at,
            updated_at
        )
        VALUES (%s, %s, %s, %s, NOW(), NOW())
        ON CONFLICT (purchase_order_id, item_id) DO NOTHING
        """,
        (purchase_order_id, item_id, quantity, unit_price)
    )

def update_order_status(cur, order_uuid, status, incident=None):
    cur.execute(
        """
        UPDATE purchase_order
        SET status = %s,
            incident = %s,
            updated_at = NOW()
        WHERE purchase_order_uuid = %s
        """,
        (status, incident, order_uuid)
    )