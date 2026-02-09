import csv
from psycopg2.extras import execute_batch
from psycopg2.extensions import connection
import logging
from db.get_connection import get_connection

def main(conn: connection, output_csv_file_path: str):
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
    try:
        with get_connection() as conn:
            main(conn, "inventory_mock_data.csv")
    except Exception as e:
        raise
