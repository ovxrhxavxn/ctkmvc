"""CustomTkinter views that observe a model directly."""

from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Any, Generic

import customtkinter as ctk

from .model import EventT, ModelT


class BaseView(ctk.CTkFrame, ABC, Generic[ModelT, EventT]):
    """A frame with automatic model subscription and cleanup.

    Override build and render. Both run during construction, so initialize
    any extra dependencies before calling super().__init__().
    """

    def __init__(self, master: Any, model: ModelT, **kwargs: Any) -> None:
        super().__init__(master, **kwargs)
        self._model = model
        self._unsubscribe: Callable[[], None] | None = None
        try:
            self.build()
            self._unsubscribe = model.subscribe(self.on_model_changed)
            self.render()
        except BaseException:
            self.destroy()
            raise

    @property
    def model(self) -> ModelT:
        return self._model

    @abstractmethod
    def build(self) -> None:
        """Create and lay out child widgets."""

    @abstractmethod
    def render(self) -> None:
        """Read current model state and update existing widgets."""

    def on_model_changed(self, event: EventT) -> None:
        """Refresh the view; override for event-specific updates."""
        self.render()

    def destroy(self) -> None:
        if self._unsubscribe is not None:
            self._unsubscribe()
            self._unsubscribe = None
        super().destroy()