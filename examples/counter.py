from dataclasses import dataclass

import customtkinter as ctk

from ctkmvc import BaseController, BaseModel, BaseView


@dataclass(frozen=True)
class CountChanged:
    value: int


class CounterModel(BaseModel[CountChanged]):
    def __init__(self) -> None:
        super().__init__()
        self._count = 0

    @property
    def count(self) -> int:
        return self._count

    def increment(self) -> None:
        self._count += 1
        self.notify(CountChanged(self._count))


class CounterView(BaseView[CounterModel, CountChanged]):
    def build(self) -> None:
        self.label = ctk.CTkLabel(self, text="")
        self.label.pack(padx=20, pady=10)
        self.button = ctk.CTkButton(self, text="+1")
        self.button.pack(padx=20, pady=10)

    def render(self) -> None:
        self.label.configure(text=str(self.model.count))


class CounterController(BaseController[CounterModel, CounterView]):
    def bind_actions(self) -> None:
        self.view.button.configure(command=self.increment)

    def increment(self) -> None:
        self.model.increment()


def main() -> None:
    root = ctk.CTk()
    root.title("Active MVC counter")
    model = CounterModel()
    view = CounterView(root, model)
    view.pack(padx=20, pady=20)
    controller = CounterController(model, view)
    controller.bind_actions()
    # Changes outside the controller also update the view.
    root.after(1000, model.increment)
    root.mainloop()


if __name__ == "__main__":
    main()