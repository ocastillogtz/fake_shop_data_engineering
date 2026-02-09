from db.connection import get_connection
from kafka.consumer import create_consumer, poll_message
from db.order_repo import update_order_status


consumer = create_consumer(
    group_id="order-service",
    topics=["inventory-events"],
)


def run():
    conn = get_connection()

    while True:
        payload, msg = poll_message(consumer)

        try:
            with conn.cursor() as cur:
                if payload["event_type"] == "InventoryReserved":
                    update_order_status(
                        cur,
                        payload["order_id"],
                        "CONFIRMED",
                    )

                elif payload["event_type"] == "InventoryRejected":
                    update_order_status(
                        cur,
                        payload["order_id"],
                        "CANCELLED",
                        payload["reason"],
                    )

            conn.commit()
            consumer.commit(msg)

        except Exception as e:
            conn.rollback()
            print("ERROR:", e)
