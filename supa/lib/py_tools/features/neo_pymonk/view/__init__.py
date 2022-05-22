from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import smart_widgets as sw
from .select_layout import SelectLayout
from .char_edit_widget import CharEditWidget


class View(MayaDockableDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'PyMonk - Supamonks Python Autorigging System'

    def __init__(self, controller, *args, **kwargs):
        super(View, self).__init__(*args, **kwargs)
        self.controller = controller

        self.setWindowIcon(sw.SmartIcon('pymonk'))

        self.setLayout(QtWidgets.QVBoxLayout())

        self.select_layout = SelectLayout(self.controller)
        self.char_edit_widget = CharEditWidget(self.controller)
        self.layout().addLayout(self.select_layout)
        self.layout().addWidget(self.char_edit_widget)

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #
    @property
    def selected_char_name(self):
        return self.select_layout.selected_char_name

    def update_chars_combo_box(self, chars):
        """Update character instances combo box."""
        self.select_layout.update_chars_combo_box(chars)

    def draw_char(self, graph_dict):
        self.char_edit_widget.draw_char(graph_dict)

    def set_current_limbs(self, *args, **kwargs):
        self.char_edit_widget.set_current_limbs(*args, **kwargs)