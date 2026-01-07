# apply_schema.py
import mysql.connector
from mysql.connector import errorcode

config = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': '2004',
    'raise_on_warnings': True,
    'autocommit': True
}

schema_file = r"database\schema.sql"  # adjust path if necessary

try:
    cnx = mysql.connector.connect(**config)
    cursor = cnx.cursor()
    with open(schema_file, 'r', encoding='utf8') as f:
        sql = f.read()

    # Split statements — simple split on ';' works for many schemas but not all.
    statements = [s.strip() for s in sql.split(';') if s.strip()]
    for stmt in statements:
        cursor.execute(stmt)
    print("Schema applied successfully.")
except mysql.connector.Error as err:
    print("Error:", err)
finally:
    if 'cursor' in locals():
        cursor.close()
    if 'cnx' in locals() and cnx.is_connected():
        cnx.close()