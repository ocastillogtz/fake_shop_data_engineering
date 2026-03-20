import json
from confluent_kafka import Consumer

from handlers.client import handle_client_identified
from handlers.inventory import handle_inventory_reservation
from handlers.order import handle_order_creation

conf = {
    "bootstrap.servers": "localhost:19092",
    "group.id": "checkout-consumer-group",
    "auto.offset.reset": "earliest",
    "sasl.mechanisms": "SCRAM-SHA-256",
    "security.protocol": "SASL_PLAINTEXT",
    "sasl.username": "superuser",
    "sasl.password": "secretpassword",
    "enable.auto.commit": False,   # IMPORTANT for correctness
}

consumer = Consumer(conf)

consumer.subscribe(["checkout-requests"])

try:
    while True:
        msg = consumer.poll(1.0)

        if msg is None:
            continue

        if msg.error():
            print("Consumer error:", msg.error())
            continue

        try:
            event = json.loads(msg.value().decode("utf-8"))
        except json.JSONDecodeError:
            print("Invalid JSON:", msg.value())
            consumer.commit(msg)
            continue

        event_type = event.get("event_type")

        if event_type == "CartCheckedOut":
            handle_client_identified(event)
            handle_inventory_reservation(event)
            handle_order_creation(event)
        else:
            print(f"Unknown event type: {event_type}")

        consumer.commit(msg)

finally:
    consumer.close()
