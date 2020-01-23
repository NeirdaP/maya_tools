"""Automonk View."""
import traceback
import logging
from qtpy import QtWidgets
from supa.tools.lib.py_tools.qt import dockable_ui, dialogs
from supa.tools.lib.py_tools.qt import smart_widgets as sw
from .view_bank import view_buttons
from .view_bank import char_editor, graph as graph_module, limb_editor as lb_ed

print '(module) {}'.format(__name__)


class View(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'AutomonkView'

    def __init__(self, controller, *args, **kwargs):
        """Create and Automonk View instance."""
        super(View, self).__init__(*args, **kwargs)

        self.controller = controller
        logging.debug('self.controller: {}'.format(self.controller))

        self.setWindowIcon(sw.SmartIcon('automonk_view'))

        # Qt Interface
        layout = QtWidgets.QVBoxLayout()

        # Character Panel #####################################################
        select_layout = QtWidgets.QGridLayout()
        for i, stretch in enumerate([0, 100, 0]):
            select_layout.setColumnStretch(i, stretch)

        selected_char_label = QtWidgets.QLabel('Character')
        self.chars_combo_box = QtWidgets.QComboBox()
        self.chars_combo_box.activated[unicode].connect(
            self._set_selected_char)

        create_char_btn = view_buttons.AddButton(self._create_char)

        select_layout.addWidget(selected_char_label, 0, 0)
        select_layout.addWidget(self.chars_combo_box, 0, 1)
        select_layout.addWidget(create_char_btn, 0, 2)
        #######################################################################

        # Character Edit ######################################################
        self.char_edit_widget = QtWidgets.QWidget()
        self.char_edit_widget.setEnabled(False)
        edit_layout = QtWidgets.QHBoxLayout()
        edit_layout.setContentsMargins(0, 0, 0, 0)

        # Graph Layout --------------------------------------------------------
        graph_layout = QtWidgets.QVBoxLayout()

        widgets = []
        for widget in (
                char_editor.CharEditor,
                graph_module.GraphWidget,
                lb_ed.LimbEditor):
            new_widget = widget(self.controller)
            widgets.append(new_widget)
        self.char_editor, self.graph, self.limb_editor = widgets

        graph_layout.addWidget(self.graph)
        graph_layout.addWidget(self.limb_editor)
        # ----------------------------------------------------------------------

        edit_layout.addWidget(self.char_editor)
        edit_layout.addLayout(graph_layout)

        self.char_edit_widget.setLayout(edit_layout)
        #######################################################################

        layout.addLayout(select_layout)
        layout.addWidget(self.char_edit_widget)

        self.setLayout(layout)

    def initialize(self):
        self.limb_editor.initialize()

    # Private Methods #########################################################
    def update_chars_combo_box(self, chars):
        """Update character instances combo box."""
        self.chars_combo_box.clear()
        self.chars_combo_box.addItems(chars)
        self.controller.update_char_edit_widget_display()

    def update_char_edit_widget_display(self, chars):
        if chars:
            self.char_edit_widget.setEnabled(True)
        else:
            self.char_edit_widget.setEnabled(False)

    # Decorator ---------------------------------------------------------------
    def notify_user(func):
        """Decorator that allows user notification for any raise exception."""
        def inner(*args, **kwargs):
            logging.debug(
                'Applying safe decorator to func: {}...'.format(func))
            try:
                func(*args, **kwargs)
            except Exception as e:
                logging.debug('An Exception occured!')
                print '-' * 80
                traceback.print_exc()
                print '-' * 80
                error_dialog = dialogs.ErrorDialog(e.message)
                error_dialog.exec_()
        inner.__name__ = func.__name__
        inner.__doc__ = func.__doc__
        return inner

    # QPushButton clicked callbacks -------------------------------------------
    @notify_user
    def _create_char(self):
        """
        Create a new character.
        (Asset name from scene path will be used by default)"""
        self.controller.create_char()

    def _set_selected_char(self):
        """Update current character from selected character in combo box."""
        self.controller.draw_char()

    # Public Methods ##########################################################
    def get_selected_char_name(self):
        return self.chars_combo_box.currentText()

    # Graph methods ----------------------------------------------------------
    def draw_char(self, *args, **kwargs):
        """Draw selected Character."""
        self.graph.draw_char(*args, **kwargs)

    def get_selected_limb_instances(self):
        return self.graph.get_selected_limb_instances()

    # Char Editor methods -----------------------------------------------------
    def init_presets(self, *args, **kwargs):
        self.char_editor.init_presets(*args, **kwargs)

    def init_limb_types(self, *args, **kwargs):
        self.char_editor.init_limb_types(*args, **kwargs)

    def get_new_limb_type(self):
        return self.char_editor.get_new_limb_type()

    # Limb Editor methods -----------------------------------------------------
    def set_current_limbs(self, *args, **kwargs):
        self.limb_editor.set_current_limbs(*args, **kwargs)
