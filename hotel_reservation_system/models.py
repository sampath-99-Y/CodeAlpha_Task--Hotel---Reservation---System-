"""
Hotel Reservation System - Core Models
OOP design with Room, Guest, Reservation, and Payment classes
"""

import uuid
from datetime import datetime, date
from enum import Enum


class RoomCategory(Enum):
    STANDARD = "Standard"
    DELUXE = "Deluxe"
    SUITE = "Suite"


class RoomStatus(Enum):
    AVAILABLE = "Available"
    OCCUPIED = "Occupied"
    MAINTENANCE = "Maintenance"


class PaymentStatus(Enum):
    PENDING = "Pending"
    COMPLETED = "Completed"
    REFUNDED = "Refunded"
    FAILED = "Failed"


class ReservationStatus(Enum):
    CONFIRMED = "Confirmed"
    CANCELLED = "Cancelled"
    CHECKED_IN = "Checked In"
    CHECKED_OUT = "Checked Out"


class Room:
    CATEGORY_PRICES = {
        RoomCategory.STANDARD: 2500,
        RoomCategory.DELUXE: 4500,
        RoomCategory.SUITE: 8000,
    }

    CATEGORY_FEATURES = {
        RoomCategory.STANDARD: ["Free Wi-Fi", "TV", "Air Conditioning", "Daily Housekeeping"],
        RoomCategory.DELUXE: ["Free Wi-Fi", "Smart TV", "Air Conditioning", "Mini Bar", "City View", "Daily Housekeeping"],
        RoomCategory.SUITE: ["Free Wi-Fi", "Smart TV", "Air Conditioning", "Mini Bar", "Jacuzzi", "Living Area", "Ocean View", "24/7 Butler Service"],
    }

    def __init__(self, room_number: str, category: RoomCategory, floor: int):
        self.room_number = room_number
        self.category = category
        self.floor = floor
        self.status = RoomStatus.AVAILABLE
        self.price_per_night = self.CATEGORY_PRICES[category]
        self.features = self.CATEGORY_FEATURES[category]
        self.capacity = 2 if category == RoomCategory.STANDARD else (3 if category == RoomCategory.DELUXE else 4)

    def to_dict(self):
        return {
            "room_number": self.room_number,
            "category": self.category.value,
            "floor": self.floor,
            "status": self.status.value,
            "price_per_night": self.price_per_night,
            "features": self.features,
            "capacity": self.capacity,
        }

    @classmethod
    def from_dict(cls, data: dict):
        category = RoomCategory(data["category"])
        room = cls(data["room_number"], category, data["floor"])
        room.status = RoomStatus(data["status"])
        return room

    def __repr__(self):
        return f"Room({self.room_number}, {self.category.value}, {self.status.value})"


class Guest:
    def __init__(self, name: str, email: str, phone: str, guest_id: str = None):
        self.guest_id = guest_id or str(uuid.uuid4())[:8].upper()
        self.name = name
        self.email = email
        self.phone = phone
        self.created_at = datetime.now().isoformat()

    def to_dict(self):
        return {
            "guest_id": self.guest_id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict):
        guest = cls(data["name"], data["email"], data["phone"], data["guest_id"])
        guest.created_at = data.get("created_at", datetime.now().isoformat())
        return guest

    def __repr__(self):
        return f"Guest({self.guest_id}, {self.name})"


class Payment:
    def __init__(self, amount: float, method: str, reservation_id: str):
        self.payment_id = "PAY-" + str(uuid.uuid4())[:8].upper()
        self.reservation_id = reservation_id
        self.amount = amount
        self.method = method
        self.status = PaymentStatus.PENDING
        self.timestamp = datetime.now().isoformat()
        self.transaction_ref = None

    def process(self):
        """Simulate payment processing"""
        import random
        success = random.random() > 0.05  # 95% success rate
        if success:
            self.status = PaymentStatus.COMPLETED
            self.transaction_ref = "TXN-" + str(uuid.uuid4())[:10].upper()
            return True, self.transaction_ref
        else:
            self.status = PaymentStatus.FAILED
            return False, None

    def refund(self):
        if self.status == PaymentStatus.COMPLETED:
            self.status = PaymentStatus.REFUNDED
            return True
        return False

    def to_dict(self):
        return {
            "payment_id": self.payment_id,
            "reservation_id": self.reservation_id,
            "amount": self.amount,
            "method": self.method,
            "status": self.status.value,
            "timestamp": self.timestamp,
            "transaction_ref": self.transaction_ref,
        }

    @classmethod
    def from_dict(cls, data: dict):
        p = cls(data["amount"], data["method"], data["reservation_id"])
        p.payment_id = data["payment_id"]
        p.status = PaymentStatus(data["status"])
        p.timestamp = data["timestamp"]
        p.transaction_ref = data.get("transaction_ref")
        return p


class Reservation:
    def __init__(self, guest: Guest, room: Room, check_in: date, check_out: date, guests_count: int = 1):
        self.reservation_id = "RES-" + str(uuid.uuid4())[:8].upper()
        self.guest = guest
        self.room = room
        self.check_in = check_in
        self.check_out = check_out
        self.guests_count = guests_count
        self.status = ReservationStatus.CONFIRMED
        self.payment = None
        self.created_at = datetime.now().isoformat()
        self.nights = (check_out - check_in).days
        self.total_amount = self.nights * room.price_per_night

    def cancel(self):
        if self.status in [ReservationStatus.CONFIRMED, ReservationStatus.CHECKED_IN]:
            self.status = ReservationStatus.CANCELLED
            if self.payment and self.payment.status == PaymentStatus.COMPLETED:
                self.payment.refund()
            return True
        return False

    def check_in_guest(self):
        if self.status == ReservationStatus.CONFIRMED:
            self.status = ReservationStatus.CHECKED_IN
            self.room.status = RoomStatus.OCCUPIED
            return True
        return False

    def check_out_guest(self):
        if self.status == ReservationStatus.CHECKED_IN:
            self.status = ReservationStatus.CHECKED_OUT
            self.room.status = RoomStatus.AVAILABLE
            return True
        return False

    def to_dict(self):
        return {
            "reservation_id": self.reservation_id,
            "guest": self.guest.to_dict(),
            "room_number": self.room.room_number,
            "check_in": self.check_in.isoformat(),
            "check_out": self.check_out.isoformat(),
            "guests_count": self.guests_count,
            "status": self.status.value,
            "payment": self.payment.to_dict() if self.payment else None,
            "created_at": self.created_at,
            "nights": self.nights,
            "total_amount": self.total_amount,
        }

    @classmethod
    def from_dict(cls, data: dict, rooms: dict):
        guest = Guest.from_dict(data["guest"])
        room = rooms.get(data["room_number"])
        check_in = date.fromisoformat(data["check_in"])
        check_out = date.fromisoformat(data["check_out"])
        res = cls.__new__(cls)
        res.reservation_id = data["reservation_id"]
        res.guest = guest
        res.room = room
        res.check_in = check_in
        res.check_out = check_out
        res.guests_count = data.get("guests_count", 1)
        res.status = ReservationStatus(data["status"])
        res.payment = Payment.from_dict(data["payment"]) if data.get("payment") else None
        res.created_at = data.get("created_at", datetime.now().isoformat())
        res.nights = data.get("nights", (check_out - check_in).days)
        res.total_amount = data.get("total_amount", res.nights * room.price_per_night if room else 0)
        return res

    def __repr__(self):
        return f"Reservation({self.reservation_id}, {self.guest.name}, Room {self.room.room_number})"
