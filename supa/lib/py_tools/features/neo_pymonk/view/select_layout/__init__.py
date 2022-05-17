from qtpy import QtWidgets
from .. import buttons
from supa.lib.py_tools.qt import decorators


class SelectLayout(QtWidgets.QGridLayout):
    def __init__(self, controller, *args, **kwargs):
        super(SelectLayout, self).__init__(*args, **kwargs)
        self._controller = controller

        self.setContentsMargins(0, 0, 0, 0)
        for i, stretch in enumerate([0, 100, 0]):
            self.setColumnStretch(i, stretch)

        # selected_char_label = QtWidgets.QLabel('Character')
        self._chars_combo_box = QtWidgets.QComboBox()
        self._chars_combo_box.activated[str].connect(self._draw_char)

        create_char_btn = buttons.GreenButton(self._create_char, icon='plus')

        # select_layout.addWidget(selected_char_label, 0, 0)
        self.addWidget(self._chars_combo_box, 0, 1)
        self.addWidget(create_char_btn, 0, 2)

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def controller(self):
        return self._controller

    @property
    def selected_char_name(self):
        return self._chars_combo_box.currentText()

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    @decorators.notify_user
    def _create_char(self):
        """
        Create a new character.
        (Asset name from scene path will be used by default)
        """
        self.controller.create_char()

    def _draw_char(self):
        """Update current character from selected character in combo box."""
        self.controller.draw_char()

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def update_chars_combo_box(self, chars):
        """Update character instances combo box."""
        # Empty comboBox
        self._chars_combo_box.clear()
        # Add items to Emptied comboBox
        self._chars_combo_box.addItems(chars)
        # Update Char Edit Widget Display
        self.controller.update_char_edit_widget_display()
