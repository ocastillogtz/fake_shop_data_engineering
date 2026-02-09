def reserve_inventory_item(cur, item_id: int, quantity: int) -> bool:
    """
    Atomically decrease inventory if enough stock exists.
    Returns True if successful.
    """

    cur.execute(
        """
        UPDATE inventory
        SET quantity_on_hand = quantity_on_hand - %s,
            last_updated = NOW()
        WHERE item_id = %s
          AND quantity_on_hand >= %s
        """,
        (quantity, item_id, quantity)
    )

    return cur.rowcount == 1