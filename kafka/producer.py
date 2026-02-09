import json
from confluent_kafka import Producer


producer = Producer({
    "bootstrap.servers": "localhost:9092",
})


def publish_event(topic: str, event: dict):
    producer.produce(
        topic=topic,
        value=json.dumps(event).encode("utf-8"),
    )
    producer.flush()