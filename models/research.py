from pydantic import BaseModel,Field

from models.airport import Airport


class SearchResult(BaseModel):
    title: str

    content: str

    url: str

    score: float | None = None
    
    
    
class AirportResearch(BaseModel):

    airport: Airport

    categories: dict[
        str, list[SearchResult]
    ] = Field(default_factory=dict)

    failed_categories: list[str] = Field(
        default_factory=list
    )    