import unittest
from unittest.mock import Mock, patch

from ctkmvc import BaseController, BaseModel

try:
    import tkinter
except ModuleNotFoundError as exc:
    if exc.name not in ('tkinter', '_tkinter'):
        raise
    tkinter = None
else:
    import customtkinter as ctk
    from ctkmvc import BaseView


class Counter(BaseModel[int]):
    def __init__(self):
        super().__init__()
        self.value = 0

    def increment(self):
        self.value += 1
        self.notify(self.value)


class ModelTests(unittest.TestCase):
    def test_multiple_observers_and_unsubscribe(self):
        model = Counter()
        first, second = [], []
        unsubscribe = model.subscribe(first.append)
        model.subscribe(second.append)
        model.increment()
        unsubscribe()
        unsubscribe()
        model.increment()
        self.assertEqual(first, [1])
        self.assertEqual(second, [1, 2])

    def test_subscription_changes_during_notification(self):
        model = Counter()
        later = Mock()
        removed = Mock()

        def observer(event):
            unsubscribe()
            model.subscribe(later)

        model.subscribe(observer)
        unsubscribe = model.subscribe(removed)
        model.increment()
        removed.assert_not_called()
        later.assert_not_called()
        model.increment()
        later.assert_called_once_with(2)


class Controller(BaseController[Counter, Mock]):
    def bind_actions(self):
        self.view.set_command(self.model.increment)


class ControllerTests(unittest.TestCase):
    def test_injected_view(self):
        model, view = Counter(), Mock()
        controller = Controller(model, view)
        controller.bind_actions()
        command = view.set_command.call_args.args[0]
        command()
        self.assertEqual(model.value, 1)
        self.assertIs(controller.model, model)
        self.assertIs(controller.view, view)


if tkinter is not None:
    class View(BaseView[Counter, int]):
        def build(self):
            self.values = []

        def render(self):
            self.values.append(self.model.value)


@unittest.skipIf(tkinter is None, 'Tkinter is not installed')
class ViewLifecycleTests(unittest.TestCase):
    def test_subscription_lifecycle_without_display(self):
        with patch.object(ctk.CTkFrame, '__init__', return_value=None), patch.object(ctk.CTkFrame, 'destroy'):
            model = Counter()
            view = View(None, model)
            self.assertEqual(view.values, [0])
            model.increment()
            view.destroy()
            model.increment()
            self.assertEqual(view.values, [0, 1])

    def test_failed_initial_render_unsubscribes(self):
        model = Counter()
        with patch.object(ctk.CTkFrame, '__init__', return_value=None), patch.object(ctk.CTkFrame, 'destroy'), patch.object(View, 'render', side_effect=ValueError('render')) as render:
            with self.assertRaises(ValueError):
                View(None, model)
            model.increment()
            render.assert_called_once()


@unittest.skipIf(tkinter is None, 'Tkinter is not installed')
class GuiTests(unittest.TestCase):
    def test_real_widgets_and_parent_destruction(self):
        try:
            root = ctk.CTk()
        except tkinter.TclError as exc:
            self.skipTest(f'Tk unavailable: {exc}')
        root.withdraw()
        self.addCleanup(root.destroy)
        model = Counter()
        parent = ctk.CTkFrame(root)

        class LabelView(BaseView[Counter, int]):
            def build(self):
                self.label = ctk.CTkLabel(self)
                self.label.pack()

            def render(self):
                self.label.configure(text=str(self.model.value))

        first = LabelView(parent, model)
        second = LabelView(root, model)
        self.assertEqual(first.label.cget('text'), '0')
        model.increment()
        self.assertEqual(first.label.cget('text'), '1')
        self.assertEqual(second.label.cget('text'), '1')
        parent.destroy()
        model.increment()
        self.assertEqual(second.label.cget('text'), '2')