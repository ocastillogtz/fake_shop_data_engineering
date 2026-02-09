import random
import uuid


def sample_client(existing_clients, anonymous_prob):
    if random.random() < anonymous_prob:
        return None

    if existing_clients and random.random() < 0.7:
        return random.choice(existing_clients)

    return f"user_{uuid.uuid4().hex[:8]}@mail.com"