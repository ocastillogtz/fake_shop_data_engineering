import psycopg2
import logging
import sys
import os
import dotenv



def initialize_db():
    """

    :return:
    """
    dotenv.load_dotenv()
    required_vars = [
        "SUPABASE_DB_HOST",
        "SUPABASE_DB_NAME",
        "SUPABASE_DB_USER",
        "SUPABASE_DB_PASSWORD",
    ]

    missing = [v for v in required_vars if not os.getenv(v)]
    if missing:
        logging.error(f"ohh noooo, Missing environment variables: {', '.join(missing)}")
        sys.exit(1)


    elements = {"database":os.getenv("SUPABASE_DB_NAME"),
              "host":os.getenv("SUPABASE_DB_HOST"),
                "password":os.getenv("SUPABASE_DB_PASSWORD"),
              "port":int(os.getenv("SUPABASE_DB_PORT")),
                "user":os.getenv("SUPABASE_DB_USER")
              }
    database_user = {
        "user": os.getenv("DATABASE_USER"),
        "password": os.getenv("SUPABASE_DB_PASSWORD"),
    }
    config = {"postgresql":elements,
              "database_user":database_user}

    connection = connect_to_db_no_user(config["postgresql"])
    if not check_if_database_exists(connection, config["postgresql"]["database"]):
        create_database(connection, config["postgresql"]["database"])
    create_user_to_manipulate_table(connection, config)
    connection.close()

def connect_to_db_no_user(config_postgres):
    """
    Connect to the PostgreSQL database server, but you do it with the initial credentials
    not as a user.

    :param config_postgres: this is the config object on the [postgresql] section (using the package configparser) that read our configuration
    file called: mtg_at_p.ini
    :return: connection object (using the package psycopg2) this allows us to interact with the database
    """

    try:
        with psycopg2.connect(user=config_postgres["user"],
                              password=config_postgres["password"],
                              host=config_postgres["host"],
                              port=config_postgres["port"]) as conn:
            logging.info('Connected to the PostgreSQL server.')
            conn.autocommit = True
            return conn
    except (psycopg2.DatabaseError, Exception) as error_message:
        logging.error(error_message)
        return error_message




def check_if_database_exists(conn, database_name):
    """
    Checks if database exists given a database name

    :param conn:
    :param database_name:
    :return: True if exists, False if not
    """
    # Create a cursor object
    cur = conn.cursor()
    # Check if the database already exists
    cur.execute("SELECT 1 FROM pg_database WHERE datname='{database_name}';".format(database_name=database_name))
    try:
        if cur.fetchone():
            logging.info(f"Database '{database_name}' already exists.")
            return True
        else:
            logging.info(f"Database '{database_name}' doesn't exist.")
            return False
    except Exception as e:
        logging.info(
            f"Somethign went wrong creating the database '{database_name}' received the following message: " + str(e))
        return False


def create_database(conn, database_name):
    """
    Creates a database given a database name
    :param conn:
    :param database_name:
    :return:
    """
    # Create a cursor object
    cur = conn.cursor()
    # Create the table
    cur.execute("""CREATE DATABASE {database_name};""".format(database_name=database_name))
    logging.info(f"The database {database_name} has been created")
    # Close the cursor and the connection
    cur.close()
    return True



def create_user_to_manipulate_table(conn, config):
    """
    This creates the user that is going to manipulate the table in our application
    :param conn:
    :param config:
    :return:
    """
    cur = conn.cursor()
    try:
        cur.execute(
            """
            CREATE ROLE {username} WITH
            LOGIN
            NOSUPERUSER
            NOCREATEDB
            NOCREATEROLE
            INHERIT
            NOREPLICATION
            NOBYPASSRLS
            CONNECTION LIMIT -1
            PASSWORD '{password}';""".format(username=config["database_user"]["user"],
                                             password=config["database_user"]["password"])
        )
        cur.execute(
            """GRANT ALL ON schema public TO {username};""".format(username=config["database_user"]["user"]))
        cur.execute("""ALTER DATABASE {database_name} OWNER TO {username};""".format(
            database_name=config["postgresql"]["database"], username=config["database_user"]["user"]))
        cur.close()
        return True

    except Exception as e:
        logging.warning(
            "Beware, something went bad while creating a user,we received the following message: \n" + str(e))
        cur.close()
        return False


if __name__ == "__main__":
    initialize_db()