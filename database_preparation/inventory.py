import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import csv
from psycopg2.extras import execute_batch
from psycopg2.extensions import connection
import logging


def generate(input_items_file_path:str,
         output_inventory_csv_file_path:str,
         super_a_item_category_stock_mean:int = 800,
         a_item_category_stock_mean:int = 50,
         b_item_category_stock_mean:int = 20,
         c_item_category_stock_mean:int = 5,
         starting_date_year:int = 2023,
         starting_date_month:int = 1,
         starting_date_day:int = 1):

    with open(input_items_file_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        items_rows = []
        for i,row in enumerate(reader):
            # you add 1 to the enumeration to create the item id from the table, which is an integer that starts at 1.
            items_rows.append((i+1,row["description"],row["abc_category"]))


    inventory_rows = []
    base_date = datetime(starting_date_year, starting_date_month, starting_date_day)

    for item_id, description, velocity in items_rows:


        # If the item is a string test then the stock is very high, if is not String Set then the quantity of the stock depends on the velocity
        if "String Set" in description:
            quantity = np.random.poisson(super_a_item_category_stock_mean)

        else:
            if velocity == "A":
                quantity = np.random.poisson(a_item_category_stock_mean)
            elif velocity == "B":
                quantity = np.random.poisson(b_item_category_stock_mean)
            else:
                quantity = np.random.poisson(c_item_category_stock_mean)



        last_updated = base_date + timedelta(days=random.randint(0, 365))

        inventory_rows.append({
            "item_id": item_id,
            "quantity_on_hand": int(quantity),
            "last_updated": last_updated.isoformat(sep=" ")
        })

    df = pd.DataFrame(inventory_rows)
    df.to_csv(output_inventory_csv_file_path, index=False)

    logging.info("oh yeah, inventory_mock_data.csv generated")



def load(conn: connection, output_csv_file_path: str):
    """
    Loads inventory data from a CSV file into the inventory table.
    Assumes item.id already exists (1..200).
    """

    insert_sql = """
        INSERT INTO inventory (
            item_id,
            quantity_on_hand,
            last_updated
        )
        VALUES (%s, %s, %s)
        ON CONFLICT (item_id) DO UPDATE
        SET
            quantity_on_hand = EXCLUDED.quantity_on_hand,
            last_updated = EXCLUDED.last_updated;
    """

    with open(output_csv_file_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        rows = [
            (
                int(row["item_id"]),
                int(row["quantity_on_hand"]),
                row["last_updated"],
            )
            for row in reader
        ]

    with conn.cursor() as cur:
        execute_batch(cur, insert_sql, rows, page_size=200)

    conn.commit()
    logging.info(f"ohhhh yeaahhhh, Loaded / updated inventory for {len(rows)} items")



if __name__ == "__main__":
    generate("items_mock_data.csv", "inventory_mock_data.csv")