"""
Hotel Reservation System - Service Layer
Business logic for bookings, payments, and management
"""

from datetime import date
from models import Guest, Reservation, Payment, RoomCategory
from database import HotelDatabase


class HotelService:
    def __init__(self):
        self.db = HotelDatabase()

    def search_rooms(self, check_in: date, check_out: date, category_name: str = None):
        category = None
        if category_name:
            try:
                category = RoomCategory(category_name)
            except ValueError:
                return []
        return self.db.get_available_rooms(check_in, check_out, category)

    def get_or_create_guest(self, name: str, email: str, phone: str) -> Guest:
        guest = self.db.get_guest_by_email(email)
        if not guest:
            guest = Guest(name, email, phone)
            self.db.add_guest(guest)
        return guest

    def make_reservation(self, guest: Guest, room_number: str, check_in: date,
                         check_out: date, guests_count: int, payment_method: str):
        room = self.db.get_room(room_number)
        if not room:
            return None, "Room not found."

        available = self.db.get_available_rooms(check_in, check_out)
        if room not in available:
            return None, "Room is not available for the selected dates."

        if (check_out - check_in).days < 1:
            return None, "Check-out must be after check-in."

        reservation = Reservation(guest, room, check_in, check_out, guests_count)
        payment = Payment(reservation.total_amount, payment_method, reservation.reservation_id)
        success, ref = payment.process()

        if not success:
            return None, "Payment failed. Please try again."

        reservation.payment = payment
        self.db.add_reservation(reservation)
        return reservation, None

    def cancel_reservation(self, reservation_id: str):
        res = self.db.get_reservation(reservation_id)
        if not res:
            return False, "Reservation not found."
        if not res.cancel():
            return False, "Reservation cannot be cancelled in its current state."
        self.db.update_reservation(res)
        return True, "Reservation cancelled and refund initiated."

    def get_reservation(self, reservation_id: str):
        return self.db.get_reservation(reservation_id)

    def get_guest_reservations(self, email: str):
        guest = self.db.get_guest_by_email(email)
        if not guest:
            return []
        return self.db.get_guest_reservations(guest.guest_id)

    def get_all_reservations(self):
        return self.db.get_all_reservations()

    def get_all_rooms(self):
        return self.db.get_all_rooms()

    def check_in(self, reservation_id: str):
        res = self.db.get_reservation(reservation_id)
        if not res:
            return False, "Reservation not found."
        if not res.check_in_guest():
            return False, "Cannot check in - reservation must be Confirmed."
        self.db.update_reservation(res)
        return True, "Guest checked in successfully."

    def check_out(self, reservation_id: str):
        res = self.db.get_reservation(reservation_id)
        if not res:
            return False, "Reservation not found."
        if not res.check_out_guest():
            return False, "Cannot check out - guest must be Checked In."
        self.db.update_reservation(res)
        return True, "Guest checked out successfully."

    def get_summary(self):
        rooms = self.db.get_all_rooms()
        reservations = self.db.get_all_reservations()
        total_revenue = sum(
            r.total_amount for r in reservations
            if r.payment and r.payment.status.value == "Completed"
        )
        return {
            "total_rooms": len(rooms),
            "available_rooms": sum(1 for r in rooms if r.status.value == "Available"),
            "occupied_rooms": sum(1 for r in rooms if r.status.value == "Occupied"),
            "total_reservations": len(reservations),
            "confirmed": sum(1 for r in reservations if r.status.value == "Confirmed"),
            "cancelled": sum(1 for r in reservations if r.status.value == "Cancelled"),
            "total_revenue": total_revenue,
        }
