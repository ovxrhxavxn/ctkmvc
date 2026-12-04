"""Controllers with explicit constructor injection."""

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from .model import ModelT

ViewT = TypeVar("ViewT")


class BaseController(ABC, Generic[ModelT, ViewT]):
    """Connect user actions to model operations.

    Override bind_actions and call it after construction to connect the UI.
    Views can be replaced by test doubles without constructing a window.
    """

    def __init__(self, model: ModelT, view: ViewT) -> None:
        self._model = model
        self._view = view

    @property
    def model(self) -> ModelT:
        return self._model

    @property
    def view(self) -> ViewT:
        return self._view

    @abstractmethod
    def bind_actions(self) -> None:
        """Connect widget commands to controller methods."""