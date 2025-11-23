# DMAC-Technology — Advertising space marketplace

This service lets hosts list advertising inventory (billboards, stadium banners, mall kiosks, airport signage, etc.) and lets advertisers search and book space. It is a lightweight Flask API intended as a starting point for a booking.com-style experience focused on ad placements.

## Getting started

### Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Run the API

```bash
flask --app app.main run
```

The app exposes the following endpoints:

- `GET /health` — quick service check.
- `POST /spaces` — create a new advertising space. Payload fields: `name`, `location`, `capacity`, `price_per_day`, `description`, `host_contact`, and optional `features` list. Numeric fields must be positive.
- `GET /spaces` — list spaces with optional `location` and `min_capacity` filters.
- `GET /spaces/<id>` — retrieve a single space.
- `POST /spaces/<id>/bookings` — create a booking against a space. Payload fields: `advertiser_name`, `campaign_name`, `start_date`, `end_date`, `budget`.
- `GET /bookings` — list bookings with optional `advertiser` filter.

### Run tests

```bash
pytest
```

## Next steps

- Persist data in a database instead of in-memory storage.
- Add authentication for hosts and advertisers.
- Extend search and availability logic (date windows, pricing rules, etc.).
