from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.assets.asset_structures import AssetStructures
from smks_core.rigging.pymonk.limbs.settings import LimbSettingsManager
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum

from smks_core.shared_controllers.naming_convention_controller import \
    NamingConventionController
from supa.lib.py_tools.features.pymonk.controller._abstract_pymonk_controller \
    import _AbstractPymonkController
from supa.lib.py_tools.features.pymonk.view.context_menus.\
    selection_context_menu import SelectContextMenu
from supa.lib.py_tools.features.pymonk.view.dialogs.mirror_limbs_dialog import \
    MirrorLimbsDialog
from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import (
    ConfirmDialog)
from supa.lib.py_tools.features.pymonk.controller._view_controller import \
    ViewController
from supa.lib.py_tools.features.pymonk.view.dialogs.progress_dialog import (
    ProgressDialog)


class _AbstractPymonkUserController(_AbstractPymonkController):
    """
    Class that
    """
    def __init__(self, model, view):
        super().__init__()
        self._naming_convention_controller = NamingConventionController(model)
        self._view_controller = ViewController(view)
        self._progress_dialog = ProgressDialog(self.view)

    @property
    def view(self):
        return self.view_controller.view

    @property
    def view_controller(self):
        return self._view_controller

    @property
    def progress_dialog(self):
        return self._progress_dialog

    @property
    def naming_convention_controller(self):
        return self._naming_convention_controller

    @property
    def model(self):
        return self.naming_convention_controller.model

    @property
    def ui_side(self):
        return self.naming_convention_controller.ui_side

    @property
    def ui_naming_convention_name(self):
        return self.naming_convention_controller.ui_naming_convention_name

    def message(self, message):
        """
        Display given message in the Maya viewport
        :param message: text message to display
        :type message: str
        """
        self.maya_controller.display_hud_message(message)

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _get_user_name_input(self):
        """
        Get character name from the scene, and query it from user if None
        :return: existing or asset_name
        :rtype: str
        """
        try:
            asset_name = self.asset_name
        except Exception as e:
            LOGGER.warning(str(e))
            asset_name = None
            pass

        pre_filled_name = ''
        if asset_name:
            pre_filled_name = asset_name
        else:
            try:
                pre_filled_name = self.pipe_controller.get_kabaret_asset_name()
            except Exception as e:
                LOGGER.warning(str(e))
        return self.view_controller.get_asset_name(pre_filled_name)

    def _get_user_limb_type_input(self):
        """
        Query a custom limb type from user
        :return: any custom limb name
        :rtype: str
        """
        return self.view_controller.get_custom_limb_type()

    def _get_user_limb_type(self):
        """
        Query a limb type from user
        :return: limb type name
        :rtype: str
        """
        limb_names = LimbSettingsManager.get_names()
        for name in limb_names:
            LOGGER.debug(f'name: {name}')
        limb_type_menu = SelectContextMenu(limb_names)
        limb_type = self.view.place_and_open_context_menu(limb_type_menu)
        return limb_type

    @staticmethod
    def _get_user_custom_shapes():
        """
        Ask user to choose if custom shapes should be mirrored
        :return:
        :rtype:
        """
        dialog = MirrorLimbsDialog('Would you like to mirror custom shapes or '
                                   'keep circle with radius attribute instead?')
        result = dialog.exec_()
        LOGGER.info(f'result: {result}')
        if result:
            return result

    def _get_user_asset_structure(self):
        """
        Ask user to select an asset_structure
        :return: selected asset_structure
        :rtype: AssetStructure
        """
        asset_structures = AssetStructures()
        # dialog = SelectListDialog(asset_structures.names())
        # dialog.exec_()
        asset_structure_menu = SelectContextMenu(
            asset_structures.names(), color=PymonkEnum.YELLOW)
        asset_structure_menu.set_controller(self)
        selected_asset_structure_name = \
            self.view.place_and_open_context_menu(asset_structure_menu)
        asset_structure = AssetStructures.get_from_name(
            selected_asset_structure_name)
        return asset_structure

    @staticmethod
    def _get_user_confirm(message):
        """
        Display a confirm dialog including the given text message.
        :param message:
        :type message:
        :return: user choice
        :rtype: int
        """
        assert isinstance(message, str), f'Expected a message of type str, ' \
                                         f'got: {type(message)}'
        dialog = ConfirmDialog(message)
        return dialog.exec_()

    def set_controller(self):
        self.view.set_controller(self)

    def show_view(self):
        self.view_controller.show_view()


