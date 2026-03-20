from psycopg2.extensions import connection

SCHEMA_SQL = """
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- =========================
-- SUPPLIER
-- =========================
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

-- =========================
-- CLIENT
-- =========================
CREATE TABLE client (
    id BIGSERIAL PRIMARY KEY,
    client_uuid UUID NOT NULL UNIQUE DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    email TEXT UNIQUE,
    address TEXT,
    state TEXT,
    region TEXT,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL
);

-- =========================
-- ITEM CATALOG
-- =========================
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

-- =========================
-- INVENTORY
-- =========================
CREATE TABLE inventory (
    item_id BIGINT PRIMARY KEY REFERENCES item(id),
    quantity_on_hand INTEGER NOT NULL DEFAULT 0,
    last_updated TIMESTAMP NOT NULL
);

-- =========================
-- PURCHASE ORDER
-- =========================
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

-- =========================
-- PURCHASE ORDER ITEMS
-- =========================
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
-- Example of an automatic updated_at trigger (NOT USED HERE)
--
-- CREATE OR REPLACE FUNCTION set_updated_at()
-- RETURNS TRIGGER AS $$
-- BEGIN
--     NEW.updated_at = NOW();
--     RETURN NEW;
-- END;
-- $$ LANGUAGE plpgsql;
--
-- CREATE TRIGGER trg_update_supplier
-- BEFORE UPDATE ON supplier
-- FOR EACH ROW
-- EXECUTE FUNCTION set_updated_at();
"""


def drop_tables(conn: connection) -> None:
    """Drop all tables created by the SCHEMA_SQL (reverse order due to foreign keys)."""
    drop_sql = """
        DROP TABLE IF EXISTS purchase_order_item;
        DROP TABLE IF EXISTS purchase_order;
        DROP TABLE IF EXISTS inventory;
        DROP TABLE IF EXISTS item;
        DROP TABLE IF EXISTS client;
        DROP TABLE IF EXISTS supplier;
    """
    with conn.cursor() as cur:
        cur.execute(drop_sql)
        conn.commit()
        print("All tables dropped successfully")

def create(conn: connection) -> None:
    with conn.cursor() as cur:
        cur.execute(SCHEMA_SQL)
        print("ohhh yeah, database schema created successfully")

if __name__ == "__main__":
    create()
