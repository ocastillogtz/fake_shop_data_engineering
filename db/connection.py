
from psycopg2.extensions import connection
import dotenv
import sys
import os
import psycopg2
import logging

def confirmation_test(conn: connection) -> None:
    with conn.cursor() as cur:
        cur.execute("SELECT NOW();")
        result = str(cur.fetchone())
        logging.info(f"Found the following current time in the DB: {result}")

    logging.info("Oh yeah, Connection successful")


def get_connection():
    dotenv.load_dotenv()
    required_vars = [
        "SUPABASE_DB_HOST",
        "SUPABASE_DB_NAME",
        "SUPABASE_DB_USER",
        "SUPABASE_DB_PASSWORD",
    ]

    missing = [v for v in required_vars if not os.getenv(v)]
    if missing:
        logging.error(f"ohh noooo, Missing environment variables: {', '.join(missing)}")
        sys.exit(1)

    conn = psycopg2.connect(
        host=os.getenv("SUPABASE_DB_HOST"),
        dbname=os.getenv("SUPABASE_DB_NAME"),
        user=os.getenv("SUPABASE_DB_USER"),
        password=os.getenv("SUPABASE_DB_PASSWORD"),
        port=int(os.getenv("SUPABASE_DB_PORT")),
    )
    conn.autocommit = True
    return conn


if __name__ == "__main__":
    confirmation_test()
