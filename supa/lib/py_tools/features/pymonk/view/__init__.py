from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import smart_widgets as sw
from .char_create_layout import CharacterLayout
from .char_edit_widget import CharEditWidget


class View(MayaDockableDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'PyMonk - Supamonks Python Autorigging System'

    def __init__(self, *args, **kwargs):
        super(View, self).__init__(*args, **kwargs)
        self._controller = None

        self.setWindowIcon(sw.SmartIcon('pymonk_yellow'))

        self.setLayout(QtWidgets.QVBoxLayout())

        self.character_layout = CharacterLayout()
        self.char_edit_widget = CharEditWidget()
        self.layout().addLayout(self.character_layout)
        self.layout().addWidget(self.char_edit_widget)

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #
    @property
    def controller(self):
        return self._controller

    @property
    def character_name(self):
        return self.character_layout.character_name

    @property
    def hovered_limbs(self):
        """
        Return the matching property from self.char_edit_widget
        :return: list of LimbLoc instances associated with hovered
        graph nodes
        :rtype: list
        """
        return self.char_edit_widget.hovered_limbs

    def update_character_label(self):
        """Update character instances combo box."""
        self.character_layout.update_character_label()

    def draw_char(self, graph_dict):
        self.char_edit_widget.draw_char(graph_dict)

    def set_current_limbs(self, *args, **kwargs):
        self.char_edit_widget.set_current_limbs(*args, **kwargs)

    def get_limb_loc_from_node(self, *args, **kwargs):
        return self.char_edit_widget.get_limb_loc_from_node(*args, **kwargs)

    def set_controller(self, controller):
        self._controller = controller

        self.character_layout.set_controller(self.controller)
        self.char_edit_widget.set_controller(self.controller)
