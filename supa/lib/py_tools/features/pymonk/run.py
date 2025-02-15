def run_pymonk():
    from supa.resources import icons
    print(icons)
    from supa.lib.py_tools.features.pymonk.model.pymonk_model import (
        PymonkModel)
    from supa.lib.py_tools.features.pymonk.view.pymonk_view import PymonkView
    from supa.lib.py_tools.features.pymonk.controller.pymonk_controller import(
        PymonkController)

    controller = PymonkController(model=PymonkModel(), view=PymonkView())
    controller.set_controller()
    controller.show_view()
