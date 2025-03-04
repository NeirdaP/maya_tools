from typing import List

from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget
from qtpy.QtWidgets import QGridLayout
from qtpy.QtWidgets import QVBoxLayout
from qtpy.QtWidgets import QComboBox

from supa.lib.py_tools.qt.buttons.round_buttons import (GreenButton, RedButton,
                                                        YellowButton)


class AssetComboBox(QComboBox):
    def __init__(self, parent=None):
        super().__init__(parent=parent)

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


class _BaseHeader(QWidget):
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
    selected_asset_name_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.asset_name_combo_box = AssetComboBox()
        self.asset_name_combo_box.currentTextChanged.connect(
                self.selected_asset_name_changed.emit)

    def set_asset_namespaces(self, asset_namespaces: List[str]):
        self.asset_name_combo_box.addItems(asset_namespaces)


class PymonkHeader(_BaseHeader):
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
    create_asset_clicked = Signal()
    delete_asset_clicked = Signal()
    rename_asset_clicked = Signal()
    selected_asset_name_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        create_asset_btn = GreenButton(icon='plus',
                                       signal=self.create_asset_clicked,
                                       parent=self)
        delete_asset_btn = RedButton(icon='minus',
                                     signal=self.delete_asset_clicked,
                                     parent=self)
        rename_asset_btn = YellowButton(icon='set_value',
                                        signal=self.rename_asset_clicked,
                                        parent=self)
        self.setLayout(QGridLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        for column, (widget, stretch) in enumerate((
                (create_asset_btn, 0),
                (delete_asset_btn, 0),
                (self.asset_name_combo_box, 1),
                (rename_asset_btn, 0))):
            self.layout().addWidget(widget, 0, column)
            self.layout().setColumnStretch(column, stretch)


class PycoeurHeader(_BaseHeader):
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
    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        self.layout().addWidget(self.asset_name_combo_box)

    def set_controller(self, controller):
        super().set_controller(controller)
