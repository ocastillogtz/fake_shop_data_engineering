import logging
import tables_fake_shop
import suppliers
import item_catalog
import inventory
import mock_clients
import purchase_orders
import backup_tables_as_parquet
from db.connection import get_connection,confirmation_test


def main():
    supplier_data_csv_file_path = "suppliers_mock_data.csv"
    item_data_csv_file_path = "items_mock_data.csv"
    inventory_data_csv_file_path = "inventory_mock_data.csv"
    clients_number = 2000
    anonymous_client_probability = 0.15
    purchase_orders_number = 50000
    item_catalog_size = 1000
    # Starting day for the purchase orders
    start_date = "2020-03-01"
    try:
        with get_connection() as conn:
            confirmation_test(conn)
            tables_fake_shop.drop_tables(conn)
            tables_fake_shop.create(conn)
            suppliers.load(conn, supplier_data_csv_file_path)
            item_catalog.generate(item_data_csv_file_path, item_catalog_size)
            item_catalog.load(conn, item_data_csv_file_path)
            inventory.generate(item_data_csv_file_path, inventory_data_csv_file_path)
            inventory.load(conn, inventory_data_csv_file_path)
            clients = mock_clients.generate_many(clients_number,anonymous_client_probability)
            mock_clients.load(conn,clients)
            orders = purchase_orders.generate(purchase_orders_number, clients_number,start_date)
            purchase_orders.load(conn,orders)
            backup_tables_as_parquet.main(conn)
    except Exception as e:
        logging.warning("Proceeding without DB connection, using only local files\nRecevied the following error message:\n" + str(e))
        item_catalog.generate(item_data_csv_file_path, item_catalog_size)
        inventory.generate(item_data_csv_file_path, inventory_data_csv_file_path)
        clients = mock_clients.generate_many(clients_number, anonymous_client_probability)
        orders = purchase_orders.generate(purchase_orders_number, clients_number,start_date)

if __name__ == "__main__":
    main()