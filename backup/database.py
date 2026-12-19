
import sqlite3
from pathlib import Path


# =============================================
# 1. DATABASE PATH
# =============================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_PATH = BASE_DIR / "data" / "deskpilot.db"


# =============================================
# 2. DATABASE CONNECTION
# =============================================

def get_connection():

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(DATABASE_PATH)

    return connection


# =============================================
# 3. CREATE DATABASE TABLE
# =============================================

def create_table():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            customer_name TEXT,

            ticket_text TEXT NOT NULL,

            ticket_type TEXT,

            ticket_priority TEXT,

            sentiment TEXT,

            sentiment_score REAL,

            suggested_reply TEXT,

            status TEXT DEFAULT 'Open',

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
    """)

    connection.commit()
    connection.close()


# =============================================
# 4. SAVE CUSTOMER TICKET
# =============================================

def save_ticket(
    customer_name,
    ticket_text,
    ticket_type,
    ticket_priority,
    sentiment,
    sentiment_score,
    suggested_reply
):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO tickets (
            customer_name,
            ticket_text,
            ticket_type,
            ticket_priority,
            sentiment,
            sentiment_score,
            suggested_reply
        )

        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        customer_name,
        ticket_text,
        ticket_type,
        ticket_priority,
        sentiment,
        sentiment_score,
        suggested_reply
    ))

    connection.commit()
    connection.close()


# =============================================
# 5. GET ALL CUSTOMER TICKETS
# =============================================

def get_all_tickets():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM tickets
        ORDER BY created_at DESC
    """)

    tickets = cursor.fetchall()

    connection.close()

    return tickets


# =============================================
# 6. UPDATE TICKET STATUS
# =============================================

def update_ticket_status(ticket_id, new_status):

    allowed_statuses = [
        "Open",
        "In Progress",
        "Resolved"
    ]

    if new_status not in allowed_statuses:
        raise ValueError("Invalid ticket status.")

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE tickets
        SET status = ?
        WHERE id = ?
    """, (new_status, ticket_id))

    connection.commit()

    updated_rows = cursor.rowcount

    connection.close()

    return updated_rows


# =============================================
# 7. SEARCH AND FILTER TICKETS
# =============================================

def search_tickets(search_text="", status="All"):

    connection = get_connection()

    cursor = connection.cursor()

    query = """
        SELECT * FROM tickets
        WHERE (
            customer_name LIKE ?
            OR ticket_text LIKE ?
        )
    """

    search_value = f"%{search_text}%"

    parameters = [
        search_value,
        search_value
    ]

    if status != "All":

        query += " AND status = ?"

        parameters.append(status)

    query += " ORDER BY created_at DESC"

    cursor.execute(query, parameters)

    tickets = cursor.fetchall()

    connection.close()

    return tickets


# =============================================
# UPDATE SUGGESTED CUSTOMER REPLY
# =============================================

def update_suggested_reply(ticket_id, new_reply):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE tickets
        SET suggested_reply = ?
        WHERE id = ?
    """, (new_reply, ticket_id))

    connection.commit()

    updated_rows = cursor.rowcount

    connection.close()

    return updated_rows