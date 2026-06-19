# Grand Palace Hotel Management System — Tkinter Desktop App

A complete, professional Hotel Management System built with Python Tkinter + SQLite.

## Features

| Module         | Features                                                      |
|----------------|---------------------------------------------------------------|
| Login          | Secure login with SHA-256 password hashing                   |
| Dashboard      | Live stats (rooms, guests, revenue) + recent bookings table  |
| Room Mgmt      | Add / Edit / Delete rooms, filter by status, type, floor     |
| Guest Registry | Register guests with ID proof, search & filter               |
| Bookings       | New booking, auto price calc, check-out, cancel, invoice PDF |
| Reports        | Revenue by type, monthly stats, top guests, occupancy rate   |
| Staff          | Add / Remove system users with roles                         |

## Project Structure

```
hotel_tkinter/
├── main.py           ← Entry point (run this)
├── database.py       ← SQLite DB setup + all CRUD functions
├── dashboard.py      ← Main window with sidebar navigation
├── rooms_module.py   ← Room management tab
├── guests_module.py  ← Guest management tab
├── bookings_module.py← Booking management tab + invoice popup
├── reports_module.py ← Analytics & reports tab
├── staff_module.py   ← Staff user management tab
├── hotel.db          ← Auto-created on first run
└── README.md
```

## How to Run

### Requirements
- Python 3.8 or newer (tkinter is included by default)
- No extra pip packages needed!

### Step 1 — Navigate to project folder
```
cd hotel_tkinter
```

### Step 2 — Run the application
```
python main.py
```

On Linux if tkinter is missing:
```
sudo apt-get install python3-tk
```

## Default Login

| Username | Password  | Role  |
|----------|-----------|-------|
| admin    | admin123  | admin |

## Sample Data Included
- 9 rooms (Standard, Deluxe, Suite, Presidential Suite)
- 3 sample guests
- All pre-loaded automatically on first run

## Notes
- Database `hotel.db` is created automatically.
- To reset all data, delete `hotel.db` and rerun.
- The app window maximizes automatically on startup.
