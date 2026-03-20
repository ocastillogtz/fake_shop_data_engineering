# Data Warehouse Training

The purpose of this project is to learn about ETL processes. 

# Fake Shop project

We are going to create a Fake shop database, that includes a table for:
- Suppliers
- Clients
- Items
- Inventory
- Purchase Orders

## Cloud Postgresql database with Supabase
The company Supabase offers a Cloud service that provides you with the Postgresql DB and an API to use it. 
The free tier at 29 January 2026 offers a 500MB database size. For more info, please google Supabase. 

### Create a Project

### Connect directly to your Supabase DB
Remember tu use an environment file (.env) to save your credentials locally. You can add it to .gitignore if you are using git for your version control or you just don't share the .env file.

In your python code
``` python
from dotenv import load_dotenv

# Load variables from .env into environment
load_dotenv()

DB_CONFIG = {
    "host": os.getenv("SUPABASE_DB_HOST"),
    "database": os.getenv("SUPABASE_DB_NAME"),
    "user": os.getenv("SUPABASE_DB_USER"),
    "password": os.getenv("SUPABASE_DB_PASSWORD"),
    "port": int(os.getenv("SUPABASE_DB_PORT", 5432)),
}
```

In the .env file
``` 
SUPABASE_DB_HOST=db.<many-lower-case-letters>.supabase.co
SUPABASE_DB_NAME=postgres
SUPABASE_DB_USER=postgres
SUPABASE_DB_PASSWORD=<your password>
SUPABASE_DB_PORT=5432
```
In the Supabase interface you can get the <many-lower-case-letter> string by clicking in the button "Connect" that is on the top center of the webpage.

### Test the connection to the Supabase 
Test connection by attempting to get the time of the DB system *test_connection.py*

### Alternative, run a PostgreSQL DB with Docker
``` 
$ docker run --name some-postgres -e POSTGRES_PASSWORD=mysecretpassword -d -p 5432:5432 postgres
``` 
More info: https://hub.docker.com/_/postgres

You are going to need more data in the env to use your local Postgres DB
``` 
SUPABASE_DB_HOST=localhost
SUPABASE_DB_NAME=postgres
SUPABASE_DB_USER=postgres # this is the default name of the db admin
SUPABASE_DB_PASSWORD=<your db password>
SUPABASE_DB_PORT=5432
database_user=<your user to manipulate tables and stuff> 
# as the password for the user declared above, I'm going to use the same password as the DB admin.
``` 
[!IMPORTANT] 
Remember, this is for learning, not for production. Don't risk your data. This is not the correct way to manage the security of your databases.

### Create a Tables
- Suppliers
  ```SQL
  CREATE TABLE supplier (
      id BIGSERIAL PRIMARY KEY,
      supplier_uuid UUID NOT NULL UNIQUE DEFAULT uuid_generate_v4(),
      name TEXT NOT NULL,
      email TEXT,
      phone TEXT,
      description TEXT,
      created_at TIMESTAMP NOT NULL,
      updated_at TIMESTAMP NOT NULL
  );
  ```
- Clients
    ```SQL
  CREATE TABLE client (
        id BIGSERIAL PRIMARY KEY,
        client_uuid UUID NOT NULL UNIQUE DEFAULT uuid_generate_v4(),
        name TEXT NOT NULL,
        email TEXT UNIQUE,
        address TEXT,
        created_at TIMESTAMP NOT NULL,
        updated_at TIMESTAMP NOT NULL
    );
    ```
- Items
    ```SQL
    CREATE TABLE item (
        id BIGSERIAL PRIMARY KEY,
        item_uuid UUID NOT NULL UNIQUE DEFAULT uuid_generate_v4(),
        supplier_id BIGINT NOT NULL REFERENCES supplier(id),
        sku TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        description TEXT,
        unit_price NUMERIC(10,2) NOT NULL,
        abc_category CHAR(1) DEFAULT 'C' CHECK (abc_category IN ('A', 'B', 'C')),
        created_at TIMESTAMP NOT NULL,
        updated_at TIMESTAMP NOT NULL
    );
    ```
- Inventory
    ```SQL
  CREATE TABLE inventory (
      item_id BIGINT PRIMARY KEY REFERENCES item(id),
      quantity_on_hand INTEGER NOT NULL DEFAULT 0,
      last_updated TIMESTAMP NOT NULL
    );
    ```
- Purchase Orders
    ```SQL
  CREATE TABLE purchase_order (
      id BIGSERIAL PRIMARY KEY,
      purchase_order_uuid UUID NOT NULL UNIQUE DEFAULT uuid_generate_v4(),
      client_id BIGINT NOT NULL REFERENCES client(id),
      order_date TIMESTAMP NOT NULL,
      status TEXT NOT NULL,
      incident TEXT,
      total_amount NUMERIC(12,2) NOT NULL,
      created_at TIMESTAMP NOT NULL,
      updated_at TIMESTAMP NOT NULL
    );
    ```
- Purchase Order Items
    ```SQL
  CREATE TABLE purchase_order_item (
      id BIGSERIAL PRIMARY KEY,
      purchase_order_id BIGINT NOT NULL REFERENCES purchase_order(id),
      item_id BIGINT NOT NULL REFERENCES item(id),
      quantity INTEGER NOT NULL CHECK (quantity > 0),
      unit_price_at_purchase NUMERIC(10,2) NOT NULL,
      created_at TIMESTAMP NOT NULL,
      updated_at TIMESTAMP NOT NULL,
      UNIQUE (purchase_order_id, item_id)
    );
    ```

Maybe for a read shop the update date in the tables would be updated automatically, but in here we need to fake that the updates where done at different times, so it looks like a real shop.   
You can find the code here: *create_tables_of_fake_shop.py*

### Populate Table
- Suppliers
  - The Supplier data comes from *suppliers_mock_data.csv*
  - Load data to the DB *load_supplier_table.py*
- Clients
  - Creates and load the data to the DB (there's no use of creating a CSV) *generate_mock_clients_and_load.py*
- Items
  - Create a CSV of the item catalog: *generate_mock_item_csv.py*
  - Load the data to the DB *load_items_table.py*
- Inventory
  - Create a CSV of the inventory given that we have created an item catalog already *generate_mock_inventory.py*
  - Load the data to the DB *load_inventory_table.py*
- Purchase Orders
  - Creates and load the data to the DB *generate_purchase_order_and_load*

## Databricks
I think it is possible to connect the Supabase with Databricks, but so far, I think it is only for professional accounts and I'm testing a free account
### Export data from the DB(Postgresql by Supabase) and import it in DBricks
In order to do this we export the data of our tables in the Parquet format. *backup_tables_as_parquet.py*

## Event streaming system 
in this case we use Redpanda (Compatible with the Kafka API)
### Docker for local redpanda
Find more info here: https://docs.redpanda.com/current/get-started/quick-start/

You are going to download 3 files:
- docker-compose.yml
- rpk-profile.yaml
- bootstrap.yml
  - Here you are going to set the following parameters as False:
    - *auto_create_topics_enabled*, this is a very nice way to test redpanda without bringing your own data, this simulates a stream of mock events. Since we have our own data, we don't need this. 

then you do  ```docker compose up -d``` inside the folder where you have the docker-compose file. 

## Stream data, Events


#### Cart checked out
This is when the simulated user proceeds to buy a shopping cart

#### Client Identify
We check whether the client exists, otherwise we create one, either with data or anonymous. 

