from .model import Model
from .view import CreateFromComponentsDialog
from .view.widgets import CreateFromComponentsWidget
from .controller import CreateFromComponentsController


if __name__ == "__main__":
    """
    import traceback
    try:
        from supa.lib.py_tools.features.create_from_components import Model
        from supa.lib.py_tools.features.create_from_components import View
        from supa.lib.py_tools.features.create_from_components import Controller
        
        model = Model()
        view = View()
        controller = Controller(model, view)
    except Exception:
        traceback.print_exc()
    """
    import traceback

    try:
        model = Model()
        view = View()
        controller = Controller(model, view)
    except Exception:
        traceback.print_exc()
