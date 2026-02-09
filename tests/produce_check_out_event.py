from kafka.producer import publish_event

publish_event(
    topic="checkout-requests",
    event={
        "event_type": "CheckoutRequested",
        "items": [
            {"item_id": 1, "quantity": 2, "unit_price": 120.00}
        ],
        "client_email": "test@example.com"
    }
)