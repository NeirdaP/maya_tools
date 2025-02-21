from qtpy.QtWidgets import QWidget
from qtpy.QtWidgets import QGridLayout
from qtpy.QtWidgets import QVBoxLayout
from qtpy.QtWidgets import QComboBox

from smks_core.src.python.properties import ctrl_property
from supa.lib.py_tools.features.pymonk.view.body.buttons import (GreenButton,
                                                                 YellowButton,
                                                                 RedButton)


class AssetComboBox(QComboBox):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # re-enable to enter the text, but looses the ability to open from text.
        # self.setEditable(True)
        # self.lineEdit().setReadOnly(True)
        # self.lineEdit().setEnabled(False)
        # self.lineEdit().setAlignment(Qt.AlignCenter)

        self.setStyleSheet("font-size: 12pt; font-weight: bold; color: lime")

    def showPopup(self):
        # Override the showPopup method to open the menu when the text field is
        # clicked
        index = self.model().index(self.currentIndex(), 0)  # Get QModelIndex
        self.view().setCurrentIndex(index)
        super().showPopup()


class _AbstractHeader(QWidget):
    """
    Abstract base class for asset layouts.

    This class provides a common interface for asset layouts, which are
    responsible for displaying and interacting with asset data.

    **Attributes:**

    * `controller` ([`Controller`]): The controller for this layout.
    * `models` ([`Model`]): The models for this layout.
    * `asset_name` ([`str`]): The name of the asset that is currently being
    displayed.

    **Methods:**

    * `set_controller`(controller: `Controller`): Sets the controller for this
    layout.
    * `asset_name_combo_box` ([`QComboBox`]): The combo box that displays the
    list of available assets.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._controller = None
        self._model = None

        self.asset_name_combo_box = AssetComboBox()

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self._model

    asset_name = ctrl_property('asset_name')

    def set_controller(self, controller):
        self._controller = controller
        self._model = self.controller.model

        self.asset_name_combo_box.addItems(self.controller.asset_namespaces)
        self.asset_name_combo_box.currentIndexChanged.connect(
            self.controller.set_root_limb_model_index)
        self.controller.set_view_title_from_root_limb_model_index(0)


class PymonkHeader(_AbstractHeader):
    """
    Pymonk asset layout.

    This class inherits from `_AbstractAssetLayout` and provides a layout for
    displaying and interacting with Pymonk assets.

    **Attributes:**

    * `create_asset_btn` ([`GreenButton`]): The button that creates a new asset.
    * `rename_char_btn` ([`YellowButton`]): The button that renames an asset.

    **Methods:**

    * `set_controller`(controller: `Controller`): Sets the controller for this
    layout.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.create_asset_btn = GreenButton(icon='plus')
        self.delete_asset_btn = RedButton(icon='minus')
        self.rename_char_btn = YellowButton(icon='set_value')

        self.setLayout(QGridLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        for column, (widget, stretch) in enumerate((
                (self.create_asset_btn, 0),
                (self.delete_asset_btn, 0),
                (self.asset_name_combo_box, 100),
                (self.rename_char_btn, 0)
        )):
            self.layout().addWidget(widget, 0, column)
            self.layout().setColumnStretch(column, stretch)

    def set_controller(self, ctrl):
        super().set_controller(ctrl)
        settings = {
            self.create_asset_btn: ctrl.create_asset_guides_and_msh_grp,
            self.delete_asset_btn: ctrl.delete_asset,
            self.rename_char_btn: ctrl.rename_asset,
        }
        for smart_button, callback in settings.items():
            smart_button.subscribe(callback)


class PycoeurHeader(_AbstractHeader):
    """
    Pycoeur asset layout.

    This class inherits from `_AbstractAssetLayout` and provides a simplified
    layout for displaying and interacting with Pycoeur assets.

    **Attributes:**

    * `asset_name_combo_box` ([`QComboBox`]): The combo box that displays the
    list of available assets.

    **Methods:**

    * `set_controller`(controller: `Controller`): Sets the controller for this
    layout.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        self.layout().addWidget(self.asset_name_combo_box)

    def set_controller(self, controller):
        super().set_controller(controller)
