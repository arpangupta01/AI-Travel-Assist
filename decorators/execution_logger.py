import time
import logging
import inspect

from functools import wraps

logger=logging.getLogger("tripmate.execution")


def execution_logger(func):
    if inspect.iscoroutinefunction(func):
        @wraps(func)
        async def async_wrapper(*args,**kwargs):
            start_time=time.perf_counter()
            logger.info("START | %s",
                func.__qualname__)
            
            try:
                result=await func(*args,**kwargs)
            
            except Exception:
                logger.exception(
                    "FAILED | %s",
                    func.__qualname__
                )
                raise
            
            else :
                logger.info("SUCCESS | %s",
                    func.__qualname__)
                
                return result
            
            finally:
                
                elapsed=(time.perf_counter()-start_time)*1000
                logger.info(
                    "END | %s | %.3f ms",
                    func.__qualname__,
                    elapsed
                )
            
        return async_wrapper
    
    @wraps(func)
    def sync_wrapper(*args,**kwargs):
        start_time=time.perf_counter()
        
        logger.info("START | %s",
            func.__qualname__)   
        
        try:

            result = func(*args, **kwargs)

        except Exception:

            logger.exception(
                "FAILED | %s",
                func.__qualname__
            )

            raise

        else:

            logger.info(
                "SUCCESS | %s",
                func.__qualname__
            )

            return result

        finally:

            elapsed = (
                time.perf_counter() - start_time
            ) * 1000

            logger.info(
                "END | %s | %.3f ms",
                func.__qualname__,
                elapsed
            )

    return sync_wrapper        