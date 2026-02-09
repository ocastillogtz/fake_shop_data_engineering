from simulator.checkout_sim import run_simulation
import pandas as pd
from pathlib import Path
import logging


ABC_VELOCITY_WEIGHT = {
    "A": 0.7,
    "B": 0.2,
    "C": 0.1,
}
def items_df_to_simulator_payload(df):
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
print(df_clients)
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
print(df_items)
item_catalog = items_df_to_simulator_payload(df_items)
print(item_catalog)
#run_simulation(item_catalog, existing_clients)