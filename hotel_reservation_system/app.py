"""
Hotel Reservation System - Flask Web Application
"""

from flask import Flask, render_template, request, jsonify, session
from datetime import date, datetime
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from services import HotelService

app = Flask(__name__)
app.secret_key = "hotel-secret-2024"
service = HotelService()


def room_to_json(room):
    return {
        "room_number": room.room_number,
        "category": room.category.value,
        "floor": room.floor,
        "status": room.status.value,
        "price_per_night": room.price_per_night,
        "features": room.features,
        "capacity": room.capacity,
    }


def reservation_to_json(res):
    return {
        "reservation_id": res.reservation_id,
        "guest_name": res.guest.name,
        "guest_email": res.guest.email,
        "guest_phone": res.guest.phone,
        "room_number": res.room.room_number if res.room else "N/A",
        "room_category": res.room.category.value if res.room else "N/A",
        "check_in": res.check_in.isoformat(),
        "check_out": res.check_out.isoformat(),
        "nights": res.nights,
        "guests_count": res.guests_count,
        "total_amount": res.total_amount,
        "status": res.status.value,
        "payment_method": res.payment.method if res.payment else "N/A",
        "payment_status": res.payment.status.value if res.payment else "N/A",
        "transaction_ref": res.payment.transaction_ref if res.payment else "N/A",
        "created_at": res.created_at,
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/rooms", methods=["GET"])
def get_rooms():
    rooms = service.get_all_rooms()
    return jsonify([room_to_json(r) for r in rooms])


@app.route("/api/search", methods=["POST"])
def search_rooms():
    data = request.json
    try:
        check_in = date.fromisoformat(data["check_in"])
        check_out = date.fromisoformat(data["check_out"])
    except Exception:
        return jsonify({"error": "Invalid dates"}), 400

    category = data.get("category") or None
    rooms = service.search_rooms(check_in, check_out, category)
    return jsonify([room_to_json(r) for r in rooms])


@app.route("/api/book", methods=["POST"])
def book_room():
    data = request.json
    try:
        check_in = date.fromisoformat(data["check_in"])
        check_out = date.fromisoformat(data["check_out"])
    except Exception:
        return jsonify({"error": "Invalid dates"}), 400

    guest = service.get_or_create_guest(
        data["name"], data["email"], data["phone"]
    )
    reservation, error = service.make_reservation(
        guest,
        data["room_number"],
        check_in,
        check_out,
        int(data.get("guests_count", 1)),
        data.get("payment_method", "Credit Card"),
    )
    if error:
        return jsonify({"error": error}), 400

    return jsonify({"success": True, "reservation": reservation_to_json(reservation)})


@app.route("/api/reservation/<reservation_id>", methods=["GET"])
def get_reservation(reservation_id):
    res = service.get_reservation(reservation_id)
    if not res:
        return jsonify({"error": "Not found"}), 404
    return jsonify(reservation_to_json(res))


@app.route("/api/reservations/guest", methods=["POST"])
def get_guest_reservations():
    data = request.json
    reservations = service.get_guest_reservations(data.get("email", ""))
    return jsonify([reservation_to_json(r) for r in reservations])


@app.route("/api/reservations/all", methods=["GET"])
def get_all_reservations():
    reservations = service.get_all_reservations()
    return jsonify([reservation_to_json(r) for r in reservations])


@app.route("/api/cancel/<reservation_id>", methods=["POST"])
def cancel_reservation(reservation_id):
    success, message = service.cancel_reservation(reservation_id)
    if not success:
        return jsonify({"error": message}), 400
    return jsonify({"success": True, "message": message})


@app.route("/api/checkin/<reservation_id>", methods=["POST"])
def check_in(reservation_id):
    success, message = service.check_in(reservation_id)
    if not success:
        return jsonify({"error": message}), 400
    return jsonify({"success": True, "message": message})


@app.route("/api/checkout/<reservation_id>", methods=["POST"])
def check_out(reservation_id):
    success, message = service.check_out(reservation_id)
    if not success:
        return jsonify({"error": message}), 400
    return jsonify({"success": True, "message": message})


@app.route("/api/summary", methods=["GET"])
def get_summary():
    return jsonify(service.get_summary())


if __name__ == "__main__":
    print("Starting Hotel Reservation System...")
    print("Open http://localhost:5000 in your browser")
    app.run(debug=True, port=5000)
