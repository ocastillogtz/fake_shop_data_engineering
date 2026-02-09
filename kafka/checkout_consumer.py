from db.get_connection import get_connection
from kafka.consumer import create_consumer, poll_message
from kafka.producer import publish_event
from events.cart_checked_out import handle_cart_checked_out


consumer = create_consumer(
    group_id="checkout-service",
    topics=["checkout-requests"],
)


def run():
    conn = get_connection()

    while True:
        result = poll_message(consumer)
        if not result:
            continue

        payload, msg = result

        try:
            with conn.cursor() as cur:
                event = handle_cart_checked_out(
                    cur=cur,
                    items=payload["items"],
                    client_email=payload.get("client_email"),
                )

            conn.commit()

            publish_event(
                topic="cart-events",
                event=event.__dict__,
            )

            consumer.commit(msg)

        except Exception as e:
            conn.rollback()
            print("ERROR:", e)
