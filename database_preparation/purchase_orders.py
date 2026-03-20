from psycopg2.extras import execute_values
import uuid
from datetime import datetime, timedelta
import random
import numpy as np
import pandas as pd
from psycopg2.extensions import connection
from db.connection import get_connection
from typing import List, Dict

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


def smart_datetime(start_date, end_date):
    #Generate weighted random date
    delta_days = (end_date - start_date).days

    while True:
        random_day = start_date + timedelta(days=random.randint(0, delta_days))
        weekday = random_day.weekday()

        # Define weights of each weekday
        # Monday=0, Sunday=6
        weights = {
            0: 0.6,  # Monday
            1: 0.7,  # Tuesday
            2: 0.9,  # Wednesday
            3: 1.0,  # Thursday
            4: 1.0,  # Friday
            5: 1.0,  # Saturday
            6: 0.8  # Sunday
        }

        if random.random() < weights[weekday]:
            break

    # --- STEP 2: Generate normally distributed time ---

    mean_hour = 16
    std_dev = 3  # tweak for spread

    hour = np.random.normal(mean_hour, std_dev)

    # Clip to valid range
    hour = max(0, min(23.999, hour))

    h = int(hour)
    m = int((hour - h) * 60)
    s = int((((hour - h) * 60) - m) * 60)

    # --- Combine date + time ---

    return datetime(
        year=random_day.year,
        month=random_day.month,
        day=random_day.day,
        hour=h,
        minute=m,
        second=s
    )

def load(conn: connection, orders: List[Dict], batch_size=500):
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

def generate_orders(n_orders, client_ids, items_catalog,start_date: str):
    """
    Process a date string in YYYY-MM-DD format.

    Args:
        start_date: A string like "2000-08-15".
    """
    return [
        generate_purchase_order(random.choice(client_ids), items_catalog,start_date)
        for _ in range(n_orders)
    ]


def generate_purchase_order(client_id: int, items_catalog: list,start_date_str):
    now = datetime.utcnow()
    start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
    order_date = smart_datetime(start_date, now)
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
def generate(orders_number:int,clients_number:int, start_date: str, mock_purchase_orders_csv_filename="mock_purchase_orders.csv") -> List[Dict]:
    items_df = pd.read_csv("items_mock_data.csv")

    # generate the catalog with their item_id, which is not included in the begininng, additionally we rename some attributes.
    items_catalog = [
        {
            "item_id": idx + 1,  # or fetch real item_id from DB
            "sku": row["sku"],
            "mean_price": float(row["unit_price"]),
            "velocity": row["abc_category"]
        }
        for idx, row in items_df.iterrows()
    ]

    orders = generate_orders(
        n_orders=orders_number,
        client_ids=[x for x in range(1,clients_number)],
        items_catalog=items_catalog,
        start_date = start_date
    )

    df = pd.DataFrame(orders)
    df.to_csv(mock_purchase_orders_csv_filename, index=False)

    return orders


if __name__ == "__main__":
    try:
        with get_connection() as conn:
            orders = generate(50000,2000)
            load(conn, orders)
    except Exception as e:
        raise
