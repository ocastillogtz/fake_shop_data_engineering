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


# Redpanda external broker
bootstrap_servers = "localhost:19092"

# Configure producer with SASL authentication
producer_conf = {
    "bootstrap.servers": bootstrap_servers,
    "sasl.mechanisms": "SCRAM-SHA-256",
    "security.protocol": "SASL_PLAINTEXT",  #don't do this if you have real data, please use enviroment variables.
    "sasl.username": "superuser",  #don't do this if you have real data, please use enviroment variables.
    "sasl.password": "secretpassword" #don't do this if you have real data, please use enviroment variables.
}

producer = Producer(producer_conf)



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

        print("Produced CheckoutRequested:", event)