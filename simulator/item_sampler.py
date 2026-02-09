import random


def sample_items(item_catalog, max_items):
    cart_size = random.randint(1, max_items)

    weights = [
        item_catalog[i]["velocity_weight"]
        for i in range(len(item_catalog))
    ]

    return random.choices(
        item_catalog,
        weights=weights,
        k=cart_size,
    )