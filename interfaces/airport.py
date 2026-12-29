from pydantic import BaseModel,Field


class Airport(BaseModel):
    iata_code:str=Field(
        min_length=3,
        max_length=3
        
    )
    name:str
    city:str
    area:str
    state:str
    country:str
    latitude:float |None=None
    longitude:float | None=None
    scheduled_service: bool = False

    airport_type: str | None = None


class AirportResearch(BaseModel):
    airport:Airport
    research_data:dict[str,str]
    errors:dict[str,str]=Field(
        default_factory=dict
    )    