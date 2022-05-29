from qtpy import QtWidgets
from . import buttons


class SelectLayout(QtWidgets.QGridLayout):
    def __init__(self, controller, *args, **kwargs):
        super(SelectLayout, self).__init__(*args, **kwargs)
        self.controller = controller
        self.setContentsMargins(0, 0, 0, 0)
        for i, stretch in enumerate([0, 100, 0]):
            self.setColumnStretch(i, stretch)

        # selected_char_label = QtWidgets.QLabel('Character')
        self.chars_combo_box = QtWidgets.QComboBox()
        self.chars_combo_box.activated[str].connect(self._draw_char)

        create_char_btn = buttons.GreenButton(self._create_char, icon='plus')

        # char_create_layout.addWidget(selected_char_label, 0, 0)
        self.addWidget(self.chars_combo_box, 0, 1)
        self.addWidget(create_char_btn, 0, 2)

    @property
    def selected_char_name(self):
        return self.chars_combo_box.currentText()

    def _create_char(self):
        """
        Create a new character.
        (Asset name from scene path will be used by default)
        """
        self.controller.create_character()

    def _draw_char(self):
        """Update current character from selected character in combo box."""
        self.controller.draw_char()

    def update_chars_combo_box(self, character_names):
        """Update character instances combo box."""
        self.chars_combo_box.clear()
        self.chars_combo_box.addItems(character_names)
        self.controller.update_char_edit_widget_display()
