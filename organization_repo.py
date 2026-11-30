import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host": "localhost",
    "database": "fastapi",
    "user": "root",
    "password": "Himanshu@3888",
}


def get_connection():
    """Creates and returns a MySQL database connection."""
    return mysql.connector.connect(**DB_CONFIG)


def init_db():
    """Creates the organizations table if it does not already exist."""
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS organizations (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                address VARCHAR(255) NOT NULL,
                email VARCHAR(255) NOT NULL
            )
            """
        )
        connection.commit()
    except Error as e:
        print(f"Error initializing database: {e}")
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


def get_all_organizations():
    """Fetches all organizations from the database."""
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM organizations")
        return cursor.fetchall()
    except Error as e:
        print(f"Error fetching organizations: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


def get_organization_by_id(organization_id: int):
    """Fetches a single organization by its ID, or None if not found."""
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM organizations WHERE id = %s", (organization_id,))
        return cursor.fetchone()
    except Error as e:
        print(f"Error fetching organization {organization_id}: {e}")
        return None
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


def create_organization(name: str, address: str, email: str):
    """Inserts a new organization and returns the created record."""
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO organizations (name, address, email) VALUES (%s, %s, %s)",
            (name, address, email),
        )
        connection.commit()
        return {
            "id": cursor.lastrowid,
            "name": name,
            "address": address,
            "email": email,
        }
    except Error as e:
        print(f"Error creating organization: {e}")
        return None
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


def update_organization(organization_id: int, name: str, address: str, email: str):
    """Updates an existing organization by ID and returns the updated record, or None if not found."""
    if not get_organization_by_id(organization_id):
        return None
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "UPDATE organizations SET name = %s, address = %s, email = %s WHERE id = %s",
            (name, address, email, organization_id),
        )
        connection.commit()
        return {
            "id": organization_id,
            "name": name,
            "address": address,
            "email": email,
        }
    except Error as e:
        print(f"Error updating organization {organization_id}: {e}")
        return None
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


def delete_organization(organization_id: int) -> bool:
    """Deletes an organization by ID. Returns True if a row was deleted."""
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM organizations WHERE id = %s", (organization_id,))
        connection.commit()
        return cursor.rowcount > 0
    except Error as e:
        print(f"Error deleting organization {organization_id}: {e}")
        return False
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
