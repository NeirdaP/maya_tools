import warnings

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymonk_maya_controller import PymonkMayaController

from smks_core.utils.maya.progress_window_controller \
    import ProgressWindowController

from smks_core.rigging.pymonk.assets.asset_controller import AssetController
from smks_core.shared_controllers.pipe_controller import PipeController
from smks_core.shared_controllers.naming_convention_controller \
    import NamingConventionController

from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.features.pymonk.controller._view_controller \
    import ViewController

warnings.filterwarnings("ignore", category=UserCancelledWarning)


class AbstractPymonkController(object):
    """
    Class that regroups several controllers and uses them to organize the
    appropriate data flow between controllers.
    Controllers:
        - asset_controller
        - view_controller
        - maya_controller
        - pipe_controller
        - progress_window_controller
    """
    def __init__(self, model, view):
        super(AbstractPymonkController, self).__init__()
        self._naming_convention_controller = NamingConventionController(model)
        self._asset_controller = AssetController()
        self._view_controller = ViewController(view)
        self._maya_controller = PymonkMayaController()
        self._pipe_controller = PipeController()
        self._progress_window_controller = ProgressWindowController()

    @property
    def naming_convention_controller(self):
        return self._naming_convention_controller

    @property
    def view_controller(self):
        return self._view_controller

    @property
    def asset_controller(self):
        return self._asset_controller

    @property
    def pipe_controller(self):
        return self._pipe_controller

    @property
    def maya_controller(self):
        return self._maya_controller

    @property
    def model(self):
        return self.naming_convention_controller.model

    @property
    def progress_window_controller(self):
        return self._progress_window_controller

    @property
    def ui_naming_convention_name(self):
        return self.naming_convention_controller.ui_naming_convention_name

    @property
    def ui_side(self):
        return self.naming_convention_controller.ui_side

    @property
    def view(self):
        return self.view_controller.view

    @property
    def asset_name(self):
        return self.asset_controller.asset_name

    @property
    def root_pymel_limb(self):
        return self.asset_controller.root_pymel_limb
