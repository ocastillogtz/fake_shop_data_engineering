import logging
from psycopg2.extensions import connection

def main(conn: connection) -> None:
    with conn.cursor() as cur:
        cur.execute("SELECT NOW();")
        result = str(cur.fetchone())
        logging.info(f"Found the following current time in the DB: {result}")

    logging.info("Oh yeah, Connection successful")


if __name__ == "__main__":
    main()
