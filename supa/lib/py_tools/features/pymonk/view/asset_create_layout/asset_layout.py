from qtpy import QtWidgets, QtCore
from qtpy.QtWidgets import QComboBox

from smks_core.utils.python.properties import ctrl_property
from supa.lib.py_tools.features.pymonk.view.buttons import GreenButton, \
    YellowButton


class _AbstractAssetLayout(QtWidgets.QGridLayout):
    """
    Abstract base class for asset layouts.

    This class provides a common interface for asset layouts, which are
    responsible for displaying and interacting with asset data.

    **Attributes:**

    * `controller` ([`Controller`]): The controller for this layout.
    * `model` ([`Model`]): The model for this layout.
    * `asset_name` ([`str`]): The name of the asset that is currently being
    displayed.

    **Methods:**

    * `set_controller`(controller: `Controller`): Sets the controller for this
    layout.
    * `asset_name_combo_box` ([`QComboBox`]): The combo box that displays the
    list of available assets.
    """
    def __init__(self, *args, **kwargs):
        super(_AbstractAssetLayout, self).__init__(*args, **kwargs)
        self._controller = None
        self._model = None

        self.setContentsMargins(0, 0, 0, 0)
        for i, stretch in enumerate([0, 100, 0]):
            self.setColumnStretch(i, stretch)

        self.asset_name_combo_box = QComboBox()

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


class PymonkAssetLayout(_AbstractAssetLayout):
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
        super(PymonkAssetLayout, self).__init__(*args, **kwargs)

        self.create_asset_btn = GreenButton(icon='plus')
        self.rename_char_btn = YellowButton(icon='set_value')

        self.addWidget(self.create_asset_btn)
        self.addWidget(self.asset_name_combo_box)
        self.addWidget(self.rename_char_btn)

    def set_controller(self, controller):
        super(PymonkAssetLayout, self).set_controller(controller)
        self.create_asset_btn.subscribe(self.controller.create_asset)
        self.rename_char_btn.subscribe(self.controller.rename_asset)


class PycoeurAssetLayout(_AbstractAssetLayout):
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
        super(PycoeurAssetLayout, self).__init__(*args, **kwargs)
        self.addWidget(self.asset_name_combo_box)

    def set_controller(self, controller):
        super(PycoeurAssetLayout, self).set_controller(controller)
