

def run_skinning_panel():
    """Facade function that encapsulates the MVC pattern"""
    from pymonk.src.pymel.ui.skin_view_model import SkinViewModel
    from maya_tools.src.lib.py_tools.features.skinning_panel.dialogs.skinning_maya_widget\
        import SkinningMayaWidget
    from maya_tools.src.lib.py_tools.features.skinning_panel._controller\
        import SkinningPanelController

    model = SkinViewModel()
    view = SkinningMayaWidget()
    controller = SkinningPanelController(model, view)
    # controller.view.show()
    view.show()
    return controller
