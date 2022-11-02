from qtpy import QtWidgets, QtCore
from .. import buttons
from six import string_types
from smks_core.utils.python.properties import ctrl_property


class CharacterNameLabel(QtWidgets.QLabel):
    gray = 'silver'
    green = 'lime'

    def __init__(self, *args, **kwargs):
        super(CharacterNameLabel, self).__init__(*args, **kwargs)
        self.setText('')
        self.setAlignment(QtCore.Qt.AlignCenter)

    def setText(self, text):
        if not text:
            super(CharacterNameLabel, self).setText(
                'No character created yet, please start by creating one.')
            self.setStyleSheet('QLabel {color: %s; font: italic 14px;}' % (
                self.gray))
        else:
            super(CharacterNameLabel, self).setText(text)
            self.setStyleSheet('QLabel {color: %s; font: bold 14px;}' % (
                self.green))


class AssetLayout(QtWidgets.QGridLayout):
    def __init__(self, *args, **kwargs):
        super(AssetLayout, self).__init__(*args, **kwargs)
        self._controller = None

        self.setContentsMargins(0, 0, 0, 0)
        for i, stretch in enumerate([0, 100, 0]):
            self.setColumnStretch(i, stretch)

        asset_name_grp = QtWidgets.QGroupBox()
        asset_name_grp.setLayout(QtWidgets.QVBoxLayout())
        asset_name_grp.layout().setContentsMargins(0, 0, 0, 0)
        self._asset_name_label = CharacterNameLabel()
        asset_name_grp.layout().addWidget(self._asset_name_label)

        self.create_asset_btn = buttons.GreenButton(icon='plus')
        self.rename_char_btn = buttons.YellowButton(icon='set_value')

        self.addWidget(self.create_asset_btn)
        self.addWidget(asset_name_grp)
        self.addWidget(self.rename_char_btn)

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def controller(self):
        return self._controller

    # @property
    # def character_name(self):
    #     return self._character_name_label.text()

    asset_name = ctrl_property('asset_name')

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def set_controller(self, controller):
        self._controller = controller
        self.create_asset_btn.subscribe(self.controller.create_asset)
        self.rename_char_btn.subscribe(self.controller.rename_asset)

    def update_asset_label(self):
        """Update character instances combo box."""
        if not isinstance(self.asset_name, string_types):
            raise TypeError('Expected an asset_name, got {}'.format(type(
                self.asset_name)))
        self._asset_name_label.setText(self.asset_name)
