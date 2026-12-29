from typing import TypedDict


class TravelState(TypedDict, total=False):

    user_query: str

    source: str

    destination: str

    source_airports: list[dict]

    destination_airports: list[dict]

    source_comparison: list[dict]

    destination_comparison: list[dict]

    selected_source_iata: list[str]

    selected_destination_iata: list[str]

    flight_results: dict

    error: str | None