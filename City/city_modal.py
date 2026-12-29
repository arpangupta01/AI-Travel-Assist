from pydantic import BaseModel,Field
from typing import Literal


class city_data(BaseModel):
    source:str=Field(
        description="Source city"
    )
    dest:str=Field(description="departure city")