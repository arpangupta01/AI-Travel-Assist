from dataclasses import dataclass

from pathlib import Path

import httpx

from langchain_groq import ChatGroq

from config.settings import get_settings

from repositories.dictionary_airport_repository import (
    DictionaryAirportRepository
)

from strategies.tavily_strategy import (
    TavilyResearchStrategy
)

from decorators.cached_research import (
    CachedResearchStrategy
)

from observers.event_manager import EventManager

from observers.logging_observer import LoggingObserver

from services.city_normalizer import CityNormalizer

from services.airport_resolver import (
    AirportResolverServices
)

from services.airport_research_service import (
    AirportResearchService
)

from services.airport_comparison_service import (
    AirportComparisonService
)

from services.flight_service import FlightService


@dataclass
class Dependencies:

    resolver: AirportResolverServices

    research: AirportResearchService

    comparison: AirportComparisonService

    flights: FlightService

    events: EventManager


def create_dependencies(
    client: httpx.AsyncClient
) -> Dependencies:

    settings = get_settings()

    base_dir = Path(__file__).resolve().parent

    repository = DictionaryAirportRepository(

        file_path=(
            base_dir / "data" / "indian_airports.json"
        ),

        scheduled_only=True
    )

    normalizer = CityNormalizer()

    event_manager = EventManager()

    event_manager.subscribe(
        LoggingObserver()
    )

    tavily_strategy = TavilyResearchStrategy(

        api_key=settings.TAVILY_API_KEY,

        client=client
    )

    cached_strategy = CachedResearchStrategy(

        strategy=tavily_strategy,

        ttl=settings.RESEARCH_CACHE_TTL,

        maxsize=settings.RESEARCH_CACHE_SIZE
    )

    llm = ChatGroq(

        model=settings.GROQ_MODEL,

        api_key=settings.GROQ_API_KEY,

        temperature=0,
        max_tokens=3500,
        reasoning_effort="low",
        max_retries=0
    )

    return Dependencies(

        resolver=AirportResolverServices(

            repository=repository,

            normalizer=normalizer
        ),

        research=AirportResearchService(

            strategy=tavily_strategy,

            event_manager=event_manager,

            max_concurrency=(
                settings.MAX_CONCURRENT_REQUESTS
            ),

            timeout=settings.RESEARCH_TIMEOUT
        ),

        comparison=AirportComparisonService(
            llm=llm
        ),

        flights=FlightService(

            client=client,

            api_key=settings.AVIATIONSTACK_API_KEY,

            event_manager=event_manager
        ),

        events=event_manager
    )