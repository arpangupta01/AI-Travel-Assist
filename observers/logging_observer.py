import logging

from interfaces.event_observer import (
    Event,
    IEventObserver
)


logger = logging.getLogger("tripmate.events")


class LoggingObserver(IEventObserver):

    async def update(
        self,
        event: Event
    ):

        logger.info(

            "EVENT | %s | %s",

            event.name,

            event.payload
        )