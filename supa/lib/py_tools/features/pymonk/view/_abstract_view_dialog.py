import warnings

from qtpy import QtWidgets
from qtpy import QtGui

from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning

from .asset_create_layout.asset_layout import PymonkAssetLayout
from .asset_edit_view.asset_edit_widget import AssetEditWidget
from .asset_edit_view.limb_editor.dev_layout import DevLayout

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
    ui_name = '_AbstractPyMonkDialog'

    def __init__(self, *args, **kwargs):
        super(_AbstractViewDialog, self).__init__(*args, **kwargs)
        self._controller = None
        self.menu = None

        self.setWindowIcon(sw.SmartIcon('pymonk_yellow'))

        self.setLayout(QtWidgets.QVBoxLayout())

        lock_icon = sw.SmartIcon('lock', color='orange')
        unlock_icon = sw.SmartIcon('unlock', color='light green')
        refresh_icon = sw.SmartIcon('refresh')
        fit_icon = sw.SmartIcon('fit_view', color='yellow')
        update_pymel_limbs_icon = sw.SmartIcon('update2', color='yellow')

        self.lock_guides_button = sw.SmartButton(icon=lock_icon, label=None)
        self.unlock_guides_button = sw.SmartButton(icon=unlock_icon, label=None)
        self.refresh_button = sw.SmartButton(icon=refresh_icon, label=None)
        self.fit_view_button = sw.SmartButton(icon=fit_icon, label=None)
        self.update_pymel_limbs_button = sw.SmartButton(
            icon=update_pymel_limbs_icon, label=None)
        self.buttons_layout = QtWidgets.QHBoxLayout()
        for widget in (self.lock_guides_button,
                       self.unlock_guides_button,
                       None,
                       self.update_pymel_limbs_button,
                       self.fit_view_button,
                       self.refresh_button):
            if widget is None:
                self.buttons_layout.addStretch(1)
            else:
                self.buttons_layout.addWidget(widget)

        self.dev_layout = DevLayout()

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

    def set_controller(self, controller):
        self._controller = controller
        self.lock_guides_button.subscribe(self.controller.lock_selected_guides)
        self.unlock_guides_button.subscribe(
            self.controller.unlock_selected_guides)
        self.refresh_button.subscribe(
            self.controller.update_current_asset_display)
        self.fit_view_button.subscribe(self.controller.fit_view)

        self.update_pymel_limbs_button.subscribe(
            self.controller.update_pymel_limbs)

        self.asset_layout.set_controller(self.controller)
        self.asset_edit_widget.set_controller(self.controller)
        self.dev_layout.set_controller(self.controller)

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
        selected_q_action = self.menu.exec_(QtGui.QCursor.pos())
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
