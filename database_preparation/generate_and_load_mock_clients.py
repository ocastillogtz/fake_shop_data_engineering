import random
from datetime import datetime, timedelta
from faker import Faker
from psycopg2.extras import execute_values
from psycopg2.extensions import connection
from db.get_connection import get_connection

fake = Faker()

CLIENT_INSERT_SQL = """
INSERT INTO client (
    name,
    email,
    address,
    created_at,
    updated_at
)
VALUES %s
"""

def random_timestamp(start, end):
    delta = end - start
    return start + timedelta(seconds=random.randint(0, int(delta.total_seconds())))


def generate_client(anonymous_probability=0.3):
    now = datetime.utcnow()
    start_date = now - timedelta(days=730)  # 2 years of history

    created_at = random_timestamp(start_date, now)
    updated_at = created_at + timedelta(days=random.randint(0, 365))

    is_anonymous = random.random() < anonymous_probability

    if is_anonymous:
        return {
            "name": "Anonymous",
            "email": None,
            "address": None,
            "created_at": created_at,
            "updated_at": updated_at
        }

    return {
        "name": fake.name(),
        "email": fake.unique.email(),
        "address": fake.address().replace("\n", ", "),
        "created_at": created_at,
        "updated_at": updated_at
    }


def generate_clients(n_clients, anonymous_probability=0.3):
    return [
        generate_client(anonymous_probability)
        for _ in range(n_clients)
    ]

def insert_clients(conn, clients, batch_size=500):
    cur = conn.cursor()

    for i in range(0, len(clients), batch_size):
        batch = clients[i:i + batch_size]

        rows = [
            (
                c["name"],
                c["email"],
                c["address"],
                c["created_at"],
                c["updated_at"]
            )
            for c in batch
        ]

        execute_values(cur, CLIENT_INSERT_SQL, rows)
        conn.commit()

    cur.close()

def main(conn: connection, clients_number: int, anonymous_probability: float = 0.1) -> None:
    """

    :param clients_number: Amount of rows to be created that represent a client
    :param anonymous_probability: this is the probability of encounter an anonymous client
    :return:
    """
    clients = generate_clients(clients_number, anonymous_probability)
    insert_clients(conn, clients)

if __name__ == "__main__":
    try:
        with get_connection() as conn:
            main(conn,1000)
    except Exception as e:
        raise
