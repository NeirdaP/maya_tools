from .model import Model
from .controller import CreateFromComponentsController


if __name__ == "__main__":
    """
    import traceback
    try:
        from maya_tools.supa.lib.py_tools.features.create_from_components import Model
        from maya_tools.supa.lib.py_tools.features.create_from_components import View
        from maya_tools.supa.lib.py_tools.features.create_from_components import Controller
        
        models = Model()
        view = View()
        controller = Controller(models, view)
    except Exception:
        traceback.print_exc()
    """
    import traceback

    try:
        model = Model()
        view = View()
        controller = CreateFromComponentsController(model, view)
    except Exception:
        traceback.print_exc()
