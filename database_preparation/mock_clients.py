import random
from datetime import datetime, timedelta
from faker import Faker
from psycopg2.extras import execute_values
from psycopg2.extensions import connection
from db.connection import get_connection
import pandas as pd

fake = Faker()

CLIENT_INSERT_SQL = """
INSERT INTO client (
    name,
    email,
    address,
    state,
    region,
    created_at,
    updated_at
)
VALUES %s
"""

US_REGIONS = {
    "New England": ["ME", "NH", "VT", "MA", "RI", "CT"],
    "Mid-Atlantic": ["NY", "NJ", "PA"],
    "Midwest": ["OH", "MI", "IN", "IL", "WI", "MN", "IA", "MO"],
    "South": ["DE", "MD", "VA", "WV", "KY", "NC", "SC", "TN", "GA", "FL"],
    "Texas": ["TX"],
    "Mountain": ["CO", "UT", "AZ", "NM", "NV", "ID", "MT", "WY"],
    "West Coast": ["CA", "OR", "WA"]
}

STATE_TO_REGION = {
    state: region
    for region, states in US_REGIONS.items()
    for state in states
}

STATE_WEIGHTS = {
    "CA": 12,
    "TX": 10,
    "FL": 9,
    "NY": 8,
    "IL": 6,
    "PA": 6,
    "OH": 5,
    "GA": 5,
    "NC": 5,
    "MI": 4,
    # smaller states
    "WY": 1,
    "VT": 1,
    "MT": 1
}

def weighted_state():
    return random.choices(
        list(STATE_WEIGHTS.keys()),
        weights=STATE_WEIGHTS.values(),
        k=1
    )[0]



def random_timestamp(start, end):
    delta = end - start
    return start + timedelta(seconds=random.randint(0, int(delta.total_seconds())))


def generate_single(anonymous_probability=0.3):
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
            "state": None,
            "region": None,
            "created_at": created_at,
            "updated_at": updated_at
        }


    state = weighted_state()  # or fake.state_abbr()
    region = STATE_TO_REGION.get(state, "Other")

    # or more controlled:
    city = fake.city()
    street = fake.street_address()
    zip_code = fake.zipcode()

    address = f"{street}, {city}, {state} {zip_code}"

    return {
        "name": fake.name(),
        "email": fake.unique.email(),
        "address": address,
        "state": state,
        "region": region,
        "created_at": created_at,
        "updated_at": updated_at
    }



def generate_many(n_clients, anonymous_probability=0.3, clients_csv_filename="mock_clients.csv"):

    clients = [
        generate_single(anonymous_probability)
        for _ in range(n_clients)
    ]
    df = pd.DataFrame(clients)
    df.to_csv(clients_csv_filename, index=False)


    return clients

def load(conn, clients, batch_size=500):
    cur = conn.cursor()

    for i in range(0, len(clients), batch_size):
        batch = clients[i:i + batch_size]

        rows = [
            (
                c["name"],
                c["email"],
                c["address"],
                c["state"],
                c["region"],
                c["created_at"],
                c["updated_at"]
            )
            for c in batch
        ]

        execute_values(cur, CLIENT_INSERT_SQL, rows)
        conn.commit()

    cur.close()



if __name__ == "__main__":
    try:
        with get_connection() as conn:
            clients = generate_many(1000,0.3)
            load(conn, clients, 100)
    except Exception as e:
        raise
