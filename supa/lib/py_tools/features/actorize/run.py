


def run_actorize():
    from supa.lib.py_tools.features.pymonk.models.pymonk_editable_model import(
        PymonkEditableModel)
    from supa.lib.py_tools.features.actorize.actorize_dialog import (
        ActorizeDialog)
    from supa.lib.py_tools.features.pymonk.controllers.view_controllers. \
        pymonk_view_controller import PymonkViewController
    model = PymonkEditableModel()
    view = ActorizeDialog()
    controller = PymonkViewController(model, view)
    controller.initialize()
