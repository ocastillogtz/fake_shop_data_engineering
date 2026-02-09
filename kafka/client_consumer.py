from db.connection import get_connection
from kafka.consumer import create_consumer, poll_message
from kafka.producer import publish_event
from events.client_identified import handle_client_identified


consumer = create_consumer(
    group_id="client-service",
    topics=["cart-events"],
)


def run():
    conn = get_connection()

    while True:
        payload, msg = poll_message(consumer)

        try:
            with conn.cursor() as cur:
                event = handle_client_identified(
                    cur=cur,
                    order_id=payload["order_id"],
                    email=payload.get("client_email"),
                    name=None,
                    address=None,
                )

            conn.commit()

            publish_event(
                topic="client-events",
                event=event.__dict__,
            )

            consumer.commit(msg)

        except Exception as e:
            conn.rollback()
            print("ERROR:", e)
