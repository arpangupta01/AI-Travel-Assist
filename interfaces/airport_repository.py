from abc import ABC,abstractmethod
from models.airport import Airport

class IAirportrepository(ABC):
    
    @abstractmethod
    async def get_by_iata(
        self,
        code:str
        
    )-> Airport | None:
        pass
    
    @abstractmethod
    async def get_by_city(
        self,
        city:str,
        
    )-> list[Airport]:
        
        pass
    

