import warnings

from qtpy.QtWidgets import QHBoxLayout, QVBoxLayout, QRadioButton
from qtpy.QtGui import QCursor

from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning

warnings.filterwarnings("ignore", category=UserCancelledWarning)


class _AbstractViewDialog(MayaDockableDialog):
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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._controller = None
        self.menu = None

        self.left_to_right_btn = None
        self.right_to_left_btn = None

        self.setWindowIcon(sw.SmartIcon('pymonk_yellow'))

        self.setLayout(QVBoxLayout())

        refresh_icon = sw.SmartIcon('refresh')
        fit_icon = sw.SmartIcon('fit_view', color='yellow')
        image_icon = sw.SmartIcon('character_image', color='yellow')
        select_icon = sw.SmartIcon('select', color='yellow')
        update_pymel_limbs_icon = sw.SmartIcon('update2', color='yellow')

        self.refresh_button = sw.SmartButton(icon=refresh_icon, label=None)
        self.fit_view_button = sw.SmartButton(icon=fit_icon, label=None)
        self.set_background_button = sw.SmartButton(icon=image_icon, label=None)
        self.update_pymel_limbs_button = sw.SmartButton(
            icon=update_pymel_limbs_icon, label=None)
        self.select_additional_anims_button = sw.SmartButton(icon=select_icon,
                                                             label=None)

        self.mirror_direction_radio_button_layout = QVBoxLayout()
        for label, value in PymonkEnum.MIRROR_FROM_SIDE.items():
            radio_btn = QRadioButton(label, self)
            radio_btn.toggled.connect(self._on_radio_button_toggle)
            self.mirror_direction_radio_button_layout.addWidget(radio_btn)
            if value == PymonkEnum.LEFT:
                self.left_to_right_btn = radio_btn

            elif value == PymonkEnum.RIGHT:
                self.right_to_left_btn = radio_btn
        self.left_to_right_btn.setChecked(True)

        self.footer_layout = QHBoxLayout()

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #
    @property
    def controller(self):
        return self._controller

    @property
    def limbs_graph(self):
        return self.asset_edit_widget.limbs_graph

    @property
    def guides_graph(self):
        return self.asset_edit_widget.guides_graph

    @property
    def anim_picker_graph(self):
        return self.asset_edit_widget.anim_picker_graph

    @property
    def graphs(self):
        return self.asset_edit_widget.graphs

    @property
    def current_graph(self):
        return self.asset_edit_widget.current_graph

    def get_limb_loc_from_node(self, *args, **kwargs):
        return self.asset_edit_widget.get_limb_loc_from_node(*args, **kwargs)

    def _on_radio_button_toggle(self):
        # Identify which radio button triggered the slot
        sender = self.sender()
        if sender.isChecked():
            print(f'{sender.text()} selected')
            side = PymonkEnum.MIRROR_FROM_SIDE.get(sender.text())
            LOGGER.info(f'side: {side}')
            self.controller.model.from_side = side
            LOGGER.info(f'self.controller.model.from_side: '
                        f'{self.controller.model.from_side}')

    def set_controller(self, _controller):
        self._controller = _controller
        controller = self.controller
        self.refresh_button.subscribe(controller.update_current_asset_display)
        self.fit_view_button.subscribe(controller.fit_view)

        self.set_background_button.subscribe(controller.set_background_path)
        self.select_additional_anims_button.subscribe(
            controller.select_additional_anims)
        self.update_pymel_limbs_button.subscribe(controller.update_pymel_limbs)

        self.header.set_controller(controller)
        self.asset_edit_widget.set_controller(controller)

    def initialize(self):
        """Update character instances combo box."""
        self.asset_edit_widget.initialize()

    def place_and_open_context_menu(self, menu):
        """
        Places and opens the context menu.

        Args:
            menu ([`BaseContextMenu`]): The context menu.

        Returns:
            [str]: The text of the selected action.

        Raises:
            `UserCancelledWarning` if the user cancels the context menu.
        """
        self.menu = menu
        position = self.menu.pos()
        self.menu.move(position.x() + 1, position.y() + 1)
        selected_q_action = self.menu.exec_(QCursor.pos())
        if not selected_q_action:
            raise UserCancelledWarning()
        return selected_q_action.text()

    def closeEvent(self, event):
        """
        Close event handler.

        Does nothing.

        Args:
            event ([`QCloseEvent`]): The close event.
        """
        event.accept()
