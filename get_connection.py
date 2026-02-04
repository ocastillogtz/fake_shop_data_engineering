from dotenv import load_dotenv
import sys
import os
import psycopg2
import logging
def get_connection():
    load_dotenv()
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
