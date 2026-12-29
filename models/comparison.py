from pydantic import BaseModel, Field


class TouristAttraction(BaseModel):

    name: str

    description: str

    distance_km: float | None = None

    source_url: str | None = None


class RentalFacility(BaseModel):

    name: str

    vehicle_types: list[str]

    price_per_day_inr: float | None = None

    source_url: str | None = None


class Accommodation(BaseModel):

    name: str

    property_type: str

    price_per_night_inr: float | None = None

    source_url: str | None = None


class AirportComparison(BaseModel):

    iata_code: str

    airport_name: str

    area: str

    summary: str

    attractions: list[TouristAttraction] = Field(
        default_factory=list
    )

    rentals: list[RentalFacility] = Field(
        default_factory=list
    )

    accommodations: list[Accommodation] = Field(
        default_factory=list
    )

    transportation: list[str] = Field(
        default_factory=list
    )

    advantages: list[str] = Field(
        default_factory=list
    )

    disadvantages: list[str] = Field(
        default_factory=list
    )

    best_for: list[str] = Field(
        default_factory=list
    )

    source_urls: list[str] = Field(
        default_factory=list
    )

    research_incomplete: bool = False


class AirportComparisonResponse(BaseModel):

    airports: list[AirportComparison]