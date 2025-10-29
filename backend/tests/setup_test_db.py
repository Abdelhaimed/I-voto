import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import time

def setup_test_database():
    # Wait for the db service to be ready
    for _ in range(10):
        try:
            conn = psycopg2.connect(
                user="root",
                password="hama123*",
                host="test-db",
                port="5432",
                database="postgres"
            )
            break
        except Exception as e:
            print("Waiting for db to be ready...", str(e))
            time.sleep(2)
    else:
        print("Could not connect to db after several attempts.")
        return

    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()
    try:
        cur.execute("DROP DATABASE IF EXISTS ivoto_test")
        cur.execute("CREATE DATABASE ivoto_test")
        print("Test database 'ivoto_test' created successfully!")
    except Exception as e:
        print(f"Error creating test database: {str(e)}")
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    setup_test_database() 