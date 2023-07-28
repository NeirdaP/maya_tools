from qtpy import QtWidgets, QtCore
from qtpy.QtWidgets import QComboBox

from smks_core.logging import LOGGER
from ..buttons import GreenButton, YellowButton
from smks_core.utils.python.properties import ctrl_property


class AssetNameLabel(QtWidgets.QLabel):
    gray = 'silver'
    green = 'lime'

    def __init__(self, *args, **kwargs):
        super(AssetNameLabel, self).__init__(*args, **kwargs)
        self.setText('')
        self.setAlignment(QtCore.Qt.AlignCenter)

    def setText(self, text):
        if not text:
            super(AssetNameLabel, self).setText(
                'No character created yet, please start by creating one.')
            self.setStyleSheet('QLabel {color: %s; font: italic 14px;}' % (
                self.gray))
        else:
            super(AssetNameLabel, self).setText(text)
            self.setStyleSheet('QLabel {color: %s; font: bold 14px;}' % (
                self.green))


class AssetLayout(QtWidgets.QGridLayout):
    def __init__(self, *args, **kwargs):
        super(AssetLayout, self).__init__(*args, **kwargs)
        self._controller = None
        self._model = None

        self.setContentsMargins(0, 0, 0, 0)
        for i, stretch in enumerate([0, 100, 0]):
            self.setColumnStretch(i, stretch)

        # # Asset Name ---------------------------------------------------------
        # asset_name_grp = QtWidgets.QGroupBox()
        # asset_name_grp.setLayout(QtWidgets.QVBoxLayout())
        # asset_name_grp.layout().setContentsMargins(0, 0, 0, 0)
        # self._asset_name_label = AssetNameLabel()
        # asset_name_grp.layout().addWidget(self._asset_name_label)
        # # --------------------------------------------------------------------

        # Asset ComboBox ------------------------------------------------------
        self.asset_name_combo_box = QComboBox()

        self.create_asset_btn = GreenButton(icon='plus')
        self.rename_char_btn = YellowButton(icon='set_value')

        self.addWidget(self.create_asset_btn)
        self.addWidget(self.asset_name_combo_box)
        self.addWidget(self.rename_char_btn)

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self._model

    # @property
    # def character_name(self):
    #     return self._character_name_label.text()

    asset_name = ctrl_property('asset_name')

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def set_controller(self, controller):
        self._controller = controller
        self._model = self.controller.model
        self.asset_name_combo_box.addItems(self.controller.asset_names)
        self.asset_name_combo_box.currentIndexChanged.connect(
            self.model.set_root_limb_model_index)
        self.create_asset_btn.subscribe(self.controller.create_asset)
        self.rename_char_btn.subscribe(self.controller.rename_asset)

    def set_asset_name(self, asset_name):
        """Update character instances combo box."""
        LOGGER.warning('DEPRECATED, make sure that the ComboBox reflect the '
                       'real names.')
        # self._asset_name_label.setText(asset_name)
