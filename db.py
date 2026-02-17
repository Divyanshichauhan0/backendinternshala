import mysql.connector
import os

def get_db_connection():
    host = os.getenv("DB_HOST", os.getenv("db_host", "localhost"))
    user = os.getenv("DB_USER", os.getenv("db_user"))
    password = os.getenv("DB_PASSWORD", os.getenv("db_password"))
    database = os.getenv("DB_NAME", os.getenv("db_name"))
    port = int(os.getenv("DB_PORT", os.getenv("db_port", "3306")))

    missing = []
    if not user:
        missing.append("DB_USER")
    if password is None or password == "":
        missing.append("DB_PASSWORD")
    if not database:
        missing.append("DB_NAME")
    if missing:
        raise RuntimeError(
            "Database config missing. Create .env in project root and set: "
            + ", ".join(missing)
        )

    connection = mysql.connector.connect(
        host=host,
        user=user,
        password=password,
        database=database,
        port=port,
    )
    return connection
