# Grand Horizon - Hotel Reservation System

A complete hotel reservation system built with Python (OOP), Flask, and File I/O for data persistence.

---

## Features

- Search available rooms by date range and category
- Three room types: Standard, Deluxe, Suite (with pricing and amenities)
- Full booking flow with guest details and payment simulation
- Cancel reservations (with automatic refund simulation)
- Check-in / Check-out management
- View booking details with transaction reference
- Dashboard with room stats and revenue overview
- Data stored as JSON files (no external database needed)

---

## Project Structure

```
hotel_reservation_system/
├── models.py         # OOP classes: Room, Guest, Reservation, Payment
├── database.py       # File I/O layer — reads/writes JSON files
├── services.py       # Business logic
├── app.py            # Flask web server + API routes
├── requirements.txt  # Python dependencies
├── templates/
│   └── index.html    # Full frontend UI
└── data/             # Auto-created on first run
    ├── rooms.json
    ├── guests.json
    └── reservations.json
```

---

## Setup & Run

### 1. Install Python 3.10+

Make sure Python is installed:
```
python --version
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the application

```bash
python app.py
```

### 4. Open in browser

```
http://localhost:5000
```

---

## How to Use

### Search & Book
1. Go to **Search & Book**
2. Pick check-in and check-out dates
3. Optionally filter by room type
4. Click a room card to start booking
5. Fill in your name, email, phone, and payment method
6. Click **Confirm & Pay** — payment is simulated

### Manage Reservations
- Enter your email to see all your bookings
- Or enter your booking ID (e.g. `RES-ABC12345`) to find a specific one
- From there you can: View details, Cancel, Check In, or Check Out

### Dashboard (Admin)
- See real-time stats: available rooms, occupied rooms, total revenue
- View and manage all reservations

---

## Room Types & Pricing

| Category | Price/Night | Max Guests |
|----------|------------|------------|
| Standard | ₹2,500     | 2          |
| Deluxe   | ₹4,500     | 3          |
| Suite    | ₹8,000     | 4          |

---

## OOP Design

- **Room** — represents a hotel room with category, status, features, pricing
- **Guest** — stores guest info, auto-generates unique ID
- **Reservation** — links Guest + Room, handles check-in/out state machine
- **Payment** — simulates payment processing with 95% success rate
- **HotelDatabase** — File I/O layer using JSON for all persistence
- **HotelService** — business logic layer (search, book, cancel, etc.)
