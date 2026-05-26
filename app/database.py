import sqlite3
from pathlib import Path

#Get project root folder
BASE_DIR = Path(__file__).resolve().parent.parent

#delivery.db function
DB_PATH = BASE_DIR / "delivery.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_all_locations():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, type
        FROM locations
        ORDER BY id
    """)

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]

def get_location(location_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, type
        FROM locations
        WHERE id = ?
    """, (location_id,))

    row = cursor.fetchone()
    conn.close()

    return dict(row) if row else None


def get_roads():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, from_id, to_id, distance_km, travel_time_min
        FROM roads
    """)

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]

def create_delivery(customer_id, truck_plate):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO deliveries (customer_id, truck_plate, status, departed_at, arrived_at)
        VALUES (?, ?, 'departed', datetime('now'), NULL)
    """, (customer_id, truck_plate))

    conn.commit()

    delivery_id = cursor.lastrowid

    cursor.execute("""
        SELECT id, customer_id, truck_plate, status, departed_at, arrived_at
        FROM deliveries
        WHERE id = ?
    """, (delivery_id,))

    row = cursor.fetchone()
    conn.close()

    return dict(row)

def get_delivery(delivery_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, customer_id, truck_plate, status, departed_at, arrived_at
        FROM deliveries
        WHERE id = ?
    """, (delivery_id,))

    row = cursor.fetchone()
    conn.close()

    return dict(row) if row else None

def mark_delivery_arrived(delivery_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE deliveries
        SET status = 'arrived',
            arrived_at = datetime('now')
        WHERE id = ?
    """, (delivery_id,))

    conn.commit()

    cursor.execute("""
        SELECT id, customer_id, truck_plate, status, departed_at, arrived_at
        FROM deliveries
        WHERE id = ?
    """, (delivery_id,))

    row = cursor.fetchone()
    conn.close()

    return dict(row)

def get_delivery_summary():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            l.id AS customer_id,
            l.name AS customer_name,
            COUNT(d.id) AS total_deliveries,
            MAX(d.departed_at) AS most_recent_delivery
        FROM locations l
        LEFT JOIN deliveries d 
            ON d.customer_id = l.id
        WHERE l.type = 'customer'
        GROUP BY l.id, l.name
        ORDER BY l.id
    """)

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]