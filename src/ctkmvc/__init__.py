"""Active MVC building blocks for CustomTkinter."""

from typing import TYPE_CHECKING

from .controller import BaseController
from .model import BaseModel

if TYPE_CHECKING:
    from .view import BaseView

__all__ = ["BaseController", "BaseModel", "BaseView"]


def __getattr__(name: str):
    if name == "BaseView":
        from .view import BaseView

        globals()[name] = BaseView
        return BaseView
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
