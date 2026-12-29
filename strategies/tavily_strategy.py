import httpx

from interfaces.research_strategy import (IResearchStrategy)

from models.research import SearchResult

class TavilyResearchStrategy(
    IResearchStrategy
):
    def __init__(
        self,api_key:str,
        client:httpx.AsyncClient
    ):
        self._api_key=api_key
        self._client=client
        
    async def search(
        self,
        query:str
    )->list[SearchResult]:
        
        response =await self._client.post(
         "https://api.tavily.com/search",
         headers={
             "Authorization":
                    f"Bearer {self._api_key}"
         },
         json={
             "query": query,

                "search_depth": "basic",

                "max_results": 5,

                "include_answer": False,

                "include_raw_content": False
         }
            
        )
        
        response.raise_for_status()
        data=response.json()
        return [
            SearchResult(
                title=item.get("title",""),
                content=item.get("content",""),
                url=item["url"],
                score=item.get('score')
            )
            for item in data.get("results",[])
            if item.get("url")
        ]    