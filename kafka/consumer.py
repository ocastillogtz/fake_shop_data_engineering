from confluent_kafka import Consumer

conf = {
    "bootstrap.servers": "localhost:19092",  # external broker port
    "group.id": "checkout-consumer-group",
    "auto.offset.reset": "earliest",         # ensures you read existing messages
    "sasl.mechanisms": "SCRAM-SHA-256",
    "security.protocol": "SASL_PLAINTEXT",
    "sasl.username": "superuser",
    "sasl.password": "secretpassword"
}

consumer = Consumer(conf)

# Subscribe to your topic
consumer.subscribe(["transactions"])  # or whichever topic you sent events to

# Poll for messages
try:
    while True:
        msg = consumer.poll(1.0)  # timeout 1 second
        if msg is None:
            continue
        if msg.error():
            print("Consumer error:", msg.error())
            continue
        print("Received message:", msg.value().decode("utf-8"))
finally:
    consumer.close()
