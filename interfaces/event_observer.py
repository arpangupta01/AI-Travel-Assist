from abc import ABC, abstractmethod

from dataclasses import dataclass, field

from datetime import datetime, timezone


@dataclass(frozen=True)
class Event:

    name: str

    payload: dict

    timestamp: datetime = field(

        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )


class IEventObserver(ABC):

    @abstractmethod
    async def update(
        self,
        event: Event
    ) -> None:

        pass