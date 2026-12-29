import asyncio 
import logging 
import hashlib

from cachetools import TTLCache

from interfaces.research_strategy import (
    IResearchStrategy
)

from models.research import SearchResult

logger=logging.getLogger(__name__)

class CachedResearchStrategy(
    IResearchStrategy
):
    def __init__(self,strategy:IResearchStrategy,ttl:int =86400,maxsize:int=1000):
        self._strategy=strategy
        self._cache=TTLCache(
            maxsize=maxsize,
            ttl=ttl
        )
        self._lock =asyncio.Lock()
        
        self._inflight={}
    
    
    async def _fetch_and_cache(
        self,
        key:str,
        query:str
    ):    
        try:
            result=await self._strategy.search(query)
            
            async with self._lock:
                self._cache[key]=result
            
            return result    
        finally:
            async with self._lock:
                self._inflight.pop(key,None)
    
    
    async def search(
        self,query:str
    )->list[SearchResult]:
        
        key=hashlib.sha256(
            query.encode("utf-8")
        ).hexdigest()
        
        async with self._lock:
            if key in self._cache:
                logger.info("Research cache HIT")
                
                return [ item.model_copy(deep=True) for item in self._cache[key]]            
            
            task=self._inflight.get(key)
            
            if task is None:
                logger.info("Research cache Miss")
                task=asyncio.create_task(
                    self._fetch_and_cache(
                        key,
                        query
                    )
                )
                self._inflight[key]=task
            
            else :
                logger.info(
                    "Joining existing research request"
                )
            
            result = await asyncio.shield(task)

            return [

                item.model_copy(deep=True)

                for item in result
            ]    
                    