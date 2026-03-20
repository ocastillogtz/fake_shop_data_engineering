from simulator.checkout_sim import run_simulation
import pandas as pd
from pathlib import Path
import logging
import json
from confluent_kafka import Producer

ABC_VELOCITY_WEIGHT = {
    "A": 0.7,
    "B": 0.2,
    "C": 0.1,
}
def items_df_to_simulator_payload(df):
    """
    We create a subset of the item catalog, we substitute the letter based item velocity for a float that represents
    the likelihood of that item to be sold. Those parameters are defined in the variable: ABC_VELOCITY_WEIGHT
    :param df:
    :return: List of dictionaries with the following structure: {item_id, unit_price, item_sold_probability}
    """
    required_cols = {"id", "unit_price", "abc_category"}

    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    return [
        {
            "item_id": int(row["id"]),
            "unit_price": float(row["unit_price"]),
            "velocity_weight": ABC_VELOCITY_WEIGHT.get(
                row["abc_category"], 0.1
            ),
        }
        for _, row in df.iterrows()
    ]

def clients_df_to_clients_list(df):
    required_cols = {"email"}

    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    return [ row["email"] for _, row in df.iterrows() ]



# We retrieve the parquet file for the clients that we created in the db preparation step
client_parquet_path = (
    Path(__file__)
    .resolve()
    .parent          # current folder
    .parent          # go up one level
    / "database_preparation"
    / "client.parquet"
)
logging.debug("retrieving the following file: " + str(client_parquet_path))
df_clients = pd.read_parquet(client_parquet_path)

# We retrieve the parquet file for the items(the item catalog) that we created in the db preparation step
item_parquet_path = (
    Path(__file__)
    .resolve()
    .parent          # current folder
    .parent          # go up one level
    / "database_preparation"
    / "item.parquet"
)
logging.debug("retrieving the following file: " + str(item_parquet_path))
df_items = pd.read_parquet(item_parquet_path)

item_catalog = items_df_to_simulator_payload(df_items)
existing_clients = clients_df_to_clients_list(df_clients)
run_simulation(item_catalog, existing_clients)