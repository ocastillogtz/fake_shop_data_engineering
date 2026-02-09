from db.get_connection import get_connection
from kafka.consumer import create_consumer, poll_message
from kafka.producer import publish_event
from events.inventory_reserve import handle_inventory_reserve_requested


consumer = create_consumer(
    group_id="inventory-service",
    topics=["cart-events"],
)


def run():
    conn = get_connection()

    while True:
        payload, msg = poll_message(consumer)

        if payload["event_type"] != "CartCheckedOut":
            consumer.commit(msg)
            continue

        try:
            with conn.cursor() as cur:
                event = handle_inventory_reserve_requested(cur, payload)

            conn.commit()

            publish_event(
                topic="inventory-events",
                event=event.__dict__,
            )

            consumer.commit(msg)

        except Exception as e:
            conn.rollback()
            print("ERROR:", e)
