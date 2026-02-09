import test_connection
import create_tables_of_fake_shop
import load_supplier_table
import generate_mock_item_csv
import load_items_table
import generate_mock_inventory
import load_inventory_table
import generate_and_load_mock_clients
import generate_and_load_purchase_order
import backup_tables_as_parquet
import logging
from db.get_connection import get_connection

def main():
    supplier_data_csv_file_path = "suppliers_mock_data.csv"
    item_data_csv_file_path = "items_mock_data.csv"
    inventory_data_csv_file_path = "inventory_mock_data.csv"

    try:
        with get_connection() as conn:
            test_connection.main(conn)
            create_tables_of_fake_shop.main(conn)
            load_supplier_table.main(conn, supplier_data_csv_file_path)
            generate_mock_item_csv.main(item_data_csv_file_path, 1000)
            load_items_table.main(conn, item_data_csv_file_path)
            generate_mock_inventory.main(item_data_csv_file_path, inventory_data_csv_file_path)
            load_inventory_table.main(conn, inventory_data_csv_file_path)
            clients_number = 2000
            generate_and_load_mock_clients.main(conn, clients_number, 0.15)
            generate_and_load_purchase_order.main(conn, 50000, clients_number)
            backup_tables_as_parquet.main(conn)


    except Exception as e:
        logging.exception("Something went wrong while initializing the db, received the following message: " + str(e))
        raise

if __name__ == "__main__":
    main()