from confluent_kafka import Consumer

conf = {
    "bootstrap.servers": "localhost:19092",
    "group.id": "test-consumer",
    "auto.offset.reset": "earliest",
    "sasl.mechanisms": "SCRAM-SHA-256",
    "security.protocol": "SASL_PLAINTEXT",
    "sasl.username": "superuser",
    "sasl.password": "secretpassword"
}

consumer = Consumer(conf)
consumer.subscribe(["transactions"])

while True:
    msg = consumer.poll(1.0)
    if msg is None:
        continue
    if msg.error():
        print("Consumer error:", msg.error())
        continue
    print("Received message:", msg.value().decode("utf-8"))