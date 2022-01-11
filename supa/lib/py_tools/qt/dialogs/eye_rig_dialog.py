"""Animation Ui Module."""
# from smks_core.logging import LOGGER, SPACE
# import pprint
# from smks_core.rigging.eye import exceptions
# from smks_core.rigging.eye import tools
# from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import decorators
# from smks_core.utils.maya import pymel_tools
from supa.lib.py_tools.qt import smart_widgets as sw
from . import eye_mod_dialog


class EyeRigDialog(eye_mod_dialog.EyeModDialog):
    """Animation UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Eye Rig Dialog'

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    # @property
    # def eye_loc(self):
    #     return pymel_tools.cast_node(self.eye_loc_holder.get())

    # @property
    # def eye_locs(self):
    #     LOGGER.info('{}'.format('#' * 80))
    #     selected_eye_locs = tools.get_selected_eye_locs()
    #     if not selected_eye_locs:
    #         raise exceptions.EyeLocSelectionError(
    #             'Please select at least one eye locator')

    #     LOGGER.info('Returning: {}'.format(selected_eye_locs))
    #     LOGGER.info('{}'.format('#' * 80))
    #     return selected_eye_locs

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, controller, parent=None):
        super(EyeRigDialog, self).__init__(controller, parent=parent)

        # self.eye_loc_holder = holders.SmartHolder()
        # self.layout().addWidget(self.eye_loc_holder)

        rig_eye_button = sw.SmartButton(
            self._rig_eye_meshes, icon=sw.SmartIcon('rig'))

        self.main_layout.addWidget(rig_eye_button)

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    @decorators.notify_user
    def _rig_eye_meshes(self):
        """
        Rig en existing eye msh system grp driven by a placement/scale locator.
        """
        # eye_locs = self.eye_locs
        # LOGGER.info('eye_locs: {}'.format(eye_locs))

        # for eye_loc in eye_locs:
        #     LOGGER.info('{}- {}'.format(SPACE, eye_loc))
        #     # pprint.pprint(tools.get_model_from_loc(eye_loc))
        #     self.controller.create_rig()
        # # self.controller.__init__(
        # #     self.model, self.center, self.tip,
        # #     naming_convention=self.naming_convention)
        # # self.controller.create_msh()

        self.controller.create_rig()
