from abc import ABC,abstractmethod

from models.research import SearchResult

class IResearchStrategy(ABC):

    @abstractmethod
    async def search(
        self,
        query: str
    ) -> list[SearchResult]:

        pass