import os
from datetime import date
from typing import Any

import httpx

AUTOCOMPLETE_URL = "https://autocomplete.travelpayouts.com/places2"
PRICES_FOR_DATES_URL = "https://api.travelpayouts.com/aviasales/v3/prices_for_dates"
IATA_AIRPORTS_URL = "https://api.travelpayouts.com/data/en/airports.json"
REQUEST_TIMEOUT = 5.0
OFFICIAL_AIRPORT_CODES: set[str] | None = None


class TravelPayoutsError(Exception):
    pass


class TravelPayoutsNotConfigured(Exception):
    pass


class UnknownAirportError(Exception):
    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def _get_json(response: httpx.Response) -> Any:
    try:
        response.raise_for_status()
        return response.json()
    except (httpx.HTTPError, ValueError) as error:
        raise TravelPayoutsError("Travelpayouts returned an invalid response") from error


def _airport_exists(client: httpx.Client, code: str) -> bool:
    response = client.get(
        AUTOCOMPLETE_URL,
        params={"term": code, "locale": "en", "types[]": "airport"},
    )
    airports = _get_json(response)
    if not isinstance(airports, list):
        raise TravelPayoutsError("Travelpayouts returned an invalid airport list")

    autocomplete_match = any(
        isinstance(airport, dict)
        and airport.get("type") == "airport"
        and str(airport.get("code", "")).upper() == code
        for airport in airports
    )
    if autocomplete_match:
        return True

    global OFFICIAL_AIRPORT_CODES
    if OFFICIAL_AIRPORT_CODES is None:
        response = client.get(IATA_AIRPORTS_URL)
        airport_data = _get_json(response)
        if not isinstance(airport_data, list):
            raise TravelPayoutsError("Travelpayouts returned an invalid IATA airport database")

        OFFICIAL_AIRPORT_CODES = {
            str(airport["code"]).upper()
            for airport in airport_data
            if isinstance(airport, dict) and isinstance(airport.get("code"), str)
        }

    return code in OFFICIAL_AIRPORT_CODES


def _flight_exists(
    client: httpx.Client,
    token: str,
    origin: str,
    destination: str,
    departure_date: date,
    currency: str,
) -> bool:
    response = client.get(
        PRICES_FOR_DATES_URL,
        params={
            "origin": origin,
            "destination": destination,
            "departure_at": departure_date.isoformat(),
            "currency": currency.lower(),
            "one_way": "true",
            "limit": 30,
            "market": os.getenv("TRAVELPAYOUTS_MARKET", "br"),
        },
        headers={"X-Access-Token": token},
    )
    payload = _get_json(response)
    if not isinstance(payload, dict) or payload.get("success") is not True:
        raise TravelPayoutsError("Travelpayouts could not search this route")

    offers = payload.get("data")
    if not isinstance(offers, list):
        raise TravelPayoutsError("Travelpayouts returned an invalid flight list")

    target_date = departure_date.isoformat()
    return any(
        isinstance(offer, dict)
        and str(offer.get("departure_at", ""))[:10] == target_date
        for offer in offers
    )


def validate_trip(
    origin: str,
    destination: str,
    departure_date: date,
    currency: str,
) -> bool:
    token = os.getenv("TRAVELPAYOUTS_TOKEN", "").strip()
    if not token:
        raise TravelPayoutsNotConfigured("TRAVELPAYOUTS_TOKEN is not configured")

    try:
        with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
            for code in (origin, destination):
                if not _airport_exists(client, code):
                    raise UnknownAirportError(code)

            return _flight_exists(
                client, token, origin, destination, departure_date, currency
            )
    except UnknownAirportError:
        raise
    except httpx.RequestError as error:
        raise TravelPayoutsError("Travelpayouts could not be reached") from error