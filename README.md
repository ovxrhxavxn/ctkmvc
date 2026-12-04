# ctkmvc

![Python](https://img.shields.io/badge/Python-3.14%2B-blue)
![CustomTkinter](https://img.shields.io/badge/CustomTkinter-5.2.2%2B-blue)
![Version](https://img.shields.io/badge/version-0.1.0-green)

**Lightweight Active MVC building blocks for [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) applications.**

ctkmvc provides reusable, typed base classes for separating application state, graphical interfaces, and user interaction logic. Instead of manually synchronizing widgets with application state, views subscribe to model events and update automatically when the model publishes a change.

## Features

- Active Model–View–Controller architecture with synchronous model notifications.
- Typed events and generic base classes for models, views, and controllers.
- Explicit constructor dependency injection without a container or global registry.
- Automatic view subscription, initial rendering, and subscription cleanup.
- Multiple views observing the same model.
- Compatibility with standard CustomTkinter frame layouts and configuration options.
- Model and controller testing without a graphical environment or Tkinter.

## Architecture

```mermaid
flowchart LR
    User -->|Interaction| View
    View -->|Widget command| Controller
    Controller -->|Domain operation| Model
    Model -->|Change notification| View
```

| Component | Responsibility |
| --- | --- |
| Model | Owns application state and domain logic; publishes events after changes. |
| View | Creates widgets and renders model state. |
| Controller | Connects user actions to model operations. |

Unlike passive MVC, the controller does not need to refresh the view after each operation. Changes initiated by other components also reach subscribed views, provided the model publishes an event.

The library uses the **Observer** pattern for notifications, **Template Method** for view initialization, and **Dependency Injection** for component dependencies. The application entry point serves as the **Composition Root**, where components are created and connected explicitly.

## Installation

### Requirements

- Python 3.14 or newer.
- CustomTkinter >= 5.2.2, < 6 (installed automatically as a dependency).
- Tkinter and Tcl/Tk for graphical applications.

Tkinter is a Python standard library module with native dependencies. If it is missing, install it using your operating system's package manager for the Python interpreter you use:

| Distribution | Command |
| --- | --- |
| Fedora | `sudo dnf install python3-tkinter` |
| Arch Linux | `sudo pacman -S tk` |
| Debian / Ubuntu | `sudo apt install python3-tk` |

Package names may vary for separately installed Python versions. Verify Tkinter with `python -m tkinter` (or `uv run python -m tkinter` inside a uv project).

### From a local checkout

Run from the ctkmvc repository root:

```sh
uv sync
uv run python examples/counter.py
```

To install a local checkout as a dependency of another project:

```sh
uv add /path/to/ctkmvc
```

Alternatively, with pip and a compatible Python environment:

```sh
python -m pip install /path/to/ctkmvc
```

## Quick start

The following complete example implements a counter with a typed domain event. Save it as `main.py` in a project with ctkmvc installed and run `uv run python main.py`.

```python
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
```

The initial counter value is rendered during view construction. Clicking the button invokes the controller, which changes the model. The model publishes `CountChanged`, and the view refreshes automatically. The scheduled increment demonstrates that changes outside the controller work the same way.

See also [examples/counter.py](examples/counter.py).

## Public API

All three base classes are available directly from `ctkmvc`.

### `BaseModel[EventT]`

An observable base class with no GUI dependencies. Subclasses define their own state, validation, and domain operations.

| Method | Description |
| --- | --- |
| `__init__()` | Initializes the observer registry. Call it from subclass constructors. |
| `subscribe(observer)` | Registers a callback accepting an event and returns an unsubscribe function. |
| `notify(event)` | Delivers an event to current observers synchronously. |

Manual subscriptions are useful for logging, testing, or other non-GUI consumers:

```python
model = CounterModel()
unsubscribe = model.subscribe(lambda event: print(event.value))
model.increment()  # Prints 1
unsubscribe()
model.increment()  # No notification to the removed observer
```

Calling the returned unsubscribe function repeatedly is safe. Each subscription is independent. Observers are called in registration order; subscriptions added during delivery take effect on the next notification, and removed subscriptions are skipped. Exceptions propagate to the caller and interrupt delivery.

### `BaseView[ModelT, EventT]`

An abstract subclass of `customtkinter.CTkFrame`. The constructor accepts `master`, `model`, and additional frame keyword arguments.

| Member | Description |
| --- | --- |
| `model` | Read-only property exposing the injected model. |
| `build()` | Required override. Creates and lays out child widgets. |
| `render()` | Required override. Updates existing widgets from current model state. |
| `on_model_changed(event)` | Calls `render()` by default; override for event-specific updates. |
| `destroy()` | Unsubscribes from the model and destroys the frame. |

The base constructor calls `build()`, subscribes to the model, and calls `render()`. Initialize any additional dependencies before calling `super().__init__()`.

Several views can share a single model:

```python
model = CounterModel()
first = CounterView(root, model)
second = CounterView(root, model)
first.pack()
second.pack()
model.increment()  # Both views refresh.
```

### `BaseController[ModelT, ViewT]`

An abstract controller with explicit model and view dependencies. It does not require a specific widget class, allowing a test double to replace the real view.

| Member | Description |
| --- | --- |
| `__init__(model, view)` | Stores injected dependencies. |
| `model` | Read-only property exposing the model. |
| `view` | Read-only property exposing the view. |
| `bind_actions()` | Required override. Connects widget commands or other actions to controller methods. |

Call `bind_actions()` explicitly after construction. Additional dependencies, such as repositories or application services, can be passed through subclass constructors. Keep domain rules in the model or domain services rather than in widget callbacks.

## Lifecycle and threading

- Publish events explicitly after updating model state. Assigning an attribute alone does not trigger a notification.
- Notifications execute synchronously on the calling thread. Models observed by views must be updated on the Tk GUI thread.
- For background work, transfer results to the GUI thread, for example through a queue polled using Tk's `after()` method. Automatic cross-thread dispatch is not provided.
- Destroy a view or its parent to release its automatic model subscription. Hiding a frame does not unsubscribe it.
- If overriding `destroy()`, call the base implementation. For manual subscriptions, retain and invoke the unsubscribe function when it is no longer needed.

## Development

```text
src/ctkmvc/
    __init__.py    Public API
    model.py       Observable model
    view.py        CustomTkinter view lifecycle
    controller.py  Controller dependencies
    py.typed       Typing marker
examples/
    counter.py     Complete Active MVC example
tests/
    test_mvc.py    Unit and integration tests
```

Install dependencies and run the test suite:

```sh
uv sync
uv run python -m unittest discover -s tests -v
```

Model and controller tests run without Tkinter. View lifecycle tests require Tkinter, and the real-widget integration test also requires a display. Tests with unavailable GUI prerequisites are skipped.

Build source and wheel distributions:

```sh
uv build
```

The generated distributions are placed in `dist/`.

## Project status

ctkmvc is currently at version 0.1.0 and provides the core building blocks of Active MVC. It does not prescribe application navigation, persistence, asynchronous execution, or a dependency injection container.
