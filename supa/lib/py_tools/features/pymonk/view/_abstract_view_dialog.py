from typing import Optional

from qtpy.QtWidgets import QGridLayout
from qtpy.QtGui import QCursor

from supa.lib.py_tools.features.pymonk.view.\
    _mirror_direction_radio_button_layout import (
    _MirrorDirectionRadioButtonLayout)
from supa.lib.py_tools.features.pymonk.view.context_menus.context_menu import (
    ContextMenu)
from supa.lib.py_tools.qt.dialogs.maya_dialog import MayaDialog


class _AbstractViewDialog(MayaDialog):
    """
    Abstract view dialog.

    This class provides an abstract base class for view dialogs, which are
    responsible for displaying and interacting with Pymonk assets.

    **Attributes:**

    * `_controller` ([`Controller`]): The controller for this dialog.
    * `menu` ([`QMenu`]): The context menu for this dialog.

    **Methods:**

    * `set_controller`(controller: `Controller`): Sets the controller for this
    dialog.
    * `set_asset_name`(asset_name: str): Sets the asset name for this dialog.
    * `fit_view`(): Fits the view to the current asset.
    * `place_and_open_context_menu`(menu: `QMenu`): Places and opens the
    context menu for this dialog.
    """

    # Make this unique enough if using it to clear previous instance!
    ui_name = '_abstract_view_dialog'
    icon_name = 'pymonk_yellow'

    @staticmethod
    def place_and_open_context_menu(menu: ContextMenu) -> Optional[str]:
        """
        Places and opens the context menu.

        Args:
            menu ([`BaseContextMenu`]): The context menu.

        Returns:
            [str]: The text of the selected action.

        Raises:
            `UserCancelledWarning` if the user cancels the context menu.
        """
        position = menu.pos()
        menu.move(position.x() + 1, position.y() + 1)
        selected_q_action = menu.exec_(QCursor.pos())
        if selected_q_action:
            return selected_q_action.text()
        else:
            return None

    def __init__(self):
        super().__init__()
        self._controller = None

        self.mirror_direction_radio_button_layout = (
            _MirrorDirectionRadioButtonLayout())

        self.left_to_right_btn = None
        self.right_to_left_btn = None

        grid_layout = QGridLayout()

        self.setLayout(grid_layout)


    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #
    @property
    def controller(self):
        return self._controller


    def closeEvent(self, event):
        """
        Close event handler.

        Does nothing.

        Args:
            event ([`QCloseEvent`]): The close event.
        """
        event.accept()
