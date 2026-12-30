from pydantic import BaseModel, Field


class TouristAttraction(BaseModel):

    name: str

    description: str

    distance_km: float | None = None

    source_url: str | None = None


class RentalFacility(BaseModel):

    name: str

    vehicle_types: list[str] =Field(
        default_factory=list,
        description="Vehicle types. Return [] if unknown."
    )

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
        default_factory=list,
        description="Tourist attractions. Return [] if unavailable. Never null."
    )

    rentals: list[RentalFacility] = Field(
        default_factory=list,
        description="Rental facilities. Return [] if unavailable. Never null."
    )

    accommodations: list[Accommodation] = Field(
        default_factory=list,
        description="Hotels and resorts. Return [] if unavailable. Never null."
    )

    transportation: list[str] = Field(
        default_factory=list,
        description="Transport options. Return [] if unavailable. Never null."
    )

    advantages: list[str] = Field(
        default_factory=list,
        description="Airport advantages. Return [] if unknown. Never null."
    )

    disadvantages: list[str] = Field(
        default_factory=list,
        description="Airport disadvantages. Return [] if unknown. Never null."
    )

    best_for: list[str] = Field(
        default_factory=list,
        description="Suitable traveller categories. Return [] if unknown. Never null."
    )

    source_urls: list[str] = Field(
        default_factory=list,
        description="Evidence URLs. Return [] if unavailable. Never null."
    )

    research_incomplete: bool = False


class AirportComparisonResponse(BaseModel):

    airports: list[AirportComparison]