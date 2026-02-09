import json
from confluent_kafka import Producer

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

# Example event
event = {
  "event_type": "CheckoutRequested",
  "items": [
    {"item_id": 14, "quantity": 1, "unit_price": 1910.00},
    {"item_id": 1, "quantity": 4, "unit_price": 10.00}
  ],
  "client_email": "first@test.com"
}

# Send to topic
producer.produce(
    topic="transactions",
    value=json.dumps(event).encode("utf-8")
)

# Wait for all messages to be delivered
producer.flush()

print("Event sent successfully!")