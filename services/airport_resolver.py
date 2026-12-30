import logging

from interfaces.airport_repository import (IAirportrepository)

from services.city_normalizer import CityNormalizer

from models.airport import AirportRoute


from decorators.execution_logger import (execution_logger)


logger=logging.getLogger(__name__)

class AirportResolverServices:
    def __init__(self,repository:IAirportrepository,normalizer:CityNormalizer):
        self._repository=repository
        self._normalizer=normalizer
        
        
    @execution_logger
    async def resolve(self,source:str,destination:str)->AirportRoute:
        source=self._normalizer.normalize(source)
        
        destination=self._normalizer.normalize(destination)
        logger.info(f"Src {source} && dest {destination}")
        
        if not source or not destination:
            raise ValueError(
                "Source and destination are required"
            )
        
        source_airports=await self._repository.get_by_city(source)
        print(f"Source Airports {source_airports}")
        
        destination_airports=await self._repository.get_by_city(destination)
        
        print(f"dest airport {destination_airports}")
        print(f"Source Airport {source_airports} for source {source}")
        print(f"Destination Airports {destination_airports} for {destination}")
        
        if not source_airports:

            raise ValueError(
                f"No matching airport for {source}"
            )

        if not destination_airports:

            raise ValueError(
                f"No matching airport for {destination}"
            )
            
        logger.info(

            "Airport resolution completed | "
            "source_codes=%s | destination_codes=%s",

            [
                airport.iata_code
                for airport in source_airports
            ],

            [
                airport.iata_code
                for airport in destination_airports
            ]
        )

        return AirportRoute(

            source=source,

            destination=destination,

            source_airports=source_airports,

            destination_airports=destination_airports
        )
        
        
          