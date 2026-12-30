import json
import logging

from collections import defaultdict

from pathlib import Path

from interfaces.airport_repository import(IAirportrepository)

from models.airport import Airport

from decorators.execution_logger import (
    execution_logger
)

logger=logging.getLogger(__name__)

class DictionaryAirportRepository(
    IAirportrepository
):
    def __init__(self,file_path:Path,scheduled_only:bool = True):
        self._file_path=file_path
        self._scheduled_only=scheduled_only
        self._airports:dict[str,Airport]={}
        self._city_index:dict[str,tuple[str,...]]={}
        self._initialize()
        
    
    @execution_logger
    def _initialize(self):
        with self._file_path.open(
            "r",
            encoding="utf-8",
            
        )  as file:
            data=json.load(file)
        
        city_index=defaultdict(list)
        for code,metadata in data.items():
                airport=Airport.model_validate(
                    metadata
                )
                if (self._scheduled_only and not airport.scheduled_service):
                    continue
                
                code=airport.iata_code
                self._airports[code]=airport
                
                city=airport.city.casefold().strip()
                if city:
                    city_index[city].append(code)
                
        self._city_index={
            city:tuple(codes)
            for city,codes in city_index.items()
        } 
        
        # Airports serving a broader destination.
        metro_airports = {

            "goa": ("GOI", "GOX"),

            "mumbai": ("BOM", "NMI"),

            "delhi": ("DEL", "HDO", "DXN")
        }
        
        for city,codes in metro_airports.items():
            available_codes=tuple(
                code for code in codes
                if code in self._airports
            )
            existing_codes=self._city_index.get(city,())
            
            self._city_index[city]=tuple(
                dict.fromkeys(
                    existing_codes+available_codes
                )
            )
            
            logger.info(
                 "Airport repository initialized | "
            "airports=%d | cities=%d",

            len(self._airports),

            len(self._city_index)
            )
            
            
    async def get_by_city(self, city)->list[Airport]:
        
        codes=self._city_index.get(
            city.casefold().strip(),
            ()
        )
        
        return [self._airports[code] for code in codes]
    
    
    async def get_by_iata(
        self,
        code: str
    ) -> Airport | None:

        return self._airports.get(
            code.upper().strip()
        )


    
                
        
                          
        
