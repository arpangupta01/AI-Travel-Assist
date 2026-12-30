from langgraph.types import interrupt

from dependencies import Dependencies

from models.airport import Airport

from interfaces.event_observer import Event

from graph.state import TravelState

from decorators.execution_logger import (
    execution_logger
)


class AirportNodes:

    def __init__(
        self,
        dependencies: Dependencies
    ):

        self._deps = dependencies


    @execution_logger
    async def resolve_airports(
        self,
        state: TravelState
    ):

        try:

            route = await self._deps.resolver.resolve(

                source=state["source"],

                destination=state["destination"]
            )

        except ValueError as exc:

            return {
                "error": str(exc)
            }
        data={

            "source": route.source,

            "destination": route.destination,

            "source_airports": [

                airport.model_dump()

                for airport in route.source_airports
            ],

            "destination_airports": [

                airport.model_dump()

                for airport in route.destination_airports
            ],

            "error": None
        }
        print(data)
        return  data


    def route_after_resolution(
        self,
        state: TravelState
    ):

        if state.get("error"):

            return "end"

        return "source_research"


    async def _research_and_compare(

        self,

        state: TravelState,

        role: str
    ):

        airports = [

            Airport.model_validate(item)

            for item in state[f"{role}_airports"]
        ]

        if len(airports) <= 1:

            return {
                f"{role}_comparison": []
            }

        research = await (
            self._deps.research.research_multiple(

                airports=airports,

                role=role
            )
        )

        try:

            comparison = await (
                self._deps.comparison.compare(

                    research=research,

                    user_query=state["user_query"],

                    role=role
                )
            )

            return {

                f"{role}_comparison": [

                    item.model_dump()

                    for item in comparison
                ]
            }

        except Exception:

            # Metadata-only fallback if comparison fails.

            return {

                f"{role}_comparison": [

                    {

                        "iata_code": airport.iata_code,

                        "airport_name": airport.name,

                        "area": airport.area,

                        "research_incomplete": True,

                        "summary":
                            "Detailed comparison unavailable"
                    }

                    for airport in airports
                ]
            }


    @execution_logger
    async def source_research(
        self,
        state: TravelState
    ):

        return await self._research_and_compare(
            state,
            "source"
        )


    @execution_logger
    async def destination_research(
        self,
        state: TravelState
    ):

        return await self._research_and_compare(
            state,
            "destination"
        )


    def _select_airport(

        self,

        state: TravelState,

        role: str
    ):

        airports = state[f"{role}_airports"]

        available_codes = [

            airport["iata_code"]

            for airport in airports
        ]

        if len(available_codes) == 1:

            return {

                f"selected_{role}_iata":
                    available_codes
            }

        payload = {

            "type": "airport_selection",

            "role": role,

            "message":
                f"Select your preferred {role} airport",

            "airports": state[f"{role}_comparison"],

            "available_codes": available_codes,

            "allow_all": True
        }

        while True:

            selection = interrupt(payload)

            if isinstance(selection, str):

                selection = selection.strip().upper()

                if selection == "ALL":

                    selected_codes = available_codes

                    break

                if selection in available_codes:

                    selected_codes = [selection]

                    break

            payload = {

                **payload,

                "message":
                    "Invalid selection. Please select again."
            }

        return {

            f"selected_{role}_iata":
                selected_codes
        }


    def source_selection(
        self,
        state: TravelState
    ):

        return self._select_airport(
            state,
            "source"
        )


    def destination_selection(
        self,
        state: TravelState
    ):

        return self._select_airport(
            state,
            "destination"
        )


    async def publish_selection(
        self,
        state: TravelState
    ):

        await self._deps.events.publish(

            Event(

                name="airport_selected",

                payload={

                    "source": state[
                        "selected_source_iata"
                    ],

                    "destination": state[
                        "selected_destination_iata"
                    ]
                }
            )
        )

        return {}


    @execution_logger
    async def search_flights(
        self,
        state: TravelState
    ):

        result = await self._deps.flights.search(

            source_codes=state[
                "selected_source_iata"
            ],

            destination_codes=state[
                "selected_destination_iata"
            ]
        )

        return {
            "flight_results": result
        }