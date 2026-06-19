import sqlite3
import hashlib
import os

DB_FILE = "hotel.db"

def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def hash_password(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT DEFAULT 'staff',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS rooms (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        room_number TEXT UNIQUE NOT NULL,
        room_type TEXT NOT NULL,
        price_per_night REAL NOT NULL,
        capacity INTEGER DEFAULT 2,
        amenities TEXT,
        status TEXT DEFAULT 'Available',
        floor INTEGER DEFAULT 1
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS guests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT,
        email TEXT,
        address TEXT,
        id_proof TEXT,
        id_number TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        guest_id INTEGER NOT NULL,
        room_id INTEGER NOT NULL,
        check_in TEXT NOT NULL,
        check_out TEXT NOT NULL,
        adults INTEGER DEFAULT 1,
        children INTEGER DEFAULT 0,
        total_amount REAL DEFAULT 0,
        advance_paid REAL DEFAULT 0,
        status TEXT DEFAULT 'Confirmed',
        special_requests TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(guest_id) REFERENCES guests(id),
        FOREIGN KEY(room_id) REFERENCES rooms(id)
    )''')

    # Seed admin
    c.execute("INSERT OR IGNORE INTO users (username,password,role) VALUES (?,?,?)",
              ('admin', hash_password('admin123'), 'admin'))

    # Seed rooms
    rooms_data = [
        ('101', 'Standard',          2500.0,  2, 'AC, TV, WiFi',                    'Available', 1),
        ('102', 'Standard',          2500.0,  2, 'AC, TV, WiFi',                    'Available', 1),
        ('103', 'Standard',          2500.0,  2, 'AC, TV, WiFi',                    'Available', 1),
        ('201', 'Deluxe',            4500.0,  2, 'AC, TV, WiFi, Mini Bar',          'Available', 2),
        ('202', 'Deluxe',            4500.0,  3, 'AC, TV, WiFi, Mini Bar, Balcony', 'Available', 2),
        ('203', 'Deluxe',            4500.0,  2, 'AC, TV, WiFi, Mini Bar',          'Available', 2),
        ('301', 'Suite',             8000.0,  4, 'AC, TV, WiFi, Jacuzzi, Mini Bar', 'Available', 3),
        ('302', 'Suite',             8000.0,  4, 'AC, TV, WiFi, Jacuzzi, Balcony',  'Available', 3),
        ('401', 'Presidential Suite',15000.0, 6, 'AC, TV, WiFi, Pool, Butler, Bar', 'Available', 4),
    ]
    for r in rooms_data:
        c.execute("INSERT OR IGNORE INTO rooms (room_number,room_type,price_per_night,capacity,amenities,status,floor) VALUES (?,?,?,?,?,?,?)", r)

    # Seed guests
    guests_data = [
        ('Rajesh Kumar',  '9876543210', 'rajesh@gmail.com',  'Hyderabad', 'Aadhar', 'XXXX-1234'),
        ('Priya Sharma',  '9876543211', 'priya@gmail.com',   'Mumbai',    'Passport','P1234567'),
        ('Arjun Reddy',   '9876543212', 'arjun@gmail.com',   'Bangalore', 'Aadhar', 'XXXX-5678'),
    ]
    for g in guests_data:
        c.execute("INSERT OR IGNORE INTO guests (name,phone,email,address,id_proof,id_number) VALUES (?,?,?,?,?,?)", g)

    conn.commit()
    conn.close()
    print("Database initialized successfully.")

# ── Room CRUD ─────────────────────────────────────────────
def get_all_rooms():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM rooms ORDER BY room_number").fetchall()
    conn.close()
    return rows

def get_available_rooms():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM rooms WHERE status='Available' ORDER BY room_number").fetchall()
    conn.close()
    return rows

def add_room(room_number, room_type, price, capacity, amenities, floor):
    conn = get_connection()
    conn.execute("INSERT INTO rooms (room_number,room_type,price_per_night,capacity,amenities,floor) VALUES (?,?,?,?,?,?)",
                 (room_number, room_type, price, capacity, amenities, floor))
    conn.commit(); conn.close()

def update_room(id, room_number, room_type, price, capacity, amenities, status, floor):
    conn = get_connection()
    conn.execute("UPDATE rooms SET room_number=?,room_type=?,price_per_night=?,capacity=?,amenities=?,status=?,floor=? WHERE id=?",
                 (room_number, room_type, price, capacity, amenities, status, floor, id))
    conn.commit(); conn.close()

def delete_room(id):
    conn = get_connection()
    conn.execute("DELETE FROM rooms WHERE id=?", (id,))
    conn.commit(); conn.close()

def get_room_by_id(id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM rooms WHERE id=?", (id,)).fetchone()
    conn.close()
    return row

# ── Guest CRUD ────────────────────────────────────────────
def get_all_guests():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM guests ORDER BY name").fetchall()
    conn.close()
    return rows

def add_guest(name, phone, email, address, id_proof, id_number):
    conn = get_connection()
    conn.execute("INSERT INTO guests (name,phone,email,address,id_proof,id_number) VALUES (?,?,?,?,?,?)",
                 (name, phone, email, address, id_proof, id_number))
    conn.commit(); conn.close()

def update_guest(id, name, phone, email, address, id_proof, id_number):
    conn = get_connection()
    conn.execute("UPDATE guests SET name=?,phone=?,email=?,address=?,id_proof=?,id_number=? WHERE id=?",
                 (name, phone, email, address, id_proof, id_number, id))
    conn.commit(); conn.close()

def delete_guest(id):
    conn = get_connection()
    conn.execute("DELETE FROM guests WHERE id=?", (id,))
    conn.commit(); conn.close()

def get_guest_by_id(id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM guests WHERE id=?", (id,)).fetchone()
    conn.close()
    return row

# ── Booking CRUD ──────────────────────────────────────────
def get_all_bookings():
    conn = get_connection()
    rows = conn.execute('''
        SELECT b.*, g.name as guest_name, r.room_number, r.room_type
        FROM bookings b
        JOIN guests g ON b.guest_id=g.id
        JOIN rooms r ON b.room_id=r.id
        ORDER BY b.created_at DESC
    ''').fetchall()
    conn.close()
    return rows

def add_booking(guest_id, room_id, check_in, check_out, adults, children, total, advance, requests):
    conn = get_connection()
    conn.execute('''INSERT INTO bookings (guest_id,room_id,check_in,check_out,adults,children,
                    total_amount,advance_paid,special_requests,status)
                    VALUES (?,?,?,?,?,?,?,?,'Confirmed',?)''',
                 (guest_id, room_id, check_in, check_out, adults, children, total, advance, requests))
    conn.execute("UPDATE rooms SET status='Occupied' WHERE id=?", (room_id,))
    conn.commit(); conn.close()

def checkout_booking(booking_id, room_id):
    conn = get_connection()
    conn.execute("UPDATE bookings SET status='Checked Out' WHERE id=?", (booking_id,))
    conn.execute("UPDATE rooms SET status='Available' WHERE id=?", (room_id,))
    conn.commit(); conn.close()

def cancel_booking(booking_id, room_id):
    conn = get_connection()
    conn.execute("UPDATE bookings SET status='Cancelled' WHERE id=?", (booking_id,))
    conn.execute("UPDATE rooms SET status='Available' WHERE id=?", (room_id,))
    conn.commit(); conn.close()

def get_booking_by_id(id):
    conn = get_connection()
    row = conn.execute('''
        SELECT b.*, g.name as guest_name, g.phone, g.email, g.address,
               r.room_number, r.room_type, r.price_per_night
        FROM bookings b
        JOIN guests g ON b.guest_id=g.id
        JOIN rooms r ON b.room_id=r.id
        WHERE b.id=?
    ''', (id,)).fetchone()
    conn.close()
    return row

# ── Dashboard Stats ───────────────────────────────────────
def get_dashboard_stats():
    conn = get_connection()
    stats = {}
    stats['total_rooms']     = conn.execute("SELECT COUNT(*) FROM rooms").fetchone()[0]
    stats['available_rooms'] = conn.execute("SELECT COUNT(*) FROM rooms WHERE status='Available'").fetchone()[0]
    stats['occupied_rooms']  = conn.execute("SELECT COUNT(*) FROM rooms WHERE status='Occupied'").fetchone()[0]
    stats['total_guests']    = conn.execute("SELECT COUNT(*) FROM guests").fetchone()[0]
    stats['total_bookings']  = conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
    stats['revenue']         = conn.execute("SELECT COALESCE(SUM(total_amount),0) FROM bookings WHERE status='Checked Out'").fetchone()[0]
    stats['active_bookings'] = conn.execute("SELECT COUNT(*) FROM bookings WHERE status='Confirmed'").fetchone()[0]
    conn.close()
    return stats

# ── Auth ──────────────────────────────────────────────────
def authenticate(username, password):
    conn = get_connection()
    user = conn.execute("SELECT * FROM users WHERE username=? AND password=?",
                        (username, hash_password(password))).fetchone()
    conn.close()
    return user

def get_all_users():
    conn = get_connection()
    rows = conn.execute("SELECT id, username, role, created_at FROM users ORDER BY username").fetchall()
    conn.close()
    return rows

def add_user(username, password, role):
    conn = get_connection()
    conn.execute("INSERT INTO users (username,password,role) VALUES (?,?,?)",
                 (username, hash_password(password), role))
    conn.commit(); conn.close()

def delete_user(id):
    conn = get_connection()
    conn.execute("DELETE FROM users WHERE id=?", (id,))
    conn.commit(); conn.close()
