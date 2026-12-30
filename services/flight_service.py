import asyncio

from itertools import product

import httpx

from decorators.execution_logger import (
    execution_logger
)

from observers.event_manager import EventManager

from interfaces.event_observer import Event


class FlightService:

    def __init__(

        self,

        client: httpx.AsyncClient,

        api_key: str,

        event_manager: EventManager
    ):

        self._client = client

        self._api_key = api_key

        self._event_manager = event_manager

        self._semaphore = asyncio.Semaphore(3)


    async def _search_route(

        self,

        source: str,

        destination: str
    ):

        async with self._semaphore:

            response = await self._client.get(

                "https://api.aviationstack.com/v1/flights",

                params={

                    "access_key": self._api_key,

                    "dep_iata": source,

                    "arr_iata": destination,

                    "limit": 5
                }
            )
            print(f"Flight result for {source } { destination}  is {response}")

            if response.is_error:

                # Avoid including the API key from the URL
                # in application exception messages.
                raise RuntimeError(
                    f"Flight API HTTP {response.status_code}"
                )

            data = response.json()
            print(f"Flight data {data}")

            if data.get("error"):

                raise RuntimeError(
                    "Flight provider returned an error"
                )

            return {

                "source": source,

                "destination": destination,

                "flights": data.get("data", []),

                "pagination": data.get("pagination")
            }


    @execution_logger
    async def search(

        self,

        source_codes: list[str],

        destination_codes: list[str]
    ):

        routes = [

            (source, destination)

            for source, destination in product(

                source_codes,

                destination_codes
            )

            if source != destination
        ]

        results = await asyncio.gather(

            *[

                self._search_route(source, destination)

                for source, destination in routes
            ],

            return_exceptions=True
        )

        successful = []

        failed = []

        for route, result in zip(routes, results):

            if isinstance(result, BaseException):

                failed.append({

                    "source": route[0],

                    "destination": route[1],

                    "error": "Flight search failed"
                })

            else:

                successful.append(result)

        await self._event_manager.publish(

            Event(

                name="flight_search_completed",

                payload={

                    "successful_routes":
                        len(successful),

                    "failed_routes":
                        len(failed)
                }
            )
        )

        return {

            "routes": successful,

            "failed_routes": failed
        }