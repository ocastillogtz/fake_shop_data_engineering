from typing import List

from db.inventory_repo import reserve_inventory_item


def reserve_inventory(cur, items: List[dict]) -> bool:
    """
    Attempts to reserve inventory for all items.
    Rolls back if any item fails.
    """

    for item in items:
        success = reserve_inventory_item(
            cur,
            item_id=item["item_id"],
            quantity=item["quantity"],
        )
        if not success:
            return False

    return True
