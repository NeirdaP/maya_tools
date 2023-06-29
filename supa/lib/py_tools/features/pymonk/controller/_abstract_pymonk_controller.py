import warnings
import pprint

from smks_core.logging import LOGGER

from smks_core.pipe.path_tools import get_task_asset_structure_file_path, \
    prepare_directory, get_task_guides_file_path
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymonk_maya_controller import \
    PymonkMayaController

from smks_core.utils.maya import display

from smks_core.utils.maya.decorators import undoable
from smks_core.utils.maya.progress_window_controller \
    import ProgressWindowController

from smks_core.rigging.pymonk.asset_structures import AssetStructures
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.asset_controller import AssetController
from smks_core.rigging.pymonk.limb_settings import LimbSettings
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions \
    import ExistingGuidesError, ExistingModError, NoGuidesError, ParentingError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions \
    import ExistingRigError
from smks_core.shared_controllers.pipe_controller import PipeController
from smks_core.shared_controllers.naming_convention_controller \
    import NamingConventionController
from smks_core.utils.python.json_tools import write_file
from smks_core.utils.python.json_tools import get_ordered_dict_from_file

from supa.lib.py_tools.features.pymonk.view.dialogs.mirror_limbs_dialog import \
    MirrorLimbsDialog

from supa.lib.py_tools.qt.decorators import notify_user
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning
from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog \
    import ConfirmDialog
from supa.lib.py_tools.features.pymonk.controller._view_controller \
    import ViewController
from supa.lib.py_tools.features.pymonk.view.context_menus.\
    selection_context_menu import SelectContextMenu
from supa.lib.py_tools.features.pymonk.view.dialogs.set_parameters_dialog \
    import SetParametersDialog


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
