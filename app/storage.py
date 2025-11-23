from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Space:
    name: str
    location: str
    capacity: int
    price_per_day: float
    description: str
    host_contact: str
    features: List[str] = field(default_factory=list)


@dataclass
class Booking:
    space_id: int
    advertiser_name: str
    campaign_name: str
    start_date: str
    end_date: str
    budget: float


class InMemoryStorage:
    def __init__(self) -> None:
        self.spaces: Dict[int, Space] = {}
        self.bookings: Dict[int, Booking] = {}
        self._next_space_id = 1
        self._next_booking_id = 1

    def add_space(self, payload: dict) -> dict:
        space = Space(**payload)
        space_id = self._next_space_id
        self.spaces[space_id] = space
        self._next_space_id += 1
        return self.serialize_space(space_id, space)

    def list_spaces(self, location: Optional[str] = None, min_capacity: Optional[int] = None) -> List[dict]:
        results = []
        for space_id, space in self.spaces.items():
            if location and location.lower() not in space.location.lower():
                continue
            if min_capacity is not None and space.capacity < min_capacity:
                continue
            results.append(self.serialize_space(space_id, space))
        return results

    def get_space(self, space_id: int) -> Optional[dict]:
        space = self.spaces.get(space_id)
        if not space:
            return None
        return self.serialize_space(space_id, space)

    def create_booking(self, space_id: int, payload: dict) -> Optional[dict]:
        if space_id not in self.spaces:
            return None
        booking = Booking(space_id=space_id, **payload)
        booking_id = self._next_booking_id
        self.bookings[booking_id] = booking
        self._next_booking_id += 1
        return self.serialize_booking(booking_id, booking)

    def list_bookings(self, advertiser: Optional[str] = None) -> List[dict]:
        results = []
        for booking_id, booking in self.bookings.items():
            if advertiser and advertiser.lower() not in booking.advertiser_name.lower():
                continue
            results.append(self.serialize_booking(booking_id, booking))
        return results

    @staticmethod
    def serialize_space(space_id: int, space: Space) -> dict:
        return {
            "id": space_id,
            "name": space.name,
            "location": space.location,
            "capacity": space.capacity,
            "price_per_day": space.price_per_day,
            "description": space.description,
            "host_contact": space.host_contact,
            "features": space.features,
        }

    @staticmethod
    def serialize_booking(booking_id: int, booking: Booking) -> dict:
        return {
            "id": booking_id,
            "space_id": booking.space_id,
            "advertiser_name": booking.advertiser_name,
            "campaign_name": booking.campaign_name,
            "start_date": booking.start_date,
            "end_date": booking.end_date,
            "budget": booking.budget,
        }
