from qtpy import QtWidgets, QtCore
from .. import buttons
from six import string_types
from supa.lib.py_tools.qt import decorators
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


class CharacterLayout(QtWidgets.QGridLayout):
    def __init__(self, *args, **kwargs):
        super(CharacterLayout, self).__init__(*args, **kwargs)
        self._controller = None

        self.setContentsMargins(0, 0, 0, 0)
        for i, stretch in enumerate([0, 100, 0]):
            self.setColumnStretch(i, stretch)

        character_name_grp = QtWidgets.QGroupBox()
        character_name_grp.setLayout(QtWidgets.QVBoxLayout())
        character_name_grp.layout().setContentsMargins(0, 0, 0, 0)
        self._character_name_label = CharacterNameLabel()
        character_name_grp.layout().addWidget(self._character_name_label)

        create_char_btn = buttons.GreenButton(self._create_char, icon='plus')
        rename_char_btn = buttons.YellowButton(self._rename_char,
                                               icon='set_value')

        # char_create_layout.addWidget(selected_char_label, 0, 0)
        self.addWidget(create_char_btn)
        self.addWidget(character_name_grp)
        self.addWidget(rename_char_btn)

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def controller(self):
        return self._controller

    # @property
    # def character_name(self):
    #     return self._character_name_label.text()

    character_name = ctrl_property('character_name')

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    @decorators.notify_user
    def _create_char(self):
        """
        Create a new character.
        (Asset name from scene path will be used by default)
        """
        self.controller.create_character()

    @decorators.notify_user
    def _rename_char(self):
        """
        Rename character.
        (Asset name from scene path will be used by default)
        """
        self.controller.rename_character()

    def _draw_char(self):
        """Update current character from selected character in combo box."""
        self.controller.draw_char()

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def set_controller(self, controller):
        self._controller = controller

    def update_character_label(self):
        """Update character instances combo box."""
        if not isinstance(self.character_name, string_types):
            raise TypeError('Expected a character_name, got {}'.format(type(
                self.character_name)))
        self._character_name_label.setText(self.character_name)
        # self.controller.update_char_edit_widget_display()
