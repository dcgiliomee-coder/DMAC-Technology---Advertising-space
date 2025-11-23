from __future__ import annotations

from flask import Flask, jsonify, request

from .storage import InMemoryStorage


def create_app() -> Flask:
    app = Flask(__name__)
    storage = InMemoryStorage()

    @app.get("/health")
    def health() -> tuple[dict, int]:
        return {"status": "ok"}, 200

    @app.post("/spaces")
    def create_space() -> tuple[dict, int]:
        payload = request.get_json(silent=True) or {}
        required_fields = {"name", "location", "capacity", "price_per_day", "description", "host_contact"}
        missing_fields = required_fields - payload.keys()
        if missing_fields:
            return jsonify({"error": f"Missing fields: {', '.join(sorted(missing_fields))}"}), 400

        if not isinstance(payload.get("features", []), list):
            return jsonify({"error": "Features must be a list."}), 400

        try:
            payload["capacity"] = int(payload["capacity"])
            payload["price_per_day"] = float(payload["price_per_day"])
        except (TypeError, ValueError):
            return jsonify({"error": "Capacity must be an integer and price_per_day a number."}), 400

        if payload["capacity"] <= 0 or payload["price_per_day"] <= 0:
            return jsonify({"error": "Capacity and price_per_day must be positive values."}), 400

        created = storage.add_space(payload)
        return jsonify(created), 201

    @app.get("/spaces")
    def list_spaces() -> tuple[dict, int]:
        location = request.args.get("location")
        min_capacity = request.args.get("min_capacity")
        try:
            parsed_capacity = int(min_capacity) if min_capacity is not None else None
        except ValueError:
            return jsonify({"error": "min_capacity must be an integer"}), 400

        if parsed_capacity is not None and parsed_capacity <= 0:
            return jsonify({"error": "min_capacity must be greater than zero"}), 400

        spaces = storage.list_spaces(location=location, min_capacity=parsed_capacity)
        return jsonify({"spaces": spaces}), 200

    @app.get("/spaces/<int:space_id>")
    def get_space(space_id: int) -> tuple[dict, int]:
        space = storage.get_space(space_id)
        if not space:
            return jsonify({"error": "Space not found"}), 404
        return jsonify(space), 200

    @app.post("/spaces/<int:space_id>/bookings")
    def book_space(space_id: int) -> tuple[dict, int]:
        payload = request.get_json(silent=True) or {}
        required_fields = {
            "advertiser_name",
            "campaign_name",
            "start_date",
            "end_date",
            "budget",
        }
        missing_fields = required_fields - payload.keys()
        if missing_fields:
            return jsonify({"error": f"Missing fields: {', '.join(sorted(missing_fields))}"}), 400

        try:
            payload["budget"] = float(payload["budget"])
        except (TypeError, ValueError):
            return jsonify({"error": "Budget must be a number."}), 400

        if payload["budget"] <= 0:
            return jsonify({"error": "Budget must be positive."}), 400

        booking = storage.create_booking(space_id, payload)
        if not booking:
            return jsonify({"error": "Space not found"}), 404
        return jsonify(booking), 201

    @app.get("/bookings")
    def list_bookings() -> tuple[dict, int]:
        advertiser = request.args.get("advertiser")
        bookings = storage.list_bookings(advertiser=advertiser)
        return jsonify({"bookings": bookings}), 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
