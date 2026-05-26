"""
Hotel Reservation System - Database Layer
File I/O using JSON for persistence
"""

import json
import os
from datetime import date
from models import Room, RoomCategory, RoomStatus, Guest, Reservation, Payment


DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
ROOMS_FILE = os.path.join(DATA_DIR, "rooms.json")
RESERVATIONS_FILE = os.path.join(DATA_DIR, "reservations.json")
GUESTS_FILE = os.path.join(DATA_DIR, "guests.json")


class HotelDatabase:
    def __init__(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        self.rooms: dict[str, Room] = {}
        self.reservations: dict[str, Reservation] = {}
        self.guests: dict[str, Guest] = {}
        self._load_all()
        if not self.rooms:
            self._seed_rooms()

    # ── Internal helpers ──────────────────────────────────────────────

    def _load_all(self):
        self._load_rooms()
        self._load_guests()
        self._load_reservations()

    def _load_rooms(self):
        if os.path.exists(ROOMS_FILE):
            with open(ROOMS_FILE, "r") as f:
                data = json.load(f)
            for item in data:
                room = Room.from_dict(item)
                self.rooms[room.room_number] = room

    def _save_rooms(self):
        with open(ROOMS_FILE, "w") as f:
            json.dump([r.to_dict() for r in self.rooms.values()], f, indent=2)

    def _load_guests(self):
        if os.path.exists(GUESTS_FILE):
            with open(GUESTS_FILE, "r") as f:
                data = json.load(f)
            for item in data:
                guest = Guest.from_dict(item)
                self.guests[guest.guest_id] = guest

    def _save_guests(self):
        with open(GUESTS_FILE, "w") as f:
            json.dump([g.to_dict() for g in self.guests.values()], f, indent=2)

    def _load_reservations(self):
        if os.path.exists(RESERVATIONS_FILE):
            with open(RESERVATIONS_FILE, "r") as f:
                data = json.load(f)
            for item in data:
                res = Reservation.from_dict(item, self.rooms)
                self.reservations[res.reservation_id] = res

    def _save_reservations(self):
        with open(RESERVATIONS_FILE, "w") as f:
            json.dump([r.to_dict() for r in self.reservations.values()], f, indent=2)

    def _seed_rooms(self):
        """Create default rooms for the hotel"""
        rooms_config = [
            # Floor 1 - Standard
            ("101", RoomCategory.STANDARD, 1), ("102", RoomCategory.STANDARD, 1),
            ("103", RoomCategory.STANDARD, 1), ("104", RoomCategory.STANDARD, 1),
            ("105", RoomCategory.STANDARD, 1),
            # Floor 2 - Deluxe
            ("201", RoomCategory.DELUXE, 2), ("202", RoomCategory.DELUXE, 2),
            ("203", RoomCategory.DELUXE, 2), ("204", RoomCategory.DELUXE, 2),
            # Floor 3 - Suite
            ("301", RoomCategory.SUITE, 3), ("302", RoomCategory.SUITE, 3),
            ("303", RoomCategory.SUITE, 3),
        ]
        for number, category, floor in rooms_config:
            room = Room(number, category, floor)
            self.rooms[number] = room
        self._save_rooms()

    # ── Public API ────────────────────────────────────────────────────

    def get_all_rooms(self) -> list[Room]:
        return list(self.rooms.values())

    def get_available_rooms(self, check_in: date, check_out: date, category: RoomCategory = None) -> list[Room]:
        booked = set()
        for res in self.reservations.values():
            if res.status.value in ["Confirmed", "Checked In"]:
                ci = res.check_in
                co = res.check_out
                if not (check_out <= ci or check_in >= co):
                    booked.add(res.room.room_number)

        available = []
        for room in self.rooms.values():
            if room.room_number not in booked and room.status != RoomStatus.MAINTENANCE:
                if category is None or room.category == category:
                    available.append(room)
        return available

    def get_room(self, room_number: str) -> Room | None:
        return self.rooms.get(room_number)

    def add_guest(self, guest: Guest):
        self.guests[guest.guest_id] = guest
        self._save_guests()

    def get_guest_by_email(self, email: str) -> Guest | None:
        for g in self.guests.values():
            if g.email.lower() == email.lower():
                return g
        return None

    def add_reservation(self, reservation: Reservation):
        self.reservations[reservation.reservation_id] = reservation
        self._save_reservations()
        self._save_rooms()

    def update_reservation(self, reservation: Reservation):
        self.reservations[reservation.reservation_id] = reservation
        self._save_reservations()
        self._save_rooms()

    def get_reservation(self, reservation_id: str) -> Reservation | None:
        return self.reservations.get(reservation_id)

    def get_guest_reservations(self, guest_id: str) -> list[Reservation]:
        return [r for r in self.reservations.values() if r.guest.guest_id == guest_id]

    def get_all_reservations(self) -> list[Reservation]:
        return list(self.reservations.values())

    def save_all(self):
        self._save_rooms()
        self._save_guests()
        self._save_reservations()
