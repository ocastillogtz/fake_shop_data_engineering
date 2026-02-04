import pandas as pd
import psycopg2
from psycopg2.extensions import connection
from get_connection import get_connection

def main(conn: connection) -> None:

    df = pd.read_sql("SELECT * FROM supplier", conn)
    df.to_parquet("supplier.parquet", index=False)

    df = pd.read_sql("SELECT * FROM client", conn)
    df.to_parquet("client.parquet", index=False)

    df = pd.read_sql("SELECT * FROM inventory", conn)
    df.to_parquet("inventory.parquet", index=False)

    df = pd.read_sql("SELECT * FROM purchase_order", conn)
    df.to_parquet("purchase_order.parquet", index=False)

    df = pd.read_sql("SELECT * FROM purchase_order_item", conn)
    df.to_parquet("purchase_order_item.parquet", index=False)


if __name__ == "__main__":
    try:
        with get_connection() as conn:
            main(conn)
    except Exception as e:
        raise

