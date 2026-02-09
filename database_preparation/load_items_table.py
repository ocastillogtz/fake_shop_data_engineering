import csv
from psycopg2.extras import execute_batch
import logging
from db.get_connection import get_connection

def main(conn, item_data_input_csv_path: str):
    """
    Loads item data from a CSV file into the item table.
    Assumes supplier_id already exists in the supplier table.
    """

    insert_sql = """
        INSERT INTO item (
            supplier_id,
            sku,
            name,
            description,
            unit_price,
            abc_category,
            created_at,
            updated_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """

    with open(item_data_input_csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)


        rows = [
            (
                int(row["supplier_id"]),
                row["sku"],
                row["name"],
                row["description"],
                float(row["unit_price"]),
                row["abc_category"],
                row["created_at"],
                row["updated_at"],
            )
            for row in reader
        ]

    with conn.cursor() as cur:
        execute_batch(cur, insert_sql, rows, page_size=200)

    conn.commit()
    logging.info(f"Ohh yeah, Loaded {len(rows)} items")


if __name__ == "__main__":
    try:
        with get_connection() as conn:
            main(conn, "items_mock_data.csv")
    except Exception as e:
        raise
