import asyncio
import logging

from interfaces.event_observer import (
    Event,
    IEventObserver
)


logger = logging.getLogger(__name__)


class EventManager:

    def __init__(self):

        self._observers: list[
            IEventObserver
        ] = []


    def subscribe(
        self,
        observer: IEventObserver
    ):

        if observer not in self._observers:

            self._observers.append(observer)


    def unsubscribe(
        self,
        observer: IEventObserver
    ):

        if observer in self._observers:

            self._observers.remove(observer)


    async def publish(
        self,
        event: Event
    ):

        results = await asyncio.gather(

            *[

                asyncio.wait_for(
                    observer.update(event),
                    timeout=2
                )

                for observer in self._observers
            ],

            return_exceptions=True
        )

        for result in results:

            if isinstance(result, Exception):

                logger.error(
                    "Observer execution failed: %s",
                    type(result).__name__
                )