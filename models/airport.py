from pydantic import BaseModel, Field, ConfigDict


class Airport(BaseModel):
    model_config = ConfigDict(
        frozen=True
    )  # ConfigDict(frozen=True) This prevents normal reassignment of airport attributes after creation.

    # Airport metadata should not accidentally change while being shared between services.
    iata_code: str = Field(min_length=3, max_length=3, pattern=r"^[A-Z]{3}$")
    name: str
    city: str
    area: str
    state: str
    country: str
    latitude: float | None = None
    longitude: float | None = None
    scheduled_service: bool = False

    airport_type: str | None = None


class AirportResearch(BaseModel):
    airport: Airport
    research_data: dict[str, str]
    errors: dict[str, str] = Field(default_factory=dict)


class AirportRoute(BaseModel):
    source: str
    destination: str
    source_airports: list[Airport]
    destination_airports: list[Airport]

    @property
    def require_source_selection(self) -> bool:
        return len(self.source_airports) > 1

    @property
    def requires_destination_selection(self) -> bool:
        return len(self.destination_airports) > 1
