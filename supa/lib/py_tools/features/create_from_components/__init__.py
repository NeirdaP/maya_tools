from .model import Model
from .view import CreateFromComponentsDialog as View
from .controller import CreateFromComponentsController as Controller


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
