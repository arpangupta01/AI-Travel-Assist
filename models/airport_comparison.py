from pydantic import BaseModel,Field


class TouristAttraction(BaseModel):
    
    name:str
    description:str
    
    distance_km:float | None = None
    source_url:str | None = None


class RentalFacility(BaseModel):
    name:str
    vehicle_types:list[str]
    price_per_day:float | None = None
    website:str | None=None
    

class Accommodation(BaseModel):
    name:str
    property_type:str
    price_per_night:float | None = None
    wesite:str | None = None


class AirportComparison(BaseModel):
    iata_code:str
    airport_name:str
    area:str
    attractions:list[TouristAttraction]
    rentals:list[RentalFacility]
    accommodation:list[Accommodation]
    transportation:list[str]
    advantages:list[str]
    disadvantages:list[str]
    best_for:list[str]
    source_urls:list[str]=Field(
        default_factory=list
    )
    
class AirportComparisonResponse(BaseModel):
    airports:list[AirportComparison]                 