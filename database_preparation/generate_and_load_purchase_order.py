from psycopg2.extras import execute_values
import uuid
from datetime import datetime, timedelta
import random
import numpy as np
import pandas as pd
from psycopg2.extensions import connection
from db.get_connection import get_connection

PURCHASE_ORDER_SQL = """
INSERT INTO purchase_order (
    purchase_order_uuid,
    client_id,
    order_date,
    status,
    incident,
    total_amount,
    created_at,
    updated_at
)
VALUES %s
RETURNING id
"""

PURCHASE_ORDER_ITEM_SQL = """
INSERT INTO purchase_order_item (
    purchase_order_id,
    item_id,
    quantity,
    unit_price_at_purchase,
    created_at,
    updated_at
)
VALUES %s
"""

items_df = pd.read_csv("items_mock_data.csv")

items_catalog = [
    {
        "item_id": idx + 1,  # or fetch real item_id from DB
        "sku": row["sku"],
        "mean_price": float(row["unit_price"]),
        "velocity": row["abc_category"]
    }
    for idx, row in items_df.iterrows()
]

def quantity_by_velocity(velocity: str) -> int:
    if velocity == "A":
        return max(1, np.random.poisson(3))
    if velocity == "B":
        return max(1, np.random.poisson(1.5))
    return 1  # C

def vary_price(base_price: float, variation: float = 0.10) -> float:
    multiplier = random.uniform(1 - variation, 1 + variation)
    return round(base_price * multiplier, 2)

def random_order_status():
    r = random.random()
    if r < 0.85:
        return "completed", None
    elif r < 0.95:
        return "cancelled", "Payment failed"
    else:
        return "returned", "Customer return"

def random_timestamp(start, end):
    delta = end - start
    return start + timedelta(seconds=random.randint(0, int(delta.total_seconds())))

def insert_orders(conn, orders, batch_size=500):
    cur = conn.cursor()

    for i in range(0, len(orders), batch_size):
        batch = orders[i:i + batch_size]

        order_rows = [
            (
                o["purchase_order"]["purchase_order_uuid"],
                o["purchase_order"]["client_id"],
                o["purchase_order"]["order_date"],
                o["purchase_order"]["status"],
                o["purchase_order"]["incident"],
                o["purchase_order"]["total_amount"],
                o["purchase_order"]["created_at"],
                o["purchase_order"]["updated_at"]
            )
            for o in batch
        ]

        execute_values(
            cur,
            PURCHASE_ORDER_SQL,
            order_rows
        )

        order_ids = [row[0] for row in cur.fetchall()]

        item_rows = []
        for order_id, order in zip(order_ids, batch):
            for item in order["purchase_order_items"]:
                item_rows.append((
                    order_id,
                    item["item_id"],
                    item["quantity"],
                    item["unit_price_at_purchase"],
                    item["created_at"],
                    item["updated_at"]
                ))

        execute_values(
            cur,
            PURCHASE_ORDER_ITEM_SQL,
            item_rows
        )

        conn.commit()

    cur.close()

def generate_orders(n_orders, client_ids, items_catalog):
    return [
        generate_purchase_order(random.choice(client_ids), items_catalog)
        for _ in range(n_orders)
    ]


def generate_purchase_order(client_id: int, items_catalog: list):
    now = datetime.utcnow()
    start_date = now - timedelta(days=365)

    order_date = random_timestamp(start_date, now)
    created_at = order_date + timedelta(minutes=random.randint(1, 30))
    updated_at = created_at + timedelta(minutes=random.randint(1, 90))

    status, incident = random_order_status()

    selected_items = random.sample(
        items_catalog,
        k=random.randint(1, min(5, len(items_catalog)))
    )

    total_amount = 0.0
    order_items = []

    for item in selected_items:
        qty = quantity_by_velocity(item["velocity"])
        unit_price = vary_price(item["mean_price"])

        total_amount += qty * unit_price

        order_items.append({
            "item_id": item["item_id"],
            "quantity": qty,
            "unit_price_at_purchase": unit_price,
            "created_at": created_at,
            "updated_at": updated_at
        })

    return {
        "purchase_order": {
            "purchase_order_uuid": str(uuid.uuid4()),
            "client_id": client_id,
            "order_date": order_date,
            "status": status,
            "incident": incident,
            "total_amount": round(total_amount, 2),
            "created_at": created_at,
            "updated_at": updated_at
        },
        "purchase_order_items": order_items
    }
def main(conn:connection, orders_number:int,clients_number:int) -> None:

    orders = generate_orders(
        n_orders=orders_number,
        client_ids=[x for x in range(1,clients_number)],
        items_catalog=items_catalog
    )

    insert_orders(conn, orders)

if __name__ == "__main__":
    try:
        with get_connection() as conn:
            main(conn,50000,2000)
    except Exception as e:
        raise
