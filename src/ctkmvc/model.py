"""Observable models independent of the GUI."""

from collections.abc import Callable
from typing import Any, Generic, TypeVar

EventT = TypeVar("EventT")


class BaseModel(Generic[EventT]):
    """Publish typed events synchronously after changing model state."""

    def __init__(self) -> None:
        self._observers: dict[object, Callable[[EventT], None]] = {}

    def subscribe(self, observer: Callable[[EventT], None]) -> Callable[[], None]:
        """Register an observer and return an idempotent unsubscribe function."""
        token = object()
        self._observers[token] = observer

        def unsubscribe() -> None:
            self._observers.pop(token, None)

        return unsubscribe

    def notify(self, event: EventT) -> None:
        """Notify in registration order on the calling thread.

        New subscriptions take effect on the next notification. Removed
        subscriptions are skipped. Exceptions from observers propagate.
        """
        for token in tuple(self._observers):
            observer = self._observers.get(token)
            if observer is not None:
                observer(event)


ModelT = TypeVar("ModelT", bound=BaseModel[Any])