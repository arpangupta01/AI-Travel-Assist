import asyncio

from models.airport import Airport

from models.research import AirportResearch

from interfaces.research_strategy import (
    IResearchStrategy
)

from interfaces.event_observer import Event

from observers.event_manager import EventManager

from decorators.execution_logger import (
    execution_logger
)


class AirportResearchService:

    def __init__(

        self,

        strategy: IResearchStrategy,

        event_manager: EventManager,

        max_concurrency: int = 4,

        timeout: int = 30
    ):

        self._strategy = strategy

        self._event_manager = event_manager

        self._timeout = timeout

        self._semaphore = asyncio.Semaphore(
            max_concurrency
        )


    async def _search(self, query: str):

        async with self._semaphore:

            return await asyncio.wait_for(

                self._strategy.search(query),

                timeout=self._timeout
            )


    def _build_queries(
        self,
        airport: Airport,
        role: str
    ) -> dict[str, str]:

        location = (

            f"{airport.name}, "
            f"{airport.area}, "
            f"{airport.city}, India"
        )

        if role == "source":

            return {

                "accessibility": (

                    f"How to reach {location}, "
                    "airport buses, metro, taxis, "
                    "parking and road accessibility"
                )
            }

        return {

            "attractions": (

                f"Famous tourist attractions and "
                f"tourist areas accessible from "
                f"{location}, including road "
                "distance and travel time"
            ),

            "rentals_transport": (

                f"Scooty, motorcycle, self drive "
                f"car rentals, taxis and buses "
                f"near {location}. Include providers "
                "and published prices where available"
            ),

            "accommodation": (

                f"Popular tourist accommodation areas, "
                f"hotels, resorts, hostels and villas "
                f"accessible from {location}"
            )
        }


    @execution_logger
    async def research_airport(

        self,

        airport: Airport,

        role: str = "destination"

    ) -> AirportResearch:

        await self._event_manager.publish(

            Event(

                name="airport_research_started",

                payload={
                    "iata": airport.iata_code,
                    "role": role
                }
            )
        )

        queries = self._build_queries(
            airport,
            role
        )

        results = await asyncio.gather(

            *[

                self._search(query)

                for query in queries.values()
            ],

            return_exceptions=True
        )

        categories = {}

        failed_categories = []

        for category, result in zip(

            queries.keys(),

            results
        ):

            if isinstance(result, BaseException):

                failed_categories.append(category)

            else:

                categories[category] = result

        event_name = (

            "airport_research_completed"

            if categories

            else "airport_research_failed"
        )

        await self._event_manager.publish(

            Event(

                name=event_name,

                payload={

                    "iata": airport.iata_code,

                    "successful_categories":
                        len(categories),

                    "failed_categories":
                        failed_categories
                }
            )
        )

        return AirportResearch(

            airport=airport,

            categories=categories,

            failed_categories=failed_categories
        )


    @execution_logger
    async def research_multiple(

        self,

        airports: list[Airport],

        role: str = "destination"

    ) -> list[AirportResearch]:

        return await asyncio.gather(

            *[

                self.research_airport(
                    airport,
                    role
                )

                for airport in airports
            ]
        )