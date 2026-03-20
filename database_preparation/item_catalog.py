import pandas as pd
from datetime import datetime, timedelta
import random
import csv
from psycopg2.extras import execute_batch
import logging
from psycopg2.extensions import connection

def vary_price(base_price: float, variation: float = 0.10) -> float:
    """
    Randomly varies a base price by ±variation (default ±10%).

    Args:
        base_price (float): Original price
        variation (float): Max percentage variation (0.10 = 10%)

    Returns:
        float: Varied price rounded to 2 decimals
    """
    multiplier = random.uniform(1 - variation, 1 + variation)
    return round(base_price * multiplier, 2)


def generate(item_mock_data_csv_output_file_name:str,item_number_in_catalog:int):
    suppliers = {
        1: "Aurora String Works",
        2: "Redwood Tone Company",
        3: "IronPulse Instruments",
        4: "Blue Note Forge",
        5: "Thunderstrike Drums",
        6: "StoneCymbal Co.",
        7: "EchoBrass Industries",
        8: "SilverWind Atelier",
        9: "NorthStar Strings",
        10: "GoldenFret Manufacturing",
        11: "BlackOak Percussion",
        12: "Skyline Cymbals",
        13: "DeepGroove Hardware",
        14: "PureTone Audio Tools",
        15: "Harmonia Workshop",
        16: "Atlas Brassworks",
        17: "LunaBow Strings",
        18: "VoltSound Creations",
        19: "CedarHill Luthiers",
        20: "MetroReed Collective",
    }

    item_templates = [
        ("Acoustic Guitar", "Steel-string acoustic guitar",2,"B",120.20),
        ("Custom Acoustic Guitar", "Pro Steel-string acoustic guitar",19,"C",1233.5),
        ("Classical Guitar", "Nylon-string classical guitar",2,"B",89.5),

        ("Electric Guitar", "Solid-body electric guitar",3,"A",699.0),
        ("Custom Electric Guitar", "Solid-body electric guitar",4,"C",1899.0),
        ("Bass Guitar", "4-string electric bass guitar",3,"B",649.0),
        ("Acoustic Guitar", "Steel-string acoustic guitar",2,"B",135.0),
        ("Classical Guitar", "Nylon-string classical guitar",10,"B",110.0),
        ("Electric Guitar", "Solid-body electric guitar",10,"A",749.0),
        ("Bass Guitar", "4-string electric bass guitar",10,"B",599.0),

        ("Drum Kit", "5-piece professional drum kit",5,"C",1299.0),
        ("Snare Drum", "14-inch snare drum",5,"B",249.0),

        ("Ride Cymbal", "20-inch ride cymbal",6,"B",299.0),
        ("Ride Cymbal", "20-inch ride cymbal",11,"C",449.0),
        ("Crash Cymbal", "18-inch crash cymbal",6,"B",219.0),
        ("Crash Cymbal", "18-inch crash cymbal",12,"C",399.0),
        ("China Cymbal", "18-inch crash cymbal",12,"C",379.0),
        ("Hi-Hat Cymbals", "14-inch hi-hat cymbals",6,"A",259.0),

        ("Bass Drum Pedal", "single bass drum pedal",13,"A",119.0),

        ("Microphone", "Dynamic microphone",14,"A",99.0),
        ("Microphone", "Condenser microphone",14,"B",199.0),

        ("Violin", "Full-size violin",1,"B",399.0),
        ("Viola", "Professional viola",1,"C",899.0),
        ("Cello", "Full-size cello",1,"C",1499.0),

        ("Violin", "Beginner Full-size violin",9,"A",199.0),
        ("Viola", "Beginner viola",9,"B",349.0),
        ("Cello", "Beginner Full-size cello",9,"B",799.0),

        ("Violin String Set", "Violin String Set",17,"A",19.99),
        ("Cello String Set", "Violin String Set",17,"A",29.99),

        ("Trumpet", "Bb brass trumpet",7,"B",499.0),
        ("Trumpet", "Pro Bb brass trumpet",16,"C",1299.0),
        ("Trombone", "Tenor trombone",7,"B",599.0),

        ("French Horn", "Double French horn",7,"B",999.0),
        ("French Horn", "Pro Double French horn",16,"C",2499.0),

        ("Flute", "Silver concert flute",8,"B",699.0),
        ("Clarinet", "Bb clarinet",8,"B",549.0),
        ("Saxophone", "Alto saxophone",7,"B",899.0),

        ("Guitar Pedal", "Analog effects pedal",18,"A",129.0),
        ("Drum Pedal", "Pro Single bass drum pedal",5,"B",179.0),
        ("Double Drum Pedal", "Pro double bass drum pedal",5,"C",349.0),

        ("Nylon String Set for Guitar", "Economic Nylon String Set for Guitar",2,"A",9.99),
        ("Steel String Set for Guitar", "Economic Steel String Set for Guitar 8s",2,"A",9.99),
        ("Steel String Set for Guitar", "Economic Steel String Set for Guitar 9s",2,"A",9.99),
        ("Steel String Set for Guitar", "Economic Steel String Set for Guitar 10s",2,"A",9.99),
        ("String Set for Bass", "Economic String Set for Bass",2,"A",14.99),

        ("Nylon String Set for Guitar", "Nylon String Set for Guitar",3,"A",10.49),
        ("Steel String Set for Guitar", "Steel String Set for Guitar 8s",3,"A",10.49),
        ("Steel String Set for Guitar", "Steel String Set for Guitar 9s",3,"A",10.49),
        ("Steel String Set for Guitar", "Steel String Set for Guitar 10s",3,"A",10.49),
        ("String Set for Bass", "String Set for Bass",3,"A",15.99),
    ]

    rows = []
    base_date = datetime(2019, 1, 1)

    for i in range(1, item_number_in_catalog + 1):

        item_name, description, supplier_id, velocity_category, mean_price = random.choice(item_templates)

        created_at = base_date + timedelta(days=random.randint(0, 1800))
        updated_at = created_at + timedelta(days=random.randint(0, 400))

        rows.append({
            "item_uuid": "",
            "supplier_id": supplier_id,
            "sku": f"SKU-{supplier_id:02d}-{i:04d}",
            "name": f"{suppliers[supplier_id]} {item_name}",
            "description": description,
            "unit_price": vary_price(mean_price,.10),
            "abc_category": velocity_category,
            "created_at": created_at.isoformat(sep=" "),
            "updated_at": updated_at.isoformat(sep=" ")
        })

    df = pd.DataFrame(rows)
    df.to_csv(item_mock_data_csv_output_file_name, index=False)


def load(conn: connection, item_data_input_csv_path: str):
    """
    Loads item data from a CSV file into the item table.
    Assumes supplier_id already exists in the supplier table.
    """

    insert_sql = """
        INSERT INTO item (
            supplier_id,
            sku,
            name,
            description,
            unit_price,
            abc_category,
            created_at,
            updated_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """

    with open(item_data_input_csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)


        rows = [
            (
                int(row["supplier_id"]),
                row["sku"],
                row["name"],
                row["description"],
                float(row["unit_price"]),
                row["abc_category"],
                row["created_at"],
                row["updated_at"],
            )
            for row in reader
        ]

    with conn.cursor() as cur:
        execute_batch(cur, insert_sql, rows, page_size=200)

    conn.commit()
    logging.info(f"Ohh yeah, Loaded {len(rows)} items")


if __name__ == "__main__":
    generate()
