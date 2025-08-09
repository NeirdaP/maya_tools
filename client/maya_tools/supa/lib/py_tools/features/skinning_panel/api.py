def run_skinning_panel():
    """Facade function that encapsulates the MVC pattern"""
    from smks_core.src.models.skin_view_model import (
        SkinViewModel)
    from maya_tools.supa.lib.py_tools.features.skinning_panel.dialogs.skinning_dialog\
        import SkinningWidget
    from maya_tools.supa.lib.py_tools.features.skinning_panel._controller\
        import SkinningPanelController

    model = SkinViewModel()
    view = SkinningWidget()
    controller = SkinningPanelController(model, view)
    # controller.view.show()
    view.show()
    return controller
