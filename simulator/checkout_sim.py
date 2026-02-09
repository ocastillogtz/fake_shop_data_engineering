import json
import random
import time
import uuid
from confluent_kafka import Producer

from simulator.config import (
    EVENT_RATE_PER_MINUTE,
    MAX_ITEMS_PER_CART,
    ANONYMOUS_CLIENT_PROB,
)
from simulator.item_sampler import sample_items
from simulator.client_sampler import sample_client


producer = Producer({
    "bootstrap.servers": "localhost:9092"
})


def run_simulation(item_catalog, existing_clients):
    mean_interval = 60 / EVENT_RATE_PER_MINUTE

    while True:
        sleep_time = random.expovariate(1 / mean_interval)
        time.sleep(sleep_time)

        items = sample_items(item_catalog, MAX_ITEMS_PER_CART)

        event = {
            "event_id": str(uuid.uuid4()),
            "event_type": "CheckoutRequested",
            "event_version": 1,
            "items": [
                {
                    "item_id": i["item_id"],
                    "quantity": random.randint(1, 3),
                    "unit_price": i["unit_price"],
                }
                for i in items
            ],
            "client_email": sample_client(
                existing_clients,
                ANONYMOUS_CLIENT_PROB,
            ),
        }

        producer.produce(
            topic="checkout-requests",
            key=event["event_id"].encode(),
            value=json.dumps(event).encode(),
        )
        producer.flush()

        print("Produced CheckoutRequested:", event["event_id"])